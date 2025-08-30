import os
import json
import logging
import hmac
import hashlib
import time
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Request, Header, Depends, Query, BackgroundTasks
from pydantic import BaseModel, Field
import httpx

from src.agents.code_parser_agent import ComplianceCodeAnalyzer, CodeLanguage, ComplianceAnalysisType
from src.agents.compliance_agent import ComplianceAgent
from src.schemas.compliance import FeatureCategory, ComplianceFlag
from src.utils.supabase import create_supabase_client
from src.utils.validation import validate_uuid

logger = logging.getLogger(__name__)

router = APIRouter()

# Global agent instances (lazy initialization)
_code_parser_agent: Optional[ComplianceCodeAnalyzer] = None
_compliance_agent: Optional[ComplianceAgent] = None


def get_code_parser_agent() -> ComplianceCodeAnalyzer:
    """Get or create the global code parser agent instance."""
    global _code_parser_agent
    if _code_parser_agent is None:
        _code_parser_agent = ComplianceCodeAnalyzer()
    return _code_parser_agent


def get_compliance_agent() -> ComplianceAgent:
    """Get or create the global compliance agent instance."""
    global _compliance_agent
    if _compliance_agent is None:
        _compliance_agent = ComplianceAgent()
    return _compliance_agent


class GitHubWebhookPayload(BaseModel):
    """GitHub webhook payload for pull request events."""
    action: str
    number: int
    pull_request: Dict[str, Any]
    repository: Dict[str, Any]
    sender: Dict[str, Any]


class CodeAnalysisRequest(BaseModel):
    """Request model for code analysis."""
    user_id: str = Field(..., description="UUID of the user requesting analysis")
    github_username: str = Field(..., description="GitHub username")
    github_repository: str = Field(..., description="GitHub repository name")
    pr_name: str = Field(..., description="Pull request name/title")
    code: str = Field(..., description="Code to analyse")
    feature_name: str = Field(..., description="Name of the feature")
    feature_description: str = Field(..., description="Description of the feature")
    category: FeatureCategory = Field(..., description="Category of the feature")
    language: Optional[CodeLanguage] = Field(CodeLanguage.OTHER, description="Programming language")
    analysis_type: Optional[ComplianceAnalysisType] = Field(ComplianceAnalysisType.COMPREHENSIVE, description="Type of compliance analysis")


class CodeAnalysisResponse(BaseModel):
    """Response model for code analysis."""
    feature_id: str
    feature_name: str
    compliance_flag: str
    reasoning: str
    confidence_score: float
    related_regulations: List[str]
    evidence: Optional[str] = None
    excerpt: Optional[str] = None
    github_username: str
    github_repository: str
    pr_name: str
    processing_time_ms: int
    analysis_version: str
    llm_model_used: str
    analysed_at: str


class GitHubRepoRequest(BaseModel):
    """Request model for analyzing GitHub repository."""
    user_id: str = Field(..., description="UUID of the user requesting analysis")
    github_username: str = Field(..., description="GitHub username")
    github_repository: str = Field(..., description="GitHub repository name")
    branch: Optional[str] = Field("main", description="Branch to analyse")
    file_patterns: Optional[List[str]] = Field(["*.py", "*.js", "*.ts", "*.java"], description="File patterns to analyse")
    analysis_type: Optional[ComplianceAnalysisType] = Field(ComplianceAnalysisType.COMPREHENSIVE, description="Type of compliance analysis")


class GitHubPRAnalysisRequest(BaseModel):
    """Request model for analyzing GitHub pull request."""
    user_id: str = Field(..., description="UUID of the user requesting analysis")
    github_username: str = Field(..., description="GitHub username")
    github_repository: str = Field(..., description="GitHub repository name")
    pr_number: int = Field(..., description="Pull request number")
    analysis_type: Optional[ComplianceAnalysisType] = Field(ComplianceAnalysisType.COMPREHENSIVE, description="Type of compliance analysis")


def verify_github_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Verify GitHub webhook signature."""
    if not signature:
        return False
    
    try:
        hash_object = hmac.new(secret.encode('utf-8'), payload, hashlib.sha256)
        expected_signature = "sha256=" + hash_object.hexdigest()
        return hmac.compare_digest(expected_signature, signature)
    except Exception as e:
        logger.error(f"Error verifying GitHub signature: {e}")
        return False


async def get_github_file_content(username: str, repo: str, file_path: str, branch: str = "main") -> Optional[str]:
    """Fetch file content from GitHub repository."""
    github_token = os.getenv("GITHUB_TOKEN")
    url = f"https://api.github.com/repos/{username}/{repo}/contents/{file_path}"
    
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "JusticeGang-ComplianceBot/1.0"
    }
    
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    params = {"ref": branch}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("encoding") == "base64":
                    import base64
                    content = base64.b64decode(data["content"]).decode("utf-8")
                    return content
            else:
                logger.warning(f"Failed to fetch file {file_path}: {response.status_code}")
                return None
                
    except Exception as e:
        logger.error(f"Error fetching GitHub file content: {e}")
        return None


async def get_pr_changed_files(username: str, repo: str, pr_number: int) -> List[Dict[str, Any]]:
    """Get list of changed files in a pull request."""
    github_token = os.getenv("GITHUB_TOKEN")
    url = f"https://api.github.com/repos/{username}/{repo}/pulls/{pr_number}/files"
    
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "JusticeGang-ComplianceBot/1.0"
    }
    
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Failed to fetch PR files: {response.status_code}")
                return []
                
    except Exception as e:
        logger.error(f"Error fetching PR files: {e}")
        return []


async def save_code_feature_to_supabase(analysis_result: Dict[str, Any]) -> Optional[str]:
    """Save code feature analysis result to Supabase."""
    supabase = create_supabase_client()
    if not supabase:
        logger.warning("Supabase client not available")
        return None
    
    try:
        result = supabase.table("code_features").insert(analysis_result).execute()
        if result.data:
            return result.data[0]["id"]
        return None
    except Exception as e:
        logger.error(f"Error saving to Supabase: {e}")
        return None


def detect_code_language(file_path: str, content: str) -> CodeLanguage:
    """Detect programming language from file extension and content."""
    ext_map = {
        ".py": CodeLanguage.PYTHON,
        ".js": CodeLanguage.JAVASCRIPT,
        ".ts": CodeLanguage.TYPESCRIPT,
        ".tsx": CodeLanguage.TYPESCRIPT,
        ".jsx": CodeLanguage.JAVASCRIPT,
        ".java": CodeLanguage.JAVA,
        ".cpp": CodeLanguage.CPP,
        ".cc": CodeLanguage.CPP,
        ".cxx": CodeLanguage.CPP,
        ".c": CodeLanguage.CPP,
        ".cs": CodeLanguage.CSHARP,
        ".go": CodeLanguage.GO,
        ".rs": CodeLanguage.RUST,
        ".kt": CodeLanguage.KOTLIN,
        ".swift": CodeLanguage.SWIFT,
        ".php": CodeLanguage.PHP,
        ".rb": CodeLanguage.RUBY,
    }
    
    # Get file extension
    ext = os.path.splitext(file_path)[1].lower()
    return ext_map.get(ext, CodeLanguage.OTHER)


async def analyse_code_feature(
    user_id: str,
    github_username: str,
    github_repository: str,
    pr_name: str,
    code: str,
    feature_name: str,
    feature_description: str,
    category: FeatureCategory,
    language: CodeLanguage = CodeLanguage.OTHER,
    analysis_type: ComplianceAnalysisType = ComplianceAnalysisType.COMPREHENSIVE
) -> Optional[Dict[str, Any]]:
    """Analyse code feature for compliance."""
    start_time = time.time()
    
    try:
        # Parse code to extract features
        code_parser = get_code_parser_agent()
        compliance_agent = get_compliance_agent()
        
        # Analyse code structure and extract compliance-relevant features
        code_analysis = await code_parser.analyze_code_compliance(
            code=code,
            language=language,
            jurisdiction="US",
            analysis_types=[analysis_type]
        )
        
        # Prepare feature submission for compliance analysis
        from src.schemas.compliance import FeatureSubmission, ComplianceAnalysisRequest
        
        feature_submission = FeatureSubmission(
            feature_name=feature_name,
            feature_description=feature_description,
            category=category
        )
        
        analysis_request = ComplianceAnalysisRequest(
            user_id=user_id,
            jurisdiction="US",  # Default, should be configurable
            feature=feature_submission
        )
        
        # Run compliance analysis
        compliance_result = await compliance_agent.analyze_feature(analysis_request)
        
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Prepare data for Supabase
        feature_data = {
            "user_id": user_id,
            "feature_name": feature_name,
            "feature_description": feature_description,
            "category": category,
            "code": code,
            "compliance_flag": compliance_result.compliance_flag,
            "reasoning": compliance_result.reasoning,
            "confidence_score": compliance_result.confidence_score,
            "related_regulations": compliance_result.related_regulations,
            "evidence": str(code_analysis) if code_analysis else None,
            "excerpt": code[:500] + "..." if len(code) > 500 else code,
            "github_username": github_username,
            "github_repository": github_repository,
            "pr_name": pr_name,
            "analysed_at": datetime.now(timezone.utc).isoformat(),
            "analysis_version": compliance_result.analysis_version,
            "llm_model_used": compliance_result.llm_model_used,
            "processing_time_ms": processing_time_ms,
        }
        
        # Save to Supabase
        feature_id = await save_code_feature_to_supabase(feature_data)
        if feature_id:
            feature_data["id"] = feature_id
        
        return feature_data
        
    except Exception as e:
        logger.error(f"Error analyzing code feature: {e}")
        return None


@router.post("/analyse", response_model=CodeAnalysisResponse)
async def analyse_code(request: CodeAnalysisRequest):
    """
    Analyse code for compliance requirements.
    
    Args:
        request: Code analysis request containing code and metadata
        
    Returns:
        CodeAnalysisResponse: Analysis results
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        # Validate user ID
        if not validate_uuid(request.user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")
        
        # Analyse the code
        result = await analyse_code_feature(
            user_id=request.user_id,
            github_username=request.github_username,
            github_repository=request.github_repository,
            pr_name=request.pr_name,
            code=request.code,
            feature_name=request.feature_name,
            feature_description=request.feature_description,
            category=request.category,
            language=request.language,
            analysis_type=request.analysis_type
        )
        
        if not result:
            raise HTTPException(status_code=500, detail="Analysis failed")
        
        return CodeAnalysisResponse(
            feature_id=result["id"],
            feature_name=result["feature_name"],
            compliance_flag=result["compliance_flag"],
            reasoning=result["reasoning"],
            confidence_score=result["confidence_score"],
            related_regulations=result["related_regulations"],
            evidence=result.get("evidence"),
            excerpt=result.get("excerpt"),
            github_username=result["github_username"],
            github_repository=result["github_repository"],
            pr_name=result["pr_name"],
            processing_time_ms=result["processing_time_ms"],
            analysis_version=result["analysis_version"],
            llm_model_used=result["llm_model_used"],
            analysed_at=result["analysed_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Code analysis error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/analyse-pr")
async def analyse_pull_request(
    request: GitHubPRAnalysisRequest,
    background_tasks: BackgroundTasks
):
    """
    Analyse a GitHub pull request for compliance.
    
    Args:
        request: Pull request analysis request
        background_tasks: Background task manager
        
    Returns:
        dict: Analysis status and summary
        
    Raises:
        HTTPException: If analysis setup fails
    """
    try:
        # Validate user ID
        if not validate_uuid(request.user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")
        
        # Get PR information
        pr_files = await get_pr_changed_files(
            request.github_username,
            request.github_repository,
            request.pr_number
        )
        
        if not pr_files:
            raise HTTPException(status_code=404, detail="Pull request not found or no files changed")
        
        # Filter for code files only
        code_files = [
            f for f in pr_files 
            if any(f["filename"].endswith(ext) for ext in [".py", ".js", ".ts", ".java", ".cpp", ".cs", ".go", ".rs"])
        ]
        
        if not code_files:
            return {
                "status": "completed",
                "message": "No code files found in pull request",
                "files_analysed": 0,
                "total_files": len(pr_files)
            }
        
        # Start background analysis
        background_tasks.add_task(
            analyse_pr_files_background,
            request.user_id,
            request.github_username,
            request.github_repository,
            request.pr_number,
            code_files,
            request.analysis_type
        )
        
        return {
            "status": "started",
            "message": f"Analysis started for {len(code_files)} code files",
            "files_to_analyse": len(code_files),
            "total_files": len(pr_files),
            "pr_number": request.pr_number
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PR analysis error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start PR analysis: {str(e)}"
        )


async def analyse_pr_files_background(
    user_id: str,
    github_username: str,
    github_repository: str,
    pr_number: int,
    files: List[Dict[str, Any]],
    analysis_type: ComplianceAnalysisType
):
    """Background task to analyse PR files."""
    logger.info(f"Starting background analysis for PR #{pr_number} in {github_username}/{github_repository}")
    
    for file_info in files:
        try:
            # Skip deleted files
            if file_info.get("status") == "removed":
                continue
            
            filename = file_info["filename"]
            
            # Fetch file content
            content = await get_github_file_content(
                github_username,
                github_repository,
                filename
            )
            
            if not content:
                logger.warning(f"Could not fetch content for {filename}")
                continue
            
            # Detect language
            language = detect_code_language(filename, content)
            
            # Determine feature category based on file path/content
            category = determine_feature_category(filename, content)
            
            # Analyse the file
            await analyse_code_feature(
                user_id=user_id,
                github_username=github_username,
                github_repository=github_repository,
                pr_name=f"PR #{pr_number}",
                code=content,
                feature_name=f"Code in {filename}",
                feature_description=f"Code changes in file {filename}",
                category=category,
                language=language,
                analysis_type=analysis_type
            )
            
        except Exception as e:
            logger.error(f"Error analyzing file {file_info.get('filename', 'unknown')}: {e}")
            continue
    
    logger.info(f"Completed background analysis for PR #{pr_number}")


def determine_feature_category(filename: str, content: str) -> FeatureCategory:
    """Determine feature category based on filename and content."""
    filename_lower = filename.lower()
    content_lower = content.lower()
    
    # Check for authentication-related keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "auth", "login", "signup", "session", "token", "jwt", "oauth", "password"
    ]):
        return FeatureCategory.USER_AUTHENTICATION
    
    # Check for payment-related keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "payment", "billing", "checkout", "stripe", "paypal", "transaction", "invoice"
    ]):
        return FeatureCategory.PAYMENT_PROCESSING
    
    # Check for data processing keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "database", "query", "model", "schema", "migration", "data", "analytics"
    ]):
        return FeatureCategory.DATA_PROCESSING
    
    # Check for communication keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "message", "chat", "email", "notification", "websocket", "socket"
    ]):
        return FeatureCategory.COMMUNICATION
    
    # Check for content moderation keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "moderate", "filter", "content", "report", "flag", "review"
    ]):
        return FeatureCategory.CONTENT_MODERATION
    
    # Check for media sharing keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "upload", "media", "image", "video", "file", "asset", "storage"
    ]):
        return FeatureCategory.MEDIA_SHARING
    
    # Check for location keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "location", "geo", "map", "gps", "coordinates", "address"
    ]):
        return FeatureCategory.LOCATION_SERVICES
    
    # Check for advertising keywords
    if any(keyword in filename_lower or keyword in content_lower for keyword in [
        "ad", "advertisement", "tracking", "pixel", "campaign"
    ]):
        return FeatureCategory.ADVERTISING
    
    return FeatureCategory.OTHER


@router.post("/webhook")
async def github_webhook(
    request: Request,
    x_github_event: Optional[str] = Header(None),
    x_hub_signature_256: Optional[str] = Header(None)
):
    """
    Handle GitHub webhook events.
    
    Args:
        request: FastAPI request object
        x_github_event: GitHub event type header
        x_hub_signature_256: GitHub signature header
        
    Returns:
        dict: Webhook processing status
        
    Raises:
        HTTPException: If webhook verification fails
    """
    try:
        # Get webhook secret
        webhook_secret = os.getenv("GITHUB_WEBHOOK_SECRET")
        if not webhook_secret:
            logger.warning("GitHub webhook secret not configured")
            raise HTTPException(status_code=500, detail="Webhook not configured")
        
        # Get request body
        body = await request.body()
        
        # Verify signature
        if not verify_github_signature(body, x_hub_signature_256 or "", webhook_secret):
            raise HTTPException(status_code=403, detail="Invalid signature")
        
        # Parse payload
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON payload")
        
        # Handle pull request events
        if x_github_event == "pull_request":
            action = payload.get("action")
            
            if action in ["opened", "synchronize", "reopened"]:
                # Auto-analyse pull request
                pr_number = payload["number"]
                repo_name = payload["repository"]["name"]
                repo_owner = payload["repository"]["owner"]["login"]
                
                logger.info(f"Auto-analyzing PR #{pr_number} in {repo_owner}/{repo_name}")
                
                # TODO: Implement automatic PR analysis
                # This would require user configuration to enable auto-analysis
                
                return {
                    "status": "received",
                    "event": x_github_event,
                    "action": action,
                    "pr_number": pr_number,
                    "repository": f"{repo_owner}/{repo_name}"
                }
        
        return {
            "status": "received",
            "event": x_github_event,
            "action": payload.get("action", "unknown")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Webhook processing failed: {str(e)}"
        )


@router.get("/features/{user_id}")
async def get_user_code_features(
    user_id: str,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    github_repository: Optional[str] = Query(None)
):
    """
    Get code features analysed for a user.
    
    Args:
        user_id: UUID of the user
        limit: Maximum number of results
        offset: Number of results to skip
        github_repository: Filter by GitHub repository
        
    Returns:
        dict: User's code features
        
    Raises:
        HTTPException: If user_id is invalid
    """
    try:
        # Validate user ID
        if not validate_uuid(user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID format")
        
        supabase = create_supabase_client()
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection unavailable")
        
        # Build query
        query = supabase.table("code_features").select("*").eq("user_id", user_id)
        
        if github_repository:
            query = query.eq("github_repository", github_repository)
        
        # Add pagination
        query = query.range(offset, offset + limit - 1).order("created_at", desc=True)
        
        result = query.execute()
        
        return {
            "user_id": user_id,
            "features": result.data or [],
            "total": len(result.data) if result.data else 0,
            "limit": limit,
            "offset": offset
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching code features: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch code features: {str(e)}"
        )


@router.delete("/features/{feature_id}")
async def delete_code_feature(feature_id: str):
    """
    Delete a code feature.
    
    Args:
        feature_id: UUID of the feature to delete
        
    Returns:
        dict: Deletion status
        
    Raises:
        HTTPException: If feature_id is invalid or deletion fails
    """
    try:
        # Validate feature ID
        if not validate_uuid(feature_id):
            raise HTTPException(status_code=400, detail="Invalid feature ID format")
        
        supabase = create_supabase_client()
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection unavailable")
        
        # Delete the feature
        result = supabase.table("code_features").delete().eq("id", feature_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Feature not found")
        
        return {
            "status": "deleted",
            "feature_id": feature_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting code feature: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete code feature: {str(e)}"
        )
