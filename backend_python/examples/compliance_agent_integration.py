#!/usr/bin/env python3
"""
Compliance Agent Integration Example

This example shows how to integrate the new OpenAI wrapper with the existing 
compliance agent to provide enhanced functionality.

Usage:
    python examples/compliance_agent_integration.py
"""

import os
import sys
import asyncio
from typing import Dict, Any

# Set up the path to import from src
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from agents.openai_wrapper import (
    OpenAIWrapper,
    OpenAIModel,
    MessageRole,
    ChatMessage,
    CommonPrompts,
    create_analysis_wrapper
)


class EnhancedComplianceAgent:
    """
    Enhanced compliance agent using the new OpenAI wrapper.
    
    This version provides:
    - Better streaming support for real-time analysis
    - Cost tracking for budget management
    - Multiple model support for different analysis types
    - Improved prompt templates
    """
    
    def __init__(self):
        """Initialize the enhanced compliance agent."""
        self.wrapper = create_analysis_wrapper()
        self.total_cost = 0.0
        self.analysis_count = 0
    
    async def analyze_feature_enhanced(
        self,
        feature_name: str,
        feature_description: str,
        jurisdiction: str,
        category: str = "General",
        stream_callback: callable = None
    ) -> Dict[str, Any]:
        """
        Enhanced feature analysis with streaming and cost tracking.
        
        Args:
            feature_name: Name of the feature
            feature_description: Description of the feature
            jurisdiction: Legal jurisdiction
            category: Feature category
            stream_callback: Optional callback for streaming updates
            
        Returns:
            Analysis result with enhanced metadata
        """
        
        # Create enhanced compliance analysis prompt
        system_message = """You are an expert AI compliance analyst specializing in geo-specific regulatory requirements. 

Your analysis should be thorough, accurate, and actionable. Consider:
- Data privacy laws (GDPR, CCPA, etc.)
- Content regulations
- Age restrictions
- Cross-border data transfer rules
- Industry-specific compliance requirements

Provide your response in JSON format with the following structure:
{
    "compliance_flag": "required|not_required|needs_review",
    "confidence_score": 0.0-1.0,
    "reasoning": "Detailed explanation",
    "related_regulations": ["regulation1", "regulation2"],
    "risk_level": "low|medium|high",
    "recommendations": ["action1", "action2"],
    "implementation_complexity": "low|medium|high"
}"""

        user_message = f"""Analyze this feature for compliance requirements:

**Feature Details:**
- Name: {feature_name}
- Description: {feature_description}
- Category: {category}
- Jurisdiction: {jurisdiction}

**Analysis Requirements:**
1. Identify any regulatory triggers
2. Assess compliance requirements
3. Evaluate implementation complexity
4. Provide specific recommendations

Please provide a comprehensive analysis."""

        messages = [
            ChatMessage(MessageRole.SYSTEM, system_message),
            ChatMessage(MessageRole.USER, user_message)
        ]
        
        if stream_callback:
            # Use streaming for real-time updates
            full_response = ""
            async for chunk in self.wrapper.complete_chat_streaming(
                messages=messages,
                callback=stream_callback,
                temperature=0.1  # Low temperature for consistent analysis
            ):
                if not chunk.is_final:
                    full_response += chunk.content
            
            response_content = full_response
            usage = None  # Usage not available in streaming mode
        else:
            # Use regular completion
            response = await self.wrapper.complete_chat(
                messages=messages,
                temperature=0.1,
                include_usage=True
            )
            response_content = response.content
            usage = response.usage
        
        # Track costs
        if usage:
            cost = self.wrapper.estimate_cost(
                usage.get('prompt_tokens', 0),
                usage.get('completion_tokens', 0)
            )
            self.total_cost += cost
        
        self.analysis_count += 1
        
        # Parse JSON response
        try:
            import json
            import re
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response_content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                raise ValueError("No valid JSON found in response")
            
            # Add metadata
            result.update({
                "analysis_id": f"enhanced_{self.analysis_count}",
                "model_used": self.wrapper.default_model.value,
                "total_session_cost": self.total_cost,
                "usage_stats": usage
            })
            
            return result
            
        except Exception as e:
            # Fallback response
            return {
                "compliance_flag": "needs_review",
                "confidence_score": 0.0,
                "reasoning": f"Analysis parsing failed: {str(e)}. Manual review required.",
                "related_regulations": [],
                "risk_level": "medium",
                "recommendations": ["Manual compliance review required"],
                "implementation_complexity": "unknown",
                "analysis_id": f"enhanced_{self.analysis_count}_fallback",
                "model_used": self.wrapper.default_model.value,
                "total_session_cost": self.total_cost,
                "usage_stats": usage
            }
    
    async def batch_analyze_features(self, features: list) -> list:
        """
        Analyze multiple features in batch with cost optimization.
        
        Args:
            features: List of feature dictionaries
            
        Returns:
            List of analysis results
        """
        results = []
        
        print(f"Starting batch analysis of {len(features)} features...")
        
        for i, feature in enumerate(features, 1):
            print(f"Analyzing feature {i}/{len(features)}: {feature['name']}")
            
            result = await self.analyze_feature_enhanced(
                feature_name=feature['name'],
                feature_description=feature['description'],
                jurisdiction=feature.get('jurisdiction', 'Global'),
                category=feature.get('category', 'General')
            )
            
            results.append(result)
            
            # Show cost tracking
            print(f"  Status: {result['compliance_flag']}")
            print(f"  Session cost so far: ${self.total_cost:.4f}")
        
        return results
    
    async def compare_models_analysis(
        self,
        feature_name: str,
        feature_description: str,
        jurisdiction: str
    ) -> Dict[str, Any]:
        """
        Compare analysis results from different models.
        
        Args:
            feature_name: Name of the feature
            feature_description: Description of the feature
            jurisdiction: Legal jurisdiction
            
        Returns:
            Comparison results from different models
        """
        models_to_test = [
            OpenAIModel.GPT_3_5_TURBO,
            OpenAIModel.GPT_4_TURBO
        ]
        
        results = {}
        
        for model in models_to_test:
            # Create wrapper for specific model
            model_wrapper = OpenAIWrapper(
                default_model=model,
                temperature=0.1
            )
            
            messages = [
                ChatMessage(
                    MessageRole.SYSTEM,
                    "You are a compliance analyst. Provide a brief compliance assessment."
                ),
                ChatMessage(
                    MessageRole.USER,
                    f"Analyze {feature_name} ({feature_description}) for {jurisdiction} compliance requirements."
                )
            ]
            
            response = await model_wrapper.complete_chat(
                messages=messages,
                include_usage=True
            )
            
            results[model.value] = {
                "response": response.content,
                "response_time_ms": response.response_time_ms,
                "usage": response.usage,
                "estimated_cost": model_wrapper.estimate_cost(
                    response.usage.get('prompt_tokens', 0) if response.usage else 0,
                    response.usage.get('completion_tokens', 0) if response.usage else 0,
                    model
                )
            }
        
        return results
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get session statistics."""
        return {
            "total_analyses": self.analysis_count,
            "total_cost": self.total_cost,
            "average_cost_per_analysis": self.total_cost / max(self.analysis_count, 1),
            "model_used": self.wrapper.default_model.value
        }


async def demo_enhanced_compliance_agent():
    """Demonstrate the enhanced compliance agent."""
    print("Enhanced Compliance Agent Demo")
    print("=" * 50)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not set!")
        return
    
    agent = EnhancedComplianceAgent()
    
    # Demo 1: Single feature analysis with streaming
    print("\n1. Single Feature Analysis (with streaming)")
    print("-" * 40)
    
    def stream_callback(token):
        print(token, end="", flush=True)
    
    result = await agent.analyze_feature_enhanced(
        feature_name="User Chat System",
        feature_description="Real-time messaging system that stores user conversations and allows file sharing",
        jurisdiction="European Union",
        category="Communication",
        stream_callback=stream_callback
    )
    
    print(f"\n\nAnalysis Result:")
    print(f"Compliance Flag: {result['compliance_flag']}")
    print(f"Risk Level: {result['risk_level']}")
    print(f"Confidence: {result['confidence_score']}")
    
    # Demo 2: Batch analysis
    print("\n\n2. Batch Feature Analysis")
    print("-" * 40)
    
    features = [
        {
            "name": "Analytics Dashboard",
            "description": "Internal dashboard showing user engagement metrics",
            "jurisdiction": "United States",
            "category": "Analytics"
        },
        {
            "name": "Location-based Recommendations",
            "description": "Uses GPS data to provide location-specific content",
            "jurisdiction": "California, USA",
            "category": "Location Services"
        },
        {
            "name": "Age Verification",
            "description": "Verifies user age for content access",
            "jurisdiction": "United Kingdom",
            "category": "Age Verification"
        }
    ]
    
    batch_results = await agent.batch_analyze_features(features)
    
    print(f"\nBatch Analysis Summary:")
    for i, result in enumerate(batch_results):
        print(f"Feature {i+1}: {result['compliance_flag']} (Risk: {result['risk_level']})")
    
    # Demo 3: Model comparison
    print("\n\n3. Model Comparison")
    print("-" * 40)
    
    comparison = await agent.compare_models_analysis(
        feature_name="Payment Processing",
        feature_description="Handles credit card payments and stores billing information",
        jurisdiction="Global"
    )
    
    for model, result in comparison.items():
        print(f"\n{model}:")
        print(f"  Response time: {result['response_time_ms']}ms")
        print(f"  Estimated cost: ${result['estimated_cost']:.6f}")
        print(f"  Response preview: {result['response'][:100]}...")
    
    # Demo 4: Session statistics
    print("\n\n4. Session Statistics")
    print("-" * 40)
    
    stats = agent.get_session_stats()
    print(f"Total analyses: {stats['total_analyses']}")
    print(f"Total cost: ${stats['total_cost']:.4f}")
    print(f"Average cost per analysis: ${stats['average_cost_per_analysis']:.4f}")
    print(f"Model used: {stats['model_used']}")


if __name__ == "__main__":
    asyncio.run(demo_enhanced_compliance_agent())
