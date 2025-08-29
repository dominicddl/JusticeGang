export interface FeatureSubmission {
  feature_name: string;
  feature_description: string;
  category: FeatureCategory;
  documents?: Express.Multer.File[];
  internal_terms?: Record<string, string>;
}

export interface ComplianceAnalysisResult {
  feature_id: string;
  compliance_flag: ComplianceFlag;
  reasoning: string;
  confidence_score: number;
  related_regulations: string[];
  processing_time_ms: number;
  analysis_version: string;
  llm_model_used: string;
}

export interface ComplianceAnalysisRequest {
  user_id: string;
  jurisdiction: string;
  feature: FeatureSubmission;
}

export type ComplianceFlag = 'required' | 'not_required' | 'needs_review';

export type FeatureCategory = 
  | 'content_moderation'
  | 'data_processing'
  | 'user_authentication'
  | 'payment_processing'
  | 'communication'
  | 'media_sharing'
  | 'location_services'
  | 'advertising'
  | 'analytics'
  | 'other';

export interface RegulatoryFramework {
  id: string;
  name: string;
  full_name: string;
  jurisdiction: string;
  description?: string;
  category?: string;
  active: boolean;
}

export interface JargonTerm {
  term: string;
  definition: string;
  category?: string;
  examples?: string[];
}

export interface AnalysisContext {
  jurisdiction: string;
  applicable_frameworks: RegulatoryFramework[];
  jargon_dictionary: JargonTerm[];
  feature_details: FeatureSubmission;
  document_contents?: string[];
}

export interface AgentState {
  feature: FeatureSubmission;
  context: AnalysisContext;
  analysis_result?: ComplianceAnalysisResult;
  error?: string;
  step: 'preprocessing' | 'analysis' | 'validation' | 'complete' | 'error';
}
