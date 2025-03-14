#!/usr/bin/env python3
"""
Test script for the PDF processor.
This script tests the functionality of the PDFProcessor class.
"""

import os
import sys
import logging
import io
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import the PDF processor
try:
    from pdf_processor import pdf_processor, PYPDF2_AVAILABLE
    logger.info(f"PyPDF2 available: {PYPDF2_AVAILABLE}")
except ImportError as e:
    logger.error(f"Error importing pdf_processor: {e}")
    sys.exit(1)

def create_sample_pdf():
    """Create a sample PDF file for testing."""
    try:
        import PyPDF2
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # Create a sample PDF using reportlab
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        
        # Add some text
        c.setFont("Helvetica", 12)
        c.drawString(100, 750, "SAMPLE LEGAL DOCUMENT")
        c.drawString(100, 730, "CONFIDENTIAL")
        
        # Add a section header
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, 700, "1. INTRODUCTION")
        
        # Add some content
        c.setFont("Helvetica", 12)
        c.drawString(100, 680, "This is a sample legal document created for testing purposes.")
        c.drawString(100, 660, "It contains multiple sections and legal terminology.")
        
        # Add another section
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, 630, "2. TERMS AND CONDITIONS")
        
        # Add some content
        c.setFont("Helvetica", 12)
        c.drawString(100, 610, "2.1 The parties agree to the following terms:")
        c.drawString(120, 590, "a) This is a sample agreement for testing.")
        c.drawString(120, 570, "b) No actual legal implications are intended.")
        
        # Add a third section
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, 540, "3. SIGNATURES")
        
        # Add signature lines
        c.setFont("Helvetica", 12)
        c.drawString(100, 520, "Party A: ____________________")
        c.drawString(100, 500, "Party B: ____________________")
        c.drawString(100, 480, "Date: ______________________")
        
        # Save the PDF
        c.save()
        
        # Get the PDF data
        buffer.seek(0)
        return buffer
    except ImportError:
        logger.error("reportlab not installed. Cannot create sample PDF.")
        return None

def test_pdf_processor():
    """Test the PDF processor functionality."""
    logger.info("Testing PDF processor...")
    
    # Check if PyPDF2 is available
    if not PYPDF2_AVAILABLE:
        logger.error("PyPDF2 is not available. Cannot run tests.")
        return False
    
    # Create a sample PDF
    pdf_buffer = create_sample_pdf()
    if not pdf_buffer:
        logger.error("Failed to create sample PDF.")
        return False
    
    # Test text extraction
    logger.info("Testing text extraction...")
    text = pdf_processor.extract_text(pdf_buffer)
    if not text:
        logger.error("Failed to extract text from PDF.")
        return False
    logger.info(f"Extracted text (first 100 chars): {text[:100]}...")
    
    # Test metadata extraction
    logger.info("Testing metadata extraction...")
    pdf_buffer.seek(0)  # Reset buffer position
    metadata = pdf_processor.extract_metadata(pdf_buffer)
    logger.info(f"Extracted metadata: {metadata}")
    
    # Test document type identification
    logger.info("Testing document type identification...")
    doc_type = pdf_processor.identify_document_type(text)
    logger.info(f"Identified document type: {doc_type}")
    
    # Test section extraction
    logger.info("Testing section extraction...")
    sections = pdf_processor.extract_sections(text)
    logger.info(f"Extracted {len(sections)} sections: {list(sections.keys())}")
    
    # Test document summarization
    logger.info("Testing document summarization...")
    summary = pdf_processor.summarize_document(text)
    logger.info(f"Generated summary (first 100 chars): {summary[:100]}...")
    
    logger.info("All tests completed successfully!")
    return True

if __name__ == "__main__":
    success = test_pdf_processor()
    if success:
        logger.info("PDF processor tests passed!")
        sys.exit(0)
    else:
        logger.error("PDF processor tests failed!")
        sys.exit(1) 