# PDF Processing in JesterGPT

JesterGPT includes advanced PDF processing capabilities for legal document analysis. This document explains how to use these features and how they work.

## Features

The PDF processing module provides the following features:

1. **Text Extraction**: Extract text from PDF files with page markers
2. **Metadata Extraction**: Extract document metadata (author, creation date, etc.)
3. **Document Type Identification**: Automatically identify the type of legal document
4. **Section Extraction**: Extract sections from legal documents based on common formatting patterns
5. **Document Summarization**: Generate summaries of legal documents

## Requirements

The PDF processing functionality requires the following Python packages:

- PyPDF2 (>= 3.0.0): For PDF parsing and text extraction
- reportlab (>= 4.0.0): For creating PDFs (used in testing)

These dependencies are included in the `requirements.txt` file and should be installed automatically when setting up JesterGPT.

## Usage

### In the Web Interface

1. Navigate to the JesterGPT web interface
2. Click on the "Upload a document for analysis" button
3. Select a PDF file from your computer
4. The system will automatically:
   - Extract text from the PDF
   - Analyze the document structure
   - Identify the document type
   - Extract metadata
   - Generate a summary

### Programmatically

You can also use the PDF processing functionality programmatically:

```python
from pdf_processor import pdf_processor

# Extract text from a PDF file
text = pdf_processor.extract_text("path/to/document.pdf")

# Extract metadata
metadata = pdf_processor.extract_metadata("path/to/document.pdf")

# Identify document type
doc_type = pdf_processor.identify_document_type(text)

# Extract sections
sections = pdf_processor.extract_sections(text)

# Generate a summary
summary = pdf_processor.summarize_document(text)
```

## Document Type Identification

The system can identify the following types of legal documents:

- Employment Agreement
- Non-Disclosure Agreement
- Lease Agreement
- Purchase Agreement
- General Agreement/Contract
- Legal Motion
- Legal Brief
- Affidavit
- Last Will and Testament
- Power of Attorney
- Patent Document
- Trademark Document
- Copyright Document

If the document type cannot be determined, it will be labeled as "Unknown Legal Document".

## Section Extraction

The system uses regular expressions to identify sections in legal documents based on common formatting patterns:

1. Numbered sections (e.g., "1. Introduction", "1.1 Background")
2. Article-based sections (e.g., "ARTICLE I: DEFINITIONS")
3. ALL CAPS headers (e.g., "TERMS AND CONDITIONS")

## Testing

You can test the PDF processing functionality using the included test script:

```bash
python test_pdf_processor.py
```

This script:
1. Creates a sample PDF document
2. Tests all PDF processing functions
3. Reports the results

## Troubleshooting

### PyPDF2 Not Installed

If you see the error "PyPDF2 not installed", run:

```bash
pip install PyPDF2>=3.0.0
```

### PDF Text Extraction Issues

If text extraction produces unexpected results:

1. Check if the PDF contains actual text (not just images)
2. For scanned documents, OCR processing is required (not included in this module)
3. Some PDFs may have security settings that prevent text extraction

### Memory Issues with Large PDFs

For very large PDFs, you may encounter memory issues. In such cases:

1. Process the PDF page by page
2. Increase the available memory for the application
3. Consider using a more efficient PDF processing library for your specific use case 