import os
import json
import logging
import datetime
import threading
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Union

class LocalModelManager:
    """
    Manages local models for JesterGPT to reduce reliance on external APIs.
    
    This class handles:
    - Loading and managing lightweight local models
    - Caching and retrieving legal documents
    - Performing basic NLP tasks locally
    - Deciding when to use local models vs. external APIs
    """
    
    def __init__(self, data_dir=".jestergpt_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Local model storage
        self.models_dir = self.data_dir / "models"
        self.models_dir.mkdir(exist_ok=True)
        
        # Document storage
        self.docs_dir = self.data_dir / "documents"
        self.docs_dir.mkdir(exist_ok=True)
        
        # Vector storage for document retrieval
        self.vectors_dir = self.data_dir / "vectors"
        self.vectors_dir.mkdir(exist_ok=True)
        
        # Available models
        self.available_models = {}
        
        # Document index
        self.document_index = {}
        
        # Model loading lock
        self.model_lock = threading.Lock()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        
        # Initialize
        self._load_document_index()
        self._check_available_models()
        
        logging.info("Local Model Manager initialized")
    
    def _load_document_index(self):
        """Load the document index from disk."""
        index_file = self.docs_dir / "index.json"
        if index_file.exists():
            try:
                with open(index_file, 'r') as f:
                    self.document_index = json.load(f)
            except json.JSONDecodeError:
                self.document_index = {}
        else:
            self.document_index = {}
    
    def _save_document_index(self):
        """Save the document index to disk."""
        index_file = self.docs_dir / "index.json"
        with open(index_file, 'w') as f:
            json.dump(self.document_index, f, indent=2)
    
    def _check_available_models(self):
        """Check which local models are available."""
        try:
            # Check for NLTK
            import nltk
            self.available_models["nltk"] = True
            
            # Ensure NLTK data is downloaded
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                nltk.download('punkt')
            
            try:
                nltk.data.find('corpora/wordnet')
            except LookupError:
                nltk.download('wordnet')
            
            logging.info("NLTK model available")
        except ImportError:
            self.available_models["nltk"] = False
            logging.warning("NLTK not available")
        
        try:
            # Check for spaCy
            import spacy
            try:
                self.nlp = spacy.load("en_core_web_sm")
                self.available_models["spacy"] = True
                logging.info("spaCy model available")
            except OSError:
                self.available_models["spacy"] = False
                logging.warning("spaCy model not available (en_core_web_sm not found)")
        except ImportError:
            self.available_models["spacy"] = False
            logging.warning("spaCy not available")
        
        try:
            # Check for sentence-transformers
            from sentence_transformers import SentenceTransformer
            try:
                # Don't load the model yet, just check if it's available
                self.available_models["sentence_transformers"] = True
                logging.info("Sentence Transformers available")
            except Exception:
                self.available_models["sentence_transformers"] = False
                logging.warning("Sentence Transformers model not available")
        except ImportError:
            self.available_models["sentence_transformers"] = False
            logging.warning("Sentence Transformers not available")
    
    def get_embedding_model(self):
        """Get or load the embedding model."""
        if not self.available_models.get("sentence_transformers", False):
            return None
        
        with self.model_lock:
            if "embedding_model" not in self.__dict__:
                try:
                    from sentence_transformers import SentenceTransformer
                    self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                    logging.info("Loaded embedding model")
                except Exception as e:
                    logging.error(f"Failed to load embedding model: {e}")
                    return None
            
            return self.embedding_model
    
    def store_document(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """
        Store a document for local retrieval.
        
        Args:
            content: The document content
            metadata: Optional metadata about the document
            
        Returns:
            str: The document ID
        """
        # Generate a document ID
        import hashlib
        doc_id = hashlib.md5(content.encode()).hexdigest()
        
        # Store the document
        doc_file = self.docs_dir / f"{doc_id}.txt"
        with open(doc_file, 'w') as f:
            f.write(content)
        
        # Store metadata
        metadata = metadata or {}
        metadata["stored_at"] = datetime.datetime.now().isoformat()
        metadata["length"] = len(content)
        
        self.document_index[doc_id] = metadata
        self._save_document_index()
        
        # Generate and store embedding if possible
        self._store_document_embedding(doc_id, content)
        
        logging.info(f"Stored document: {doc_id}")
        return doc_id
    
    def _store_document_embedding(self, doc_id: str, content: str):
        """Generate and store document embedding."""
        embedding_model = self.get_embedding_model()
        if embedding_model is None:
            return
        
        try:
            # Generate embedding
            embedding = embedding_model.encode(content)
            
            # Store embedding
            embedding_file = self.vectors_dir / f"{doc_id}.npy"
            np.save(embedding_file, embedding)
            
            logging.info(f"Stored embedding for document: {doc_id}")
        except Exception as e:
            logging.error(f"Failed to generate embedding for document {doc_id}: {e}")
    
    def get_document(self, doc_id: str) -> Optional[str]:
        """
        Get a document by its ID.
        
        Args:
            doc_id: The document ID
            
        Returns:
            Optional[str]: The document content or None if not found
        """
        doc_file = self.docs_dir / f"{doc_id}.txt"
        if not doc_file.exists():
            return None
        
        try:
            with open(doc_file, 'r') as f:
                return f.read()
        except Exception as e:
            logging.error(f"Error reading document {doc_id}: {e}")
            return None
    
    def search_documents(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Search for documents similar to the query.
        
        Args:
            query: The search query
            top_k: Number of results to return
            
        Returns:
            List[Dict[str, Any]]: List of matching documents with metadata
        """
        embedding_model = self.get_embedding_model()
        if embedding_model is None:
            # Fall back to keyword search if no embedding model
            return self._keyword_search(query, top_k)
        
        try:
            # Generate query embedding
            query_embedding = embedding_model.encode(query)
            
            # Compare with stored embeddings
            results = []
            for doc_id in self.document_index:
                embedding_file = self.vectors_dir / f"{doc_id}.npy"
                if not embedding_file.exists():
                    continue
                
                try:
                    doc_embedding = np.load(embedding_file)
                    similarity = np.dot(query_embedding, doc_embedding) / (
                        np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
                    )
                    
                    results.append({
                        "doc_id": doc_id,
                        "similarity": float(similarity),
                        "metadata": self.document_index[doc_id]
                    })
                except Exception as e:
                    logging.error(f"Error comparing embeddings for document {doc_id}: {e}")
            
            # Sort by similarity (highest first)
            results.sort(key=lambda x: x["similarity"], reverse=True)
            
            # Return top_k results
            return results[:top_k]
        except Exception as e:
            logging.error(f"Error in semantic search: {e}")
            # Fall back to keyword search
            return self._keyword_search(query, top_k)
    
    def _keyword_search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Perform a simple keyword search on documents.
        
        Args:
            query: The search query
            top_k: Number of results to return
            
        Returns:
            List[Dict[str, Any]]: List of matching documents with metadata
        """
        # Tokenize query
        query_tokens = query.lower().split()
        
        results = []
        for doc_id in self.document_index:
            doc_content = self.get_document(doc_id)
            if not doc_content:
                continue
            
            # Simple token matching
            doc_tokens = doc_content.lower().split()
            matches = sum(1 for token in query_tokens if token in doc_tokens)
            if matches > 0:
                score = matches / len(query_tokens)
                results.append({
                    "doc_id": doc_id,
                    "similarity": score,
                    "metadata": self.document_index[doc_id]
                })
        
        # Sort by score (highest first)
        results.sort(key=lambda x: x["similarity"], reverse=True)
        
        # Return top_k results
        return results[:top_k]
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract named entities from text using local models.
        
        Args:
            text: The input text
            
        Returns:
            Dict[str, List[str]]: Dictionary of entity types and values
        """
        if self.available_models.get("spacy", False):
            try:
                doc = self.nlp(text)
                entities = {}
                
                for ent in doc.ents:
                    if ent.label_ not in entities:
                        entities[ent.label_] = []
                    entities[ent.label_].append(ent.text)
                
                return entities
            except Exception as e:
                logging.error(f"Error extracting entities with spaCy: {e}")
        
        # Fallback to NLTK if spaCy is not available
        if self.available_models.get("nltk", False):
            try:
                import nltk
                from nltk import ne_chunk, pos_tag, word_tokenize
                
                tokens = word_tokenize(text)
                pos_tags = pos_tag(tokens)
                named_entities = ne_chunk(pos_tags)
                
                entities = {"PERSON": [], "ORGANIZATION": [], "LOCATION": [], "OTHER": []}
                current_entity = []
                current_type = None
                
                for chunk in named_entities:
                    if hasattr(chunk, 'label'):
                        entity_type = chunk.label()
                        entity_text = ' '.join(c[0] for c in chunk)
                        
                        if entity_type not in entities:
                            entities[entity_type] = []
                        
                        entities[entity_type].append(entity_text)
                
                return entities
            except Exception as e:
                logging.error(f"Error extracting entities with NLTK: {e}")
        
        # Return empty result if no models are available
        return {}
    
    def summarize_text(self, text: str, max_length: int = 200) -> str:
        """
        Generate a simple summary of text using local models.
        
        Args:
            text: The input text
            max_length: Maximum length of the summary
            
        Returns:
            str: The generated summary
        """
        if self.available_models.get("nltk", False):
            try:
                import nltk
                from nltk.tokenize import sent_tokenize
                from nltk.corpus import stopwords
                from nltk.probability import FreqDist
                
                # Ensure stopwords are downloaded
                try:
                    stopwords.words('english')
                except LookupError:
                    nltk.download('stopwords')
                
                # Tokenize into sentences
                sentences = sent_tokenize(text)
                
                # Skip if text is too short
                if len(sentences) <= 3:
                    return text[:max_length] + "..." if len(text) > max_length else text
                
                # Remove stopwords and tokenize
                stop_words = set(stopwords.words('english'))
                words = [word.lower() for word in nltk.word_tokenize(text) 
                         if word.isalnum() and word.lower() not in stop_words]
                
                # Get word frequencies
                freq_dist = FreqDist(words)
                
                # Score sentences based on word frequencies
                sentence_scores = {}
                for i, sentence in enumerate(sentences):
                    sentence_words = [word.lower() for word in nltk.word_tokenize(sentence) 
                                     if word.isalnum()]
                    score = sum(freq_dist[word] for word in sentence_words)
                    # Normalize by sentence length to avoid bias towards longer sentences
                    sentence_scores[i] = score / max(1, len(sentence_words))
                
                # Get top 3 sentences
                top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:3]
                top_sentences.sort(key=lambda x: x[0])  # Sort by original position
                
                # Combine sentences
                summary = ' '.join(sentences[i] for i, _ in top_sentences)
                
                # Truncate if necessary
                if len(summary) > max_length:
                    summary = summary[:max_length] + "..."
                
                return summary
            except Exception as e:
                logging.error(f"Error summarizing text with NLTK: {e}")
        
        # Simple fallback if no models are available
        if len(text) <= max_length:
            return text
        
        return text[:max_length] + "..."
    
    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment of text using local models.
        
        Args:
            text: The input text
            
        Returns:
            Dict[str, float]: Dictionary with sentiment scores
        """
        if self.available_models.get("nltk", False):
            try:
                import nltk
                from nltk.sentiment import SentimentIntensityAnalyzer
                
                # Ensure vader_lexicon is downloaded
                try:
                    nltk.data.find('sentiment/vader_lexicon.zip')
                except LookupError:
                    nltk.download('vader_lexicon')
                
                sia = SentimentIntensityAnalyzer()
                sentiment = sia.polarity_scores(text)
                
                return sentiment
            except Exception as e:
                logging.error(f"Error analyzing sentiment with NLTK: {e}")
        
        # Return neutral sentiment if no models are available
        return {"neg": 0.0, "neu": 1.0, "pos": 0.0, "compound": 0.0}
    
    def can_handle_locally(self, task_type: str, text: str) -> bool:
        """
        Determine if a task can be handled locally.
        
        Args:
            task_type: The type of task
            text: The input text
            
        Returns:
            bool: True if the task can be handled locally
        """
        # Check if required models are available
        if task_type == "entity_extraction":
            return self.available_models.get("spacy", False) or self.available_models.get("nltk", False)
        elif task_type == "summarization":
            return self.available_models.get("nltk", False)
        elif task_type == "sentiment_analysis":
            return self.available_models.get("nltk", False)
        elif task_type == "document_search":
            return len(self.document_index) > 0
        
        # Default to False for unknown tasks
        return False

# Create a singleton instance
local_model_manager = LocalModelManager() 