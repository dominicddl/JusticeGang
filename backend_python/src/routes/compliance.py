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
from src.rag.rag import get_rag_database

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

        # Get relevant regulatory context from RAG database
        regulatory_context = ""
        try:
            rag_db = get_rag_database()
            regulatory_context = await rag_db.get_relevant_context(
                feature_description=feature_description,
                jurisdiction=jurisdiction,
                max_context_length=4000
            )
            logger.info(f"Retrieved regulatory context of {len(regulatory_context)} characters")
        except Exception as e:
            logger.warning(f"Failed to get regulatory context from RAG: {e}")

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


# RAG Database Management Endpoints

class RAGSearchRequest(BaseModel):
    query: str
    jurisdiction: Optional[str] = None
    framework: Optional[str] = None
    top_k: int = 5


class RAGSearchResponse(BaseModel):
    results: List[dict]
    total_results: int
    query: str
    jurisdiction_filter: Optional[str]


class RAGStatsResponse(BaseModel):
    total_chunks: int
    total_documents: int
    jurisdictions: dict
    frameworks: dict
    collection_name: str


@router.post("/rag/search", response_model=RAGSearchResponse)
async def search_regulations(request: RAGSearchRequest):
    """
    Search regulations in the RAG database.
    
    Args:
        request: Search request parameters
        
    Returns:
        RAGSearchResponse: Search results from the RAG database
        
    Raises:
        HTTPException: If search fails
    """
    try:
        rag_db = get_rag_database()
        
        results = await rag_db.search(
            query=request.query,
            top_k=request.top_k,
            jurisdiction_filter=request.jurisdiction,
            framework_filter=request.framework
        )
        
        # Convert results to dict format
        result_dicts = []
        for result in results:
            result_dicts.append({
                "content": result.content,
                "score": result.score,
                "metadata": result.metadata,
                "document_id": result.document_id,
                "chunk_id": result.chunk_id
            })
        
        return RAGSearchResponse(
            results=result_dicts,
            total_results=len(result_dicts),
            query=request.query,
            jurisdiction_filter=request.jurisdiction
        )
        
    except Exception as e:
        logger.error(f"RAG search error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/rag/stats", response_model=RAGStatsResponse)
async def get_rag_stats():
    """
    Get RAG database statistics.
    
    Returns:
        RAGStatsResponse: Database statistics
        
    Raises:
        HTTPException: If stats retrieval fails
    """
    try:
        rag_db = get_rag_database()
        stats = rag_db.get_collection_stats()
        
        return RAGStatsResponse(
            total_chunks=stats.get("total_chunks", 0),
            total_documents=stats.get("total_documents", 0),
            jurisdictions=stats.get("jurisdictions", {}),
            frameworks=stats.get("frameworks", {}),
            collection_name=stats.get("collection_name", "")
        )
        
    except Exception as e:
        logger.error(f"RAG stats error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stats: {str(e)}"
        )


@router.get("/rag/documents")
async def list_rag_documents():
    """
    List all documents in the RAG database.
    
    Returns:
        List of document metadata
        
    Raises:
        HTTPException: If listing fails
    """
    try:
        rag_db = get_rag_database()
        documents = await rag_db.list_documents()
        
        return {
            "documents": documents,
            "total": len(documents)
        }
        
    except Exception as e:
        logger.error(f"RAG document listing error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list documents: {str(e)}"
        )


@router.post("/rag/add-regulation")
async def add_regulation_to_rag(
    regulation_name: str = Form(...),
    regulation_text: str = Form(...),
    jurisdiction: str = Form(...),
    framework_id: Optional[str] = Form(None),
    framework_name: Optional[str] = Form(None),
    framework_full_name: Optional[str] = Form(None),
    category: Optional[str] = Form(None)
):
    """
    Add a regulation directly to the RAG database.
    
    Args:
        regulation_name: Name of the regulation
        regulation_text: Full text of the regulation
        jurisdiction: Jurisdiction the regulation applies to
        framework_id: Optional framework ID
        framework_name: Optional framework name
        framework_full_name: Optional full framework name
        category: Optional category
        
    Returns:
        Success message with document ID
        
    Raises:
        HTTPException: If addition fails
    """
    try:
        rag_db = get_rag_database()
        
        # Create framework object if provided
        framework = None
        if framework_id and framework_name:
            from src.schemas.compliance import RegulatoryFramework
            framework = RegulatoryFramework(
                id=framework_id,
                name=framework_name,
                full_name=framework_full_name or framework_name,
                jurisdiction=jurisdiction,
                category=category,
                active=True
            )
        
        # Add regulation to RAG database
        document_id = await rag_db.add_regulation_text(
            regulation_text=regulation_text,
            regulation_name=regulation_name,
            jurisdiction=jurisdiction,
            framework=framework,
            metadata={
                "source": "manual_upload",
                "uploaded_at": datetime.utcnow().isoformat()
            }
        )
        
        return {
            "message": "Regulation added successfully",
            "document_id": document_id,
            "regulation_name": regulation_name,
            "jurisdiction": jurisdiction
        }
        
    except Exception as e:
        logger.error(f"RAG regulation addition error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add regulation: {str(e)}"
        )


@router.post("/rag/add-document")
async def add_document_to_rag(
    document: UploadFile = File(...),
    jurisdiction: str = Form(...),
    regulation_name: Optional[str] = Form(None),
    framework_id: Optional[str] = Form(None),
    framework_name: Optional[str] = Form(None)
):
    """
    Add a document file to the RAG database.
    
    Args:
        document: Uploaded document file
        jurisdiction: Jurisdiction the document applies to
        regulation_name: Optional name of the regulation
        framework_id: Optional framework ID
        framework_name: Optional framework name
        
    Returns:
        Success message with document ID
        
    Raises:
        HTTPException: If addition fails
    """
    try:
        # Validate file
        max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
        allowed_mime_types = get_allowed_mime_types()
        
        if not document.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        file_content = await document.read()
        
        if not validate_file_size(len(file_content), max_file_size_mb):
            raise HTTPException(
                status_code=400,
                detail=f"File exceeds maximum size of {max_file_size_mb}MB"
            )
        
        if document.content_type not in allowed_mime_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed types: {', '.join(allowed_mime_types)}"
            )
        
        # Prepare metadata
        metadata = {
            "jurisdiction": jurisdiction,
            "source": "document_upload",
            "uploaded_at": datetime.utcnow().isoformat(),
            "document_type": "regulation"
        }
        
        if regulation_name:
            metadata["regulation_name"] = regulation_name
        if framework_id:
            metadata["framework_id"] = framework_id
        if framework_name:
            metadata["framework_name"] = framework_name
        
        # Add to RAG database
        rag_db = get_rag_database()
        document_id = await rag_db.add_document(
            file_content=file_content,
            filename=document.filename,
            content_type=document.content_type or "application/octet-stream",
            metadata=metadata
        )
        
        return {
            "message": "Document added successfully",
            "document_id": document_id,
            "filename": document.filename,
            "jurisdiction": jurisdiction
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"RAG document addition error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add document: {str(e)}"
        )


@router.delete("/rag/documents/{document_id}")
async def delete_rag_document(document_id: str):
    """
    Delete a document from the RAG database.
    
    Args:
        document_id: ID of the document to delete
        
    Returns:
        Success or failure message
        
    Raises:
        HTTPException: If deletion fails
    """
    try:
        rag_db = get_rag_database()
        success = await rag_db.delete_document(document_id)
        
        if success:
            return {
                "message": "Document deleted successfully",
                "document_id": document_id
            }
        else:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"RAG document deletion error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete document: {str(e)}"
        )
