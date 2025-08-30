import os
import json
import logging
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, File, Form, UploadFile, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.agents.compliance_agent import ComplianceAgent
from src.schemas.compliance import (
    ComplianceAnalysisRequest,
    ComplianceAnalysisResult,
    FeatureSubmission,
    AnalysisHistoryResponse,
    FeatureCategory
)
from src.utils.validation import validate_feature_submission, validate_uuid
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


class AnalyzeRequest(BaseModel):
    user_id: str
    jurisdiction: str
    feature_name: str
    feature_description: str
    category: FeatureCategory
    internal_terms: Optional[str] = None


class AnalyzeResponse(BaseModel):
    feature_id: str
    compliance_flag: str
    reasoning: str
    confidence_score: float
    related_regulations: List[str]
    processing_time_ms: int
    analysis_version: str
    llm_model_used: str
    timestamp: str


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_feature(
    user_id: str = Form(...),
    jurisdiction: str = Form(...),
    feature_name: str = Form(...),
    feature_description: str = Form(...),
    category: FeatureCategory = Form(...),
    internal_terms: Optional[str] = Form(None),
    documents: List[UploadFile] = File(default=[])
):
    """
    Analyze a feature for compliance requirements.
    
    Args:
        user_id: UUID of the user requesting analysis
        jurisdiction: Jurisdiction for compliance analysis
        feature_name: Name of the feature to analyze
        feature_description: Description of the feature
        category: Category of the feature
        internal_terms: JSON string of internal terminology (optional)
        documents: List of uploaded documents (optional)
        
    Returns:
        AnalyzeResponse: Compliance analysis results
        
    Raises:
        HTTPException: If validation fails or analysis errors occur
    """
    try:
        # Validate required fields
        validation_data = {
            "user_id": user_id,
            "jurisdiction": jurisdiction,
            "feature_name": feature_name,
            "feature_description": feature_description,
            "category": category
        }
        
        validation_error = validate_feature_submission(validation_data)
        if validation_error:
            raise HTTPException(status_code=400, detail=validation_error)

        # Validate file uploads
        max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
        max_files = 5
        allowed_mime_types = get_allowed_mime_types()
        
        if len(documents) > max_files:
            raise HTTPException(
                status_code=400, 
                detail=f"Too many files. Maximum {max_files} files allowed."
            )

        # Process uploaded documents
        document_contents = []
        for document in documents:
            if document.filename:  # Only process if file was actually uploaded
                # Validate file size
                file_content = await document.read()
                if not validate_file_size(len(file_content), max_file_size_mb):
                    raise HTTPException(
                        status_code=400,
                        detail=f"File {document.filename} exceeds maximum size of {max_file_size_mb}MB"
                    )
                
                # Validate file type
                if document.content_type not in allowed_mime_types:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Invalid file type for {document.filename}. Allowed types: {', '.join(allowed_mime_types)}"
                    )
                
                try:
                    content = await process_document(
                        file_content, 
                        document.filename, 
                        document.content_type or "application/octet-stream"
                    )
                    document_contents.append(content)
                except Exception as e:
                    logger.warning(f"Failed to process document {document.filename}: {e}")
                    # Continue processing other documents

        # Parse internal terms if provided
        internal_terms_dict = None
        if internal_terms:
            try:
                internal_terms_dict = json.loads(internal_terms)
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="Invalid JSON format for internal_terms")

        # Prepare the analysis request
        feature_submission = FeatureSubmission(
            feature_name=feature_name,
            feature_description=feature_description,
            category=category,
            internal_terms=internal_terms_dict
        )
        
        analysis_request = ComplianceAnalysisRequest(
            user_id=user_id,
            jurisdiction=jurisdiction,
            feature=feature_submission
        )

        # Add document contents to context if any were processed
        if document_contents:
            # This would be handled in the agent's context building
            pass

        # Run the compliance analysis
        result = await get_compliance_agent().analyze_feature(analysis_request)

        return AnalyzeResponse(
            feature_id=result.feature_id,
            compliance_flag=result.compliance_flag.value,
            reasoning=result.reasoning,
            confidence_score=result.confidence_score,
            related_regulations=result.related_regulations,
            processing_time_ms=result.processing_time_ms,
            analysis_version=result.analysis_version,
            llm_model_used=result.llm_model_used,
            timestamp=datetime.utcnow().isoformat() + "Z"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Compliance analysis error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@router.get("/history/{user_id}", response_model=AnalysisHistoryResponse)
async def get_analysis_history(
    user_id: str,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """
    Get analysis history for a user.
    
    Args:
        user_id: UUID of the user
        limit: Maximum number of results to return (1-100)
        offset: Number of results to skip
        
    Returns:
        AnalysisHistoryResponse: User's analysis history
        
    Raises:
        HTTPException: If user_id is invalid
    """
    try:
        if not validate_uuid(user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        # TODO: Implement actual database query
        # For now, return placeholder response
        return AnalysisHistoryResponse(
            user_id=user_id,
            analyses=[],
            total=0,
            limit=limit,
            offset=offset
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"History fetch error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch analysis history: {str(e)}"
        )


@router.get("/export/{user_id}")
async def export_analysis_results(
    user_id: str,
    format: str = Query("csv", regex="^csv$")
):
    """
    Export analysis results as CSV.
    
    Args:
        user_id: UUID of the user
        format: Export format (currently only 'csv' supported)
        
    Returns:
        StreamingResponse: CSV file download
        
    Raises:
        HTTPException: If user_id is invalid or format unsupported
    """
    try:
        if not validate_uuid(user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        if format != "csv":
            raise HTTPException(
                status_code=400, 
                detail="Only CSV format is currently supported"
            )

        # TODO: Implement actual CSV generation from database
        # For now, return placeholder CSV
        csv_content = """feature_id,feature_name,compliance_flag,reasoning,confidence_score,related_regulations,analyzed_at
placeholder-id,Sample Feature,required,Sample reasoning,0.95,"GDPR,CCPA",2024-01-15T10:30:00Z"""

        def generate_csv():
            yield csv_content

        return StreamingResponse(
            generate_csv(),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=compliance-analysis-{user_id}.csv"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Export failed: {str(e)}"
        )
