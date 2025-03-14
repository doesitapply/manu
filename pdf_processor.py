import logging
import os
import re
import io
from typing import Dict, List, Optional, Tuple, Union
import tempfile

# Configure logging
logger = logging.getLogger(__name__)

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    logger.warning("PyPDF2 not available. PDF processing will be limited.")
    PYPDF2_AVAILABLE = False

class PDFProcessor:
    """
    Utility class for processing PDF files in JesterGPT.
    Provides functionality for:
    - Extracting text from PDFs
    - Analyzing document structure
    - Extracting metadata
    - Identifying legal document types
    - Splitting PDFs into sections
    """
    
    def __init__(self):
        """Initialize the PDF processor."""
        self.logger = logging.getLogger(__name__)
        
        if not PYPDF2_AVAILABLE:
            self.logger.warning("PyPDF2 not available. PDF processing will be limited.")
    
    def extract_text(self, pdf_file: Union[str, bytes, io.BytesIO]) -> str:
        """
        Extract text from a PDF file.
        
        Args:
            pdf_file: Path to PDF file, bytes, or BytesIO object
            
        Returns:
            str: Extracted text from the PDF
        """
        if not PYPDF2_AVAILABLE:
            return "PDF text extraction not available. Please install PyPDF2."
        
        try:
            # Handle different input types
            if isinstance(pdf_file, str):
                # It's a file path
                reader = PyPDF2.PdfReader(pdf_file)
            else:
                # It's bytes or BytesIO
                reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from all pages
            text = ""
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            return text
        except Exception as e:
            self.logger.error(f"Error extracting text from PDF: {e}")
            return f"Error extracting text from PDF: {str(e)}"
    
    def extract_metadata(self, pdf_file: Union[str, bytes, io.BytesIO]) -> Dict:
        """
        Extract metadata from a PDF file.
        
        Args:
            pdf_file: Path to PDF file, bytes, or BytesIO object
            
        Returns:
            dict: Metadata from the PDF
        """
        if not PYPDF2_AVAILABLE:
            return {"error": "PDF metadata extraction not available. Please install PyPDF2."}
        
        try:
            # Handle different input types
            if isinstance(pdf_file, str):
                # It's a file path
                reader = PyPDF2.PdfReader(pdf_file)
            else:
                # It's bytes or BytesIO
                reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract metadata
            metadata = reader.metadata
            
            # Convert to dictionary
            result = {}
            if metadata:
                for key in metadata:
                    if key and metadata[key]:
                        # Clean up the key name
                        clean_key = key
                        if key.startswith('/'):
                            clean_key = key[1:]
                        result[clean_key] = str(metadata[key])
            
            # Add basic document info
            result["pages"] = len(reader.pages)
            
            return result
        except Exception as e:
            self.logger.error(f"Error extracting metadata from PDF: {e}")
            return {"error": f"Error extracting metadata from PDF: {str(e)}"}
    
    def identify_document_type(self, text: str) -> str:
        """
        Identify the type of legal document based on its content.
        
        Args:
            text: Text content of the document
            
        Returns:
            str: Identified document type
        """
        text_lower = text.lower()
        
        # Check for common legal document types
        if re.search(r'\bagreement\b', text_lower) or re.search(r'\bcontract\b', text_lower):
            if re.search(r'\bemployment\b', text_lower):
                return "Employment Agreement"
            elif re.search(r'\bnon-disclosure\b', text_lower) or re.search(r'\bnda\b', text_lower):
                return "Non-Disclosure Agreement"
            elif re.search(r'\blease\b', text_lower):
                return "Lease Agreement"
            elif re.search(r'\bpurchase\b', text_lower):
                return "Purchase Agreement"
            else:
                return "General Agreement/Contract"
        
        elif re.search(r'\bmotion\b', text_lower):
            return "Legal Motion"
        
        elif re.search(r'\bbrief\b', text_lower):
            return "Legal Brief"
        
        elif re.search(r'\baffidavit\b', text_lower):
            return "Affidavit"
        
        elif re.search(r'\bwill\b', text_lower) and re.search(r'\btestament\b', text_lower):
            return "Last Will and Testament"
        
        elif re.search(r'\bpower\s+of\s+attorney\b', text_lower):
            return "Power of Attorney"
        
        elif re.search(r'\bpatent\b', text_lower):
            return "Patent Document"
        
        elif re.search(r'\btrademark\b', text_lower):
            return "Trademark Document"
        
        elif re.search(r'\bcopyright\b', text_lower):
            return "Copyright Document"
        
        # If no specific type is identified
        return "Unknown Legal Document"
    
    def extract_sections(self, text: str) -> Dict[str, str]:
        """
        Extract sections from a legal document.
        
        Args:
            text: Text content of the document
            
        Returns:
            dict: Dictionary of section names and their content
        """
        sections = {}
        
        # Look for section patterns like "1. Introduction" or "Section 1: Introduction"
        section_patterns = [
            r'(?:^|\n)(?:Section\s+)?(\d+(?:\.\d+)*)[\.:\s]+([^\n]+)(?:\n|$)',
            r'(?:^|\n)(?:ARTICLE|Article)\s+(\d+|[IVXLCDM]+)[\.:\s]+([^\n]+)(?:\n|$)',
            r'(?:^|\n)([A-Z][A-Z\s]+)(?:\n|$)'
        ]
        
        current_section = "Preamble"
        current_content = []
        
        lines = text.split('\n')
        for line in lines:
            matched = False
            for pattern in section_patterns:
                match = re.search(pattern, line)
                if match:
                    # Save the previous section
                    if current_content:
                        sections[current_section] = '\n'.join(current_content)
                    
                    # Start a new section
                    if len(match.groups()) > 1:
                        current_section = f"{match.group(1)}. {match.group(2)}"
                    else:
                        current_section = match.group(1)
                    
                    current_content = []
                    matched = True
                    break
            
            if not matched:
                current_content.append(line)
        
        # Save the last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def summarize_document(self, text: str, max_length: int = 500) -> str:
        """
        Generate a simple summary of a legal document.
        
        Args:
            text: Text content of the document
            max_length: Maximum length of the summary
            
        Returns:
            str: Summary of the document
        """
        # Identify document type
        doc_type = self.identify_document_type(text)
        
        # Extract sections
        sections = self.extract_sections(text)
        
        # Create a summary
        summary = f"Document Type: {doc_type}\n\n"
        
        # Add section overview
        summary += f"Document contains {len(sections)} sections:\n"
        for i, section_name in enumerate(sections.keys()):
            if i < 10:  # Limit to first 10 sections
                summary += f"- {section_name}\n"
            else:
                summary += f"- ... and {len(sections) - 10} more sections\n"
                break
        
        # Ensure the summary doesn't exceed max_length
        if len(summary) > max_length:
            summary = summary[:max_length - 3] + "..."
        
        return summary

# Initialize a global instance
pdf_processor = PDFProcessor() 