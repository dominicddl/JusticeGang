import re
from typing import Optional, List
from pydantic import ValidationError
from src.schemas.compliance import FeatureSubmissionValidation, FeatureCategory


SUPPORTED_JURISDICTIONS = [
    "US", "US-CA", "EU", "UK", "France", "Germany", "Canada",
    "China", "Japan", "India", "Brazil", "Australia"
]

FEATURE_CATEGORIES: List[str] = [category.value for category in FeatureCategory]


def validate_feature_submission(data: dict) -> Optional[str]:
    """
    Validate feature submission data.
    
    Args:
        data: Dictionary containing feature submission data
        
    Returns:
        Optional[str]: Error message if validation fails, None if successful
    """
    try:
        FeatureSubmissionValidation(**data)
        return None
    except ValidationError as e:
        error_messages = []
        for error in e.errors():
            field = ".".join(str(x) for x in error["loc"])
            message = error["msg"]
            error_messages.append(f"{field}: {message}")
        return "; ".join(error_messages)
    except Exception as e:
        return f"Validation failed: {str(e)}"


def validate_jurisdiction(jurisdiction: str) -> bool:
    """
    Validate if the jurisdiction is supported.
    
    Args:
        jurisdiction: Jurisdiction code to validate
        
    Returns:
        bool: True if jurisdiction is supported, False otherwise
    """
    return jurisdiction in SUPPORTED_JURISDICTIONS


def sanitize_input(input_text: str) -> str:
    """
    Basic input sanitization to remove potentially harmful characters.
    
    Args:
        input_text: Text to sanitize
        
    Returns:
        str: Sanitized text
    """
    # Remove HTML-like tags and trim whitespace
    sanitized = re.sub(r"[<>]", "", input_text.strip())
    return sanitized


def validate_uuid(uuid_string: str) -> bool:
    """
    Validate UUID format.
    
    Args:
        uuid_string: String to validate as UUID
        
    Returns:
        bool: True if valid UUID format, False otherwise
    """
    uuid_pattern = re.compile(
        r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
        re.IGNORECASE
    )
    return bool(uuid_pattern.match(uuid_string))


def validate_file_type(filename: str, allowed_extensions: List[str] = None) -> bool:
    """
    Validate file type based on extension.
    
    Args:
        filename: Name of the file
        allowed_extensions: List of allowed file extensions
        
    Returns:
        bool: True if file type is allowed, False otherwise
    """
    if allowed_extensions is None:
        allowed_extensions = [".pdf", ".docx", ".doc", ".txt", ".md"]
    
    file_extension = filename.lower().split(".")[-1] if "." in filename else ""
    return f".{file_extension}" in [ext.lower() for ext in allowed_extensions]
