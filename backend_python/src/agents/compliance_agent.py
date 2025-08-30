import os
import json
import time
import uuid
import logging
from typing import Optional, List, Dict, Any
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema.output_parser import StrOutputParser
from supabase import Client

from src.schemas.compliance import (
    ComplianceAnalysisRequest,
    ComplianceAnalysisResult,
    AnalysisContext,
    RegulatoryFramework,
    JargonTerm,
    ComplianceFlag,
    FeatureSubmission
)
from src.utils.supabase import create_supabase_client
from src.utils.document_processor import process_document
from src.rag.rag_manager import get_rag_database

logger = logging.getLogger(__name__)


class ComplianceAgent:
    """
    AI-powered compliance analysis agent using LangChain and OpenAI.
    
    This agent analyzes features for geo-specific compliance requirements
    using regulatory frameworks and internal jargon dictionaries.
    """
    
    def __init__(self):
        self.llm: Optional[ChatOpenAI] = None
        self.supabase: Optional[Client] = None
        self.output_parser = StrOutputParser()
        self.rag_database = get_rag_database()


        # Initialize OpenAI LLM
        if not os.getenv("OPENAI_API_KEY"):
            logger.warning("OPENAI_API_KEY not found. ComplianceAgent will run in demo mode.")
        else:
            try:
                self.llm = ChatOpenAI(
                    model_name="gpt-4-turbo-preview",
                    temperature=0.1,  # Low temperature for consistent compliance analysis
                    openai_api_key=os.getenv("OPENAI_API_KEY"),
                )
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI LLM: {e}")
        
        # Initialize Supabase client
        try:
            self.supabase = create_supabase_client()
        except Exception as e:
            logger.warning(f"Supabase connection failed. Running in demo mode: {e}")

    async def analyze_feature(self, request: ComplianceAnalysisRequest) -> ComplianceAnalysisResult:
        """
        Analyze a feature for compliance requirements.
        
        Args:
            request: Compliance analysis request containing feature details
            
        Returns:
            ComplianceAnalysisResult: Analysis results with compliance flag and reasoning
        """
        start_time = time.time()

        # If no API keys, return demo response
        if not os.getenv("OPENAI_API_KEY") or not self.supabase:
            return ComplianceAnalysisResult(
                feature_id=self._generate_feature_id(),
                compliance_flag=ComplianceFlag.NEEDS_REVIEW,
                reasoning="Demo mode: This is a placeholder analysis result. Configure OPENAI_API_KEY and Supabase credentials for real analysis.",
                confidence_score=0.0,
                related_regulations=["GDPR", "CCPA"],
                processing_time_ms=int((time.time() - start_time) * 1000),
                analysis_version="1.0-demo",
                llm_model_used="demo-mode"
            )

        try:
            # 1. Build analysis context
            context = await self._build_analysis_context(request)
            
            # 2. Process documents if provided (would be handled in FastAPI route)
            # This is kept for compatibility but documents would be processed before calling this method
            
            # 3. Run the compliance analysis
            analysis_result = await self._run_compliance_analysis(context)

            # 4. Save results to database
            await self._save_analysis_result(request.user_id, analysis_result, context.feature_details)

            return ComplianceAnalysisResult(
                **analysis_result,
                processing_time_ms=int((time.time() - start_time) * 1000),
                analysis_version="1.0",
                llm_model_used="gpt-4-turbo-preview"
            )

        except Exception as e:
            logger.error(f"Compliance analysis failed: {e}")
            raise Exception(f"Analysis failed: {str(e)}")

    async def _build_analysis_context(self, request: ComplianceAnalysisRequest) -> AnalysisContext:
        """
        Build context for compliance analysis by fetching regulatory frameworks and jargon.
        
        Args:
            request: Compliance analysis request
            
        Returns:
            AnalysisContext: Context with applicable frameworks and jargon
        """
        frameworks = []
        jargon_terms = []
        
        if self.supabase:
            try:
                # Fetch applicable regulatory frameworks for the jurisdiction
                frameworks_response = (
                    self.supabase.table("regulatory_frameworks")
                    .select("*")
                    .eq("jurisdiction", request.jurisdiction)
                    .eq("active", True)
                    .execute()
                )
                
                if frameworks_response.data:
                    frameworks = [RegulatoryFramework(**fw) for fw in frameworks_response.data]

                # Fetch jargon dictionary for context
                jargon_response = (
                    self.supabase.table("jargon_dictionary")
                    .select("*")
                    .execute()
                )
                
                if jargon_response.data:
                    jargon_terms = [JargonTerm(**term) for term in jargon_response.data]
                    
            except Exception as e:
                logger.warning(f"Failed to fetch context data: {e}")

        return AnalysisContext(
            jurisdiction=request.jurisdiction,
            applicable_frameworks=frameworks,
            jargon_dictionary=jargon_terms,
            feature_details=request.feature
        )

    async def _run_compliance_analysis(self, context: AnalysisContext) -> Dict[str, Any]:
        """
        Run the core compliance analysis using LangChain and OpenAI.
        
        Args:
            context: Analysis context with all necessary information
            
        Returns:
            Dict[str, Any]: Analysis results
        """
        prompt = PromptTemplate.from_template("""
You are a specialized AI compliance analyst for geo-specific regulatory requirements. Your task is to analyze a feature and determine if it requires geo-specific compliance logic.

## Context Information

**Jurisdiction:** {jurisdiction}

**Applicable Regulatory Frameworks:**
{frameworks}

**Internal Jargon Dictionary:**
{jargon}

**Feature Details:**
- Name: {feature_name}
- Description: {feature_description}
- Category: {category}

**Supporting Documents:**
{documents}

## Analysis Instructions

1. **Identify Regulatory Triggers**: Look for elements that might trigger compliance requirements:
   - Data collection/processing
   - User location/geolocation
   - Age-sensitive content
   - Cross-border data transfer
   - Content moderation
   - Payment processing
   - Communication features

2. **Apply Jargon Context**: Use the internal jargon dictionary to properly interpret technical terms and feature codenames.

3. **Assess Compliance Requirements**: Determine if the feature needs geo-specific compliance logic based on:
   - Applicable laws in the jurisdiction
   - Feature functionality
   - Data handling practices
   - User interactions

4. **Provide Clear Reasoning**: Explain your decision with specific references to:
   - Relevant regulations
   - Specific feature aspects that trigger compliance
   - Risk level assessment

## Output Format

Respond with a JSON object containing:
{{
  "compliance_flag": "required|not_required|needs_review",
  "reasoning": "Detailed explanation of your analysis and decision",
  "confidence_score": 0.0-1.0,
  "related_regulations": ["regulation1", "regulation2"],
  "feature_id": "generated-uuid"
  "evidence": "Evidence from the feature that supports the analysis"
  "excerpt": "Excerpts from the given regulations that support the analysis"
}}

## Examples

- ✅ "Feature reads user location to enforce France's copyright rules (download blocking)" → compliance_flag: "required"
- ✅ "Requires age gates specific to Indonesia's Child Protection Law" → compliance_flag: "required"
- ❌ "Internal analytics dashboard for admin users only" → compliance_flag: "not_required"

Begin your analysis:
""")

        formatted_prompt = prompt.format(
            jurisdiction=context.jurisdiction,
            frameworks=self._format_frameworks(context.applicable_frameworks),
            jargon=self._format_jargon(context.jargon_dictionary),
            feature_name=context.feature_details.feature_name,
            feature_description=context.feature_details.feature_description,
            category=context.feature_details.category,
            documents="\n\n---\n\n".join(context.document_contents or []) or "No documents provided"
        )

        if not self.llm:
            raise Exception("LLM not initialized")

        # Create the chain and invoke
        chain = prompt | self.llm | self.output_parser
        response = await chain.ainvoke({
            "jurisdiction": context.jurisdiction,
            "frameworks": self._format_frameworks(context.applicable_frameworks),
            "jargon": self._format_jargon(context.jargon_dictionary),
            "feature_name": context.feature_details.feature_name,
            "feature_description": context.feature_details.feature_description,
            "category": context.feature_details.category,
            "documents": "\n\n---\n\n".join(context.document_contents or []) or "No documents provided"
        })
        
        try:
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if not json_match:
                raise ValueError("No valid JSON found in response")

            result = json.loads(json_match.group())
            
            # Validate required fields
            if not result.get("compliance_flag") or not result.get("reasoning"):
                raise ValueError("Missing required fields in analysis result")

            return {
                "feature_id": self._generate_feature_id(),
                "compliance_flag": ComplianceFlag(result["compliance_flag"]),
                "reasoning": result["reasoning"],
                "confidence_score": result.get("confidence_score", 0.5),
                "related_regulations": result.get("related_regulations", []),
                "evidence": result.get("evidence", ""),
                "excerpt": result.get("excerpt", "")
            }

        except Exception as e:
            logger.error(f"Failed to parse analysis result: {e}")
            logger.error(f"Raw response: {response}")
            
            # Fallback analysis
            return {
                "feature_id": self._generate_feature_id(),
                "compliance_flag": ComplianceFlag.NEEDS_REVIEW,
                "reasoning": "Analysis could not be completed automatically. Manual review required.",
                "confidence_score": 0.0,
                "related_regulations": [],
                "evidence": "",
                "excerpt": ""
            }

    def _format_frameworks(self, frameworks: List[RegulatoryFramework]) -> str:
        """Format regulatory frameworks for prompt inclusion."""
        if not frameworks:
            return "No specific frameworks found for this jurisdiction."
        
        return "\n".join([
            f"- {fw.name} ({fw.full_name}): {fw.description or 'No description available'}"
            for fw in frameworks
        ])

    def _format_jargon(self, jargon: List[JargonTerm]) -> str:
        """Format jargon terms for prompt inclusion."""
        if not jargon:
            return "No internal jargon terms available."
        
        return "\n".join([
            f"- {term.term}: {term.definition}" +
            (f" (e.g., {', '.join(term.examples)})" if term.examples else "")
            for term in jargon
        ])

    def _generate_feature_id(self) -> str:
        """Generate a unique feature ID."""
        return f"feature_{int(time.time() * 1000)}_{str(uuid.uuid4())[:8]}"

    async def _save_analysis_result(
        self, 
        user_id: str, 
        result: Dict[str, Any], 
        feature_details: FeatureSubmission
    ) -> None:
        """
        Save analysis result to database.
        
        Args:
            user_id: ID of the user who requested the analysis
            result: Analysis result dictionary
            feature_details: Original feature submission details
        """
        if not self.supabase:
            logger.warning("Supabase not available, skipping result save")
            return

        try:
            insert_data = {
                "user_id": user_id,
                "feature_name": feature_details.feature_name,
                "feature_description": feature_details.feature_description,
                "category": feature_details.category,
                "compliance_flag": result["compliance_flag"],
                "reasoning": result["reasoning"],
                "evidence": result["evidence"],
                "excerpt": result["excerpt"],
                "confidence_score": result["confidence_score"],
                "related_regulations": result["related_regulations"],
                "analysed_at": time.strftime('%Y-%m-%dT%H:%M:%S+00:00'),
                "status": "completed"
            }

            response = self.supabase.table("features").insert(insert_data).execute()
            
            if response.data:
                logger.info(f"Analysis result saved successfully for user {user_id}")
            else:
                logger.warning("No data returned from insert operation")
                
        except Exception as e:
            logger.error(f"Database save error: {e}")
            # Don't throw here to avoid breaking the main analysis flow
