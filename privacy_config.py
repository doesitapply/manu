import os
import re
import json
import uuid
import logging
import datetime
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

class PrivacyManager:
    """
    Manages privacy features for JesterGPT including:
    - End-to-end encryption for stored conversations
    - Personal information anonymization
    - Local-only mode operation
    - Data retention policies
    """
    
    def __init__(self, data_dir=".jestergpt_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Set default privacy settings
        self.local_only_mode = False
        self.encrypt_data = True
        self.anonymize_input = True
        self.data_retention_days = 7
        
        # New setting for supervised autonomy mode
        self.supervised_autonomy = False
        self.autonomy_level = 0.3  # Default autonomy level (0.0 to 1.0)
        
        # Initialize encryption
        self._setup_encryption()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        logging.info("Privacy Manager initialized")
    
    def get_setting(self, setting_name):
        """Get the value of a privacy setting"""
        if hasattr(self, setting_name):
            return getattr(self, setting_name)
        else:
            logging.warning(f"Attempted to access unknown setting: {setting_name}")
            return None
    
    def update_setting(self, setting_name, value):
        """Update the value of a privacy setting"""
        if hasattr(self, setting_name):
            setattr(self, setting_name, value)
            logging.info(f"Updated privacy setting {setting_name} to {value}")
            return True
        else:
            logging.warning(f"Attempted to update unknown setting: {setting_name}")
            return False
    
    def _setup_encryption(self):
        """Set up encryption keys for secure storage"""
        key_file = self.data_dir / ".encryption_key"
        
        if key_file.exists():
            try:
                with open(key_file, "rb") as f:
                    self.key = f.read()
                # Test if the key is valid
                try:
                    cipher = Fernet(self.key)
                    test_data = cipher.encrypt(b"test")
                    cipher.decrypt(test_data)
                    logging.info("Encryption key loaded and verified")
                except Exception as e:
                    logging.error(f"Invalid encryption key: {e}")
                    self._generate_new_key(key_file)
            except Exception as e:
                logging.error(f"Error reading encryption key: {e}")
                self._generate_new_key(key_file)
        else:
            self._generate_new_key(key_file)
        
        self.cipher = Fernet(self.key)
    
    def _generate_new_key(self, key_file):
        """Generate a new encryption key"""
        logging.info("Generating new encryption key")
        self.key = Fernet.generate_key()
        try:
            # Save with restricted permissions
            with open(key_file, "wb") as f:
                f.write(self.key)
            os.chmod(key_file, 0o600)  # Owner read/write only
            logging.info("New encryption key generated and saved")
        except Exception as e:
            logging.error(f"Error saving encryption key: {e}")
            # Continue with in-memory key only
            logging.warning("Using in-memory encryption key only (will be lost on restart)")
    
    def encrypt(self, data):
        """Encrypt data using Fernet symmetric encryption"""
        if not self.encrypt_data:
            return data
        
        try:
            if isinstance(data, str):
                return self.cipher.encrypt(data.encode()).decode()
            elif isinstance(data, bytes):
                return self.cipher.encrypt(data).decode()
            elif isinstance(data, dict) or isinstance(data, list):
                return self.cipher.encrypt(json.dumps(data).encode()).decode()
            else:
                raise TypeError("Unsupported data type for encryption")
        except Exception as e:
            logging.error(f"Encryption error: {e}")
            # Return unencrypted data if encryption fails
            return data
    
    def decrypt(self, encrypted_data):
        """Decrypt previously encrypted data"""
        if not self.encrypt_data:
            return encrypted_data
        
        try:
            if isinstance(encrypted_data, str):
                decrypted = self.cipher.decrypt(encrypted_data.encode())
                # Try to parse as JSON if possible
                try:
                    return json.loads(decrypted)
                except json.JSONDecodeError:
                    return decrypted.decode()
            elif isinstance(encrypted_data, bytes):
                return self.cipher.decrypt(encrypted_data).decode()
            else:
                raise TypeError("Unsupported data type for decryption")
        except Exception as e:
            logging.error(f"Decryption error: {e}")
            return None
    
    def anonymize(self, text):
        """Anonymize potentially sensitive information in text"""
        if not self.anonymize_input:
            return text
        
        # Patterns for common PII
        patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b(\+\d{1,2}\s?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b',
            "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
            "credit_card": r'\b(?:\d{4}[- ]?){3}\d{4}\b',
            "address": r'\b\d+\s+[A-Za-z0-9\s,]+(?:Avenue|Lane|Road|Boulevard|Drive|Street|Ave|Dr|Rd|Blvd|Ln|St)\.?\b',
            "name": r'\b(?:Mr\.|Mrs\.|Ms\.|Dr\.)\s+[A-Z][a-z]+\b'
        }
        
        try:
            anonymized = text
            for pii_type, pattern in patterns.items():
                anonymized = re.sub(pattern, f"[REDACTED {pii_type.upper()}]", anonymized)
            
            return anonymized
        except Exception as e:
            logging.error(f"Anonymization error: {e}")
            return text  # Return original text if anonymization fails
    
    def store_conversation(self, user_input, response, session_id=None):
        """Securely store a conversation exchange"""
        if session_id is None:
            session_id = str(uuid.uuid4())
        
        timestamp = datetime.datetime.now().isoformat()
        
        # Anonymize if enabled
        if self.anonymize_input:
            try:
                user_input = self.anonymize(user_input)
            except Exception as e:
                logging.error(f"Error anonymizing input: {e}")
        
        conversation_data = {
            "timestamp": timestamp,
            "user_input": user_input,
            "response": response,
            "local_only": self.local_only_mode
        }
        
        try:
            # Encrypt if enabled
            if self.encrypt_data:
                encrypted_data = self.encrypt(conversation_data)
                
                # Store encrypted data
                conversation_file = self.data_dir / f"conversation_{session_id}.enc"
                with open(conversation_file, "a") as f:
                    f.write(encrypted_data + "\n")
            else:
                # Store plaintext data
                conversation_file = self.data_dir / f"conversation_{session_id}.json"
                with open(conversation_file, "a") as f:
                    f.write(json.dumps(conversation_data) + "\n")
            
            logging.info(f"Conversation stored for session {session_id}")
        except Exception as e:
            logging.error(f"Error storing conversation: {e}")
        
        return session_id
    
    def get_conversations(self, session_id):
        """Retrieve stored conversations for a session"""
        try:
            if self.encrypt_data:
                conversation_file = self.data_dir / f"conversation_{session_id}.enc"
                if not conversation_file.exists():
                    return []
                
                conversations = []
                with open(conversation_file, "r") as f:
                    for line in f:
                        if line.strip():
                            decrypted = self.decrypt(line.strip())
                            if decrypted:
                                conversations.append(decrypted)
                
                return conversations
            else:
                conversation_file = self.data_dir / f"conversation_{session_id}.json"
                if not conversation_file.exists():
                    return []
                
                conversations = []
                with open(conversation_file, "r") as f:
                    for line in f:
                        if line.strip():
                            conversations.append(json.loads(line.strip()))
                
                return conversations
        except Exception as e:
            logging.error(f"Error retrieving conversations: {e}")
            return []
    
    def purge_data(self, session_id=None):
        """Permanently delete stored data"""
        try:
            if session_id:
                # Delete specific session
                for ext in [".enc", ".json"]:
                    file_path = self.data_dir / f"conversation_{session_id}{ext}"
                    if file_path.exists():
                        file_path.unlink()
                logging.info(f"Purged data for session {session_id}")
            else:
                # Delete all sessions
                for file_path in self.data_dir.glob("conversation_*"):
                    file_path.unlink()
                logging.info("Purged all conversation data")
        except Exception as e:
            logging.error(f"Error purging data: {e}")
    
    def enforce_retention_policy(self):
        """Delete data older than the retention period"""
        if self.data_retention_days <= 0:
            return
        
        try:
            cutoff_date = datetime.datetime.now() - datetime.timedelta(days=self.data_retention_days)
            
            for file_path in self.data_dir.glob("conversation_*"):
                file_stat = file_path.stat()
                file_time = datetime.datetime.fromtimestamp(file_stat.st_mtime)
                
                if file_time < cutoff_date:
                    file_path.unlink()
                    logging.info(f"Deleted {file_path} due to retention policy")
        except Exception as e:
            logging.error(f"Error enforcing retention policy: {e}")
    
    def generate_local_response(self, prompt):
        """Generate a response locally without using external APIs."""
        try:
            # Check if the prompt is related to legal topics
            legal_topic = self._detect_legal_topic(prompt)
            
            if legal_topic:
                return self._generate_legal_response(prompt, legal_topic)
            else:
                return (
                    "I'm currently in local-only mode and can only provide basic legal information. "
                    "This prompt doesn't appear to be related to law. Please ask a legal question, "
                    "or disable local-only mode in the settings to access more capabilities."
                )
        except Exception as e:
            logging.error(f"Error generating local response: {e}")
            return "I encountered an error while generating a local response. Please try again or check the settings."
    
    def suggest_autonomous_action(self, prompt, context=None):
        """
        In supervised autonomy mode, suggest actions that JesterGPT could take
        but require user approval before execution.
        
        Args:
            prompt (str): The user's input prompt
            context (dict, optional): Additional context for decision making
            
        Returns:
            dict: A dictionary containing suggested actions and their descriptions
        """
        if not self.supervised_autonomy:
            return None
            
        try:
            actions = []
            
            # Detect if the prompt is asking for research
            if any(word in prompt.lower() for word in ["research", "find", "look up", "search"]):
                actions.append({
                    "type": "research",
                    "description": "Search for relevant legal precedents and information online"
                })
            
            # Detect if the prompt is asking for document generation
            if any(word in prompt.lower() for word in ["write", "draft", "create", "document"]):
                actions.append({
                    "type": "document",
                    "description": "Draft a legal document based on your requirements"
                })
            
            return actions if actions else None
            
        except Exception as e:
            logging.error(f"Error suggesting autonomous actions: {e}")
            return None
    
    def execute_approved_action(self, action_type, action_details, user_modifications=None):
        """
        Execute an action that has been approved by the user.
        
        Args:
            action_type (str): The type of action to execute
            action_details (dict): Details about the action
            user_modifications (dict, optional): Any modifications made by the user
            
        Returns:
            dict: Results of the executed action
        """
        try:
            # This is a placeholder for actual implementation
            # In a real system, this would connect to various APIs and services
            
            results = {
                "status": "completed",
                "message": f"The {action_type} action was simulated successfully.",
                "details": "This is a simulation of the action execution. In a full implementation, "
                           "this would perform the actual task using appropriate APIs and services."
            }
            
            # Log the action for accountability
            self._log_autonomous_action(action_type, action_details, user_modifications, results)
            
            return results
            
        except Exception as e:
            logging.error(f"Error executing approved action: {e}")
            return {
                "status": "failed",
                "message": f"Failed to execute {action_type} action: {str(e)}",
                "details": "The action could not be completed due to an error."
            }
    
    def _log_autonomous_action(self, action_type, action_details, user_modifications, results):
        """Log autonomous actions for accountability and review."""
        try:
            log_entry = {
                "timestamp": datetime.datetime.now().isoformat(),
                "action_type": action_type,
                "action_details": action_details,
                "user_modifications": user_modifications,
                "results": results
            }
            
            log_file = self.data_dir / "autonomy_log.json"
            
            # Create or append to the log file
            if log_file.exists():
                with open(log_file, 'r') as f:
                    try:
                        logs = json.load(f)
                    except json.JSONDecodeError:
                        logs = []
            else:
                logs = []
            
            logs.append(log_entry)
            
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            logging.error(f"Error logging autonomous action: {e}")
    
    def _detect_legal_topic(self, prompt):
        """Detect if the prompt is related to a legal topic."""
        # ... existing code ...

# Create a global instance
privacy_manager = PrivacyManager() 