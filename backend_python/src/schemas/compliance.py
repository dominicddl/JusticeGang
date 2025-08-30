from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field
from enum import Enum


class FeatureCategory(str, Enum):
    CONTENT_MODERATION = "content_moderation"
    DATA_PROCESSING = "data_processing"
    USER_AUTHENTICATION = "user_authentication"
    PAYMENT_PROCESSING = "payment_processing"
    COMMUNICATION = "communication"
    MEDIA_SHARING = "media_sharing"
    LOCATION_SERVICES = "location_services"
    ADVERTISING = "advertising"
    ANALYTICS = "analytics"
    OTHER = "other"


class ComplianceFlag(str, Enum):
    REQUIRED = "required"
    NOT_REQUIRED = "not_required"
    NEEDS_REVIEW = "needs_review"


class FeatureSubmission(BaseModel):
    feature_name: str = Field(..., min_length=3, description="Name of the feature")
    feature_description: str = Field(..., min_length=10, description="Description of the feature")
    category: FeatureCategory = Field(..., description="Category of the feature")
    internal_terms: Optional[Dict[str, str]] = Field(None, description="Internal terminology dictionary")

    class Config:
        use_enum_values = True


class ComplianceAnalysisResult(BaseModel):
    feature_id: str = Field(..., description="Unique identifier for the feature")
    compliance_flag: ComplianceFlag = Field(..., description="Compliance requirement flag")
    reasoning: str = Field(..., description="Detailed reasoning for the compliance decision")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score of the analysis")
    related_regulations: List[str] = Field(default_factory=list, description="List of related regulations")
    processing_time_ms: int = Field(..., description="Processing time in milliseconds")
    analysis_version: str = Field(..., description="Version of the analysis system")
    llm_model_used: str = Field(..., description="LLM model used for analysis")

    class Config:
        use_enum_values = True


class ComplianceAnalysisRequest(BaseModel):
    user_id: str = Field(..., description="UUID of the user requesting analysis")
    jurisdiction: str = Field(..., min_length=2, description="Jurisdiction for compliance analysis")
    feature: FeatureSubmission = Field(..., description="Feature details for analysis")


class RegulatoryFramework(BaseModel):
    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Short name of the framework")
    full_name: str = Field(..., description="Full name of the framework")
    jurisdiction: str = Field(..., description="Applicable jurisdiction")
    description: Optional[str] = Field(None, description="Description of the framework")
    category: Optional[str] = Field(None, description="Category of the framework")
    active: bool = Field(True, description="Whether the framework is active")


class JargonTerm(BaseModel):
    term: str = Field(..., description="The jargon term")
    definition: str = Field(..., description="Definition of the term")
    category: Optional[str] = Field(None, description="Category of the term")
    examples: Optional[List[str]] = Field(None, description="Examples of usage")


class AnalysisContext(BaseModel):
    jurisdiction: str = Field(..., description="Jurisdiction for analysis")
    applicable_frameworks: List[RegulatoryFramework] = Field(default_factory=list)
    jargon_dictionary: List[JargonTerm] = Field(default_factory=list)
    feature_details: FeatureSubmission = Field(..., description="Feature submission details")
    document_contents: Optional[List[str]] = Field(None, description="Contents of uploaded documents")


class AgentStep(str, Enum):
    PREPROCESSING = "preprocessing"
    ANALYSIS = "analysis"
    VALIDATION = "validation"
    COMPLETE = "complete"
    ERROR = "error"


class AgentState(BaseModel):
    feature: FeatureSubmission = Field(..., description="Feature being analyzed")
    context: AnalysisContext = Field(..., description="Analysis context")
    analysis_result: Optional[ComplianceAnalysisResult] = Field(None, description="Analysis result")
    error: Optional[str] = Field(None, description="Error message if any")
    step: AgentStep = Field(AgentStep.PREPROCESSING, description="Current processing step")

    class Config:
        use_enum_values = True


class FeatureSubmissionValidation(BaseModel):
    user_id: str = Field(..., pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", 
                         description="UUID of the user")
    jurisdiction: str = Field(..., min_length=2, description="Jurisdiction code")
    feature_name: str = Field(..., min_length=3, description="Feature name")
    feature_description: str = Field(..., min_length=10, description="Feature description")
    category: FeatureCategory = Field(..., description="Feature category")

    class Config:
        use_enum_values = True


class AnalysisHistoryResponse(BaseModel):
    user_id: str = Field(..., description="User ID")
    analyses: List[ComplianceAnalysisResult] = Field(default_factory=list)
    total: int = Field(0, description="Total number of analyses")
    limit: int = Field(10, description="Limit of results returned")
    offset: int = Field(0, description="Offset of results")


class KeyInformation(BaseModel):
    data_processing: List[str] = Field(default_factory=list)
    user_interactions: List[str] = Field(default_factory=list)
    geographic_references: List[str] = Field(default_factory=list)
    age_references: List[str] = Field(default_factory=list)
