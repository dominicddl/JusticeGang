import io
import logging
from typing import List, Dict
from pathlib import Path
try:
    from docx import Document
except ImportError:
    Document = None
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None
from src.schemas.compliance import KeyInformation

logger = logging.getLogger(__name__)


async def process_document(file_content: bytes, filename: str, content_type: str) -> str:
    """
    Process uploaded document and extract text content.
    
    Args:
        file_content: Binary content of the file
        filename: Name of the uploaded file
        content_type: MIME type of the file
        
    Returns:
        str: Extracted text content
        
    Raises:
        ValueError: If file type is unsupported
        Exception: If processing fails
    """
    try:
        if content_type == "application/pdf":
            return await process_pdf(file_content)
        elif content_type in [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword"
        ]:
            return await process_word(file_content)
        elif content_type in ["text/plain", "text/markdown"]:
            return file_content.decode("utf-8")
        else:
            raise ValueError(f"Unsupported file type: {content_type}")
            
    except Exception as e:
        logger.error(f"Failed to process document {filename}: {e}")
        raise


async def process_pdf(file_content: bytes) -> str:
    """
    Extract text from PDF file.
    
    Args:
        file_content: Binary content of the PDF file
        
    Returns:
        str: Extracted text content
    """
    if PyPDF2 is None:
        return f"[PDF Content - {len(file_content)} bytes]\nPDF processing requires PyPDF2 package. Please install it and convert to text format for analysis."
    
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        text_content = []
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text_content.append(page.extract_text())
        
        return "\n".join(text_content)
        
    except Exception as e:
        logger.warning(f"PDF processing failed: {e}")
        # Return placeholder for now to avoid breaking the flow
        return f"[PDF Content - {len(file_content)} bytes]\nPDF processing failed. Please convert to text format for analysis."


async def process_word(file_content: bytes) -> str:
    """
    Extract text from Word document.
    
    Args:
        file_content: Binary content of the Word file
        
    Returns:
        str: Extracted text content
    """
    if Document is None:
        return f"[Word Document - {len(file_content)} bytes]\nWord processing requires python-docx package. Please install it and convert to text format for analysis."
    
    try:
        doc_file = io.BytesIO(file_content)
        document = Document(doc_file)
        
        text_content = []
        for paragraph in document.paragraphs:
            text_content.append(paragraph.text)
        
        return "\n".join(text_content)
        
    except Exception as e:
        raise Exception(f"Failed to process Word document: {e}")


def extract_key_information(content: str) -> KeyInformation:
    """
    Extract key compliance-related information from document content.
    
    Args:
        content: Text content to analyze
        
    Returns:
        KeyInformation: Structured information about compliance-relevant content
    """
    data_processing_keywords = [
        "data collection", "personal data", "user data", "analytics", "tracking",
        "cookies", "storage", "database", "logs", "metrics"
    ]
    
    user_interaction_keywords = [
        "user input", "form", "upload", "download", "share", "post", "comment",
        "message", "chat", "communication", "social"
    ]
    
    geographic_keywords = [
        "location", "geolocation", "GPS", "region", "country", "jurisdiction",
        "cross-border", "international", "EU", "US", "GDPR", "CCPA"
    ]
    
    age_keywords = [
        "age", "minor", "child", "children", "under 13", "under 16", "under 18",
        "parental consent", "age verification", "COPPA"
    ]

    content_lower = content.lower()
    
    return KeyInformation(
        data_processing=[
            keyword for keyword in data_processing_keywords 
            if keyword.lower() in content_lower
        ],
        user_interactions=[
            keyword for keyword in user_interaction_keywords 
            if keyword.lower() in content_lower
        ],
        geographic_references=[
            keyword for keyword in geographic_keywords 
            if keyword.lower() in content_lower
        ],
        age_references=[
            keyword for keyword in age_keywords 
            if keyword.lower() in content_lower
        ]
    )


def get_allowed_mime_types() -> List[str]:
    """
    Get list of allowed MIME types for file uploads.
    
    Returns:
        List[str]: List of allowed MIME types
    """
    return [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword",
        "text/plain",
        "text/markdown"
    ]


def validate_file_size(file_size: int, max_size_mb: int = 10) -> bool:
    """
    Validate if file size is within allowed limits.
    
    Args:
        file_size: Size of the file in bytes
        max_size_mb: Maximum allowed size in MB
        
    Returns:
        bool: True if file size is acceptable, False otherwise
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    return file_size <= max_size_bytes
