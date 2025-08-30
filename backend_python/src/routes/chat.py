import os
import json
import logging
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from pydantic import BaseModel, Field

from src.agents.compliance_agent import ComplianceAgent
from src.schemas.compliance import (
    ComplianceAnalysisRequest,
    ComplianceAnalysisResult,
    FeatureSubmission,
    FeatureCategory
)
from src.utils.validation import validate_feature_submission
from src.utils.document_processor import process_document, get_allowed_mime_types, validate_file_size

logger = logging.getLogger(__name__)

router = APIRouter()

# Global compliance agent instance (lazy initialization)
_compliance_agent: Optional[ComplianceAgent] = None


def get_compliance_agent() -> ComplianceAgent:
    """Get or create the global compliance agent instance."""
    global _compliance_agent
    if _compliance_agent is None:
        _compliance_agent = ComplianceAgent()
    return _compliance_agent


class ChatMessageRequest(BaseModel):
    user_id: str = Field(..., description="UUID of the user sending the message")
    jurisdiction: str = Field(..., min_length=2, description="Jurisdiction for compliance analysis")
    message: str = Field(..., min_length=1, description="Message content to analyze")
    category: Optional[FeatureCategory] = Field(
        default=FeatureCategory.COMMUNICATION, 
        description="Category of the message content"
    )


class ChatUploadRequest(BaseModel):
    user_id: str = Field(..., description="UUID of the user uploading the file")
    jurisdiction: str = Field(..., min_length=2, description="Jurisdiction for compliance analysis")
    description: Optional[str] = Field(None, description="Optional description of the file content")
    category: Optional[FeatureCategory] = Field(
        default=FeatureCategory.OTHER, 
        description="Category of the file content"
    )


class ChatAnalysisResponse(BaseModel):
    feature_id: str = Field(..., description="Unique identifier for the analysis")
    compliance_flag: str = Field(..., description="Compliance requirement flag")
    reasoning: str = Field(..., description="Detailed reasoning for the compliance decision")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score of the analysis")
    related_regulations: List[str] = Field(default_factory=list, description="List of related regulations")
    processing_time_ms: int = Field(..., description="Processing time in milliseconds")
    timestamp: str = Field(..., description="Timestamp of the analysis")
    input_type: str = Field(..., description="Type of input analyzed (message or file)")


@router.post("/message", response_model=ChatAnalysisResponse)
async def analyze_message(request: ChatMessageRequest):
    """
    Analyze a text message for compliance requirements.
    
    Args:
        request: Chat message request containing user ID, jurisdiction, and message content
        
    Returns:
        ChatAnalysisResponse: Compliance analysis results for the message
        
    Raises:
        HTTPException: If validation fails or analysis errors occur
    """
    try:
        # Validate required fields
        validation_data = {
            "user_id": request.user_id,
            "jurisdiction": request.jurisdiction,
            "feature_name": f"Chat Message Analysis",
            "feature_description": request.message,
            "category": request.category
        }
        
        validation_error = validate_feature_submission(validation_data)
        if validation_error:
            raise HTTPException(status_code=400, detail=validation_error)

        # Prepare the analysis request
        feature_submission = FeatureSubmission(
            feature_name="Chat Message Analysis",
            feature_description=request.message,
            category=request.category
        )
        
        analysis_request = ComplianceAnalysisRequest(
            user_id=request.user_id,
            jurisdiction=request.jurisdiction,
            feature=feature_submission
        )

        # Run the compliance analysis
        result = await get_compliance_agent().analyze_feature(analysis_request)

        return ChatAnalysisResponse(
            feature_id=result.feature_id,
            compliance_flag=result.compliance_flag,
            reasoning=result.reasoning,
            confidence_score=result.confidence_score,
            related_regulations=result.related_regulations,
            processing_time_ms=result.processing_time_ms,
            timestamp=datetime.now(timezone.utc).isoformat() + "Z",
            input_type="message"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Message compliance analysis error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Message analysis failed: {str(e)}"
        )


@router.post("/upload", response_model=ChatAnalysisResponse)
async def analyze_upload(
    user_id: str = Form(...),
    jurisdiction: str = Form(...),
    description: Optional[str] = Form(None),
    category: FeatureCategory = Form(FeatureCategory.OTHER),
    file: UploadFile = File(...)
):
    """
    Analyze an uploaded file for compliance requirements.
    
    Args:
        user_id: UUID of the user uploading the file
        jurisdiction: Jurisdiction for compliance analysis
        description: Optional description of the file content
        category: Category of the file content
        file: The uploaded file to analyze
        
    Returns:
        ChatAnalysisResponse: Compliance analysis results for the file
        
    Raises:
        HTTPException: If validation fails or analysis errors occur
    """
    try:
        # Validate required fields
        validation_data = {
            "user_id": user_id,
            "jurisdiction": jurisdiction,
            "feature_name": f"File Upload Analysis: {file.filename}",
            "feature_description": description or f"Uploaded file: {file.filename}",
            "category": category
        }
        
        validation_error = validate_feature_submission(validation_data)
        if validation_error:
            raise HTTPException(status_code=400, detail=validation_error)

        # Validate file upload
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")

        max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
        allowed_mime_types = get_allowed_mime_types()
        
        # Read file content
        file_content = await file.read()
        
        # Validate file size
        if not validate_file_size(len(file_content), max_file_size_mb):
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} exceeds maximum size of {max_file_size_mb}MB"
            )
        
        # Validate file type
        if file.content_type and file.content_type not in allowed_mime_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type for {file.filename}. Allowed types: {', '.join(allowed_mime_types)}"
            )
        
        # Process the document
        try:
            document_content = await process_document(
                file_content, 
                file.filename, 
                file.content_type or "application/octet-stream"
            )
        except Exception as e:
            logger.warning(f"Failed to process document {file.filename}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to process file {file.filename}: {str(e)}"
            )

        # Prepare the analysis request with file content
        feature_description = f"File Upload Analysis: {file.filename}"
        if description:
            feature_description += f" - {description}"
        
        # Include document content in the feature description for analysis
        feature_description += f"\n\nFile Content:\n{document_content}"
        
        feature_submission = FeatureSubmission(
            feature_name=f"File Upload: {file.filename}",
            feature_description=feature_description,
            category=category
        )
        
        analysis_request = ComplianceAnalysisRequest(
            user_id=user_id,
            jurisdiction=jurisdiction,
            feature=feature_submission
        )

        # Run the compliance analysis
        result = await get_compliance_agent().analyze_feature(analysis_request)

        return ChatAnalysisResponse(
            feature_id=result.feature_id,
            compliance_flag=result.compliance_flag,
            reasoning=result.reasoning,
            confidence_score=result.confidence_score,
            related_regulations=result.related_regulations,
            processing_time_ms=result.processing_time_ms,
            timestamp=datetime.now(timezone.utc).isoformat(),
            input_type="file"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File compliance analysis error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"File analysis failed: {str(e)}"
        )
