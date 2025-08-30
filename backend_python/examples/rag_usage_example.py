#!/usr/bin/env python3
"""
RAG Database Usage Example

This example demonstrates how to use the RAG database for regulatory compliance.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from rag.rag import get_rag_database
from schemas.compliance import RegulatoryFramework


async def demonstrate_rag_usage():
    """Demonstrate key RAG database functionality."""
    
    print("🚀 RAG Database Usage Example")
    print("=" * 50)
    
    # Get the RAG database instance
    rag_db = get_rag_database()
    
    # Example 1: Add a sample regulation
    print("\n📝 Example 1: Adding a regulation")
    
    sample_regulation = """
    Data Minimization Principle
    
    Organizations must collect only personal data that is adequate, relevant, 
    and limited to what is necessary in relation to the purposes for which 
    they are processed. Data subjects have the right to request deletion 
    of unnecessary personal data.
    
    Processing must be transparent and lawful, with clear consent mechanisms
    for data collection and use.
    """
    
    framework = RegulatoryFramework(
        id="example_reg",
        name="Example Privacy Regulation",
        full_name="Example Data Privacy Regulation",
        jurisdiction="Example-Country",
        category="Data Protection",
        active=True
    )
    
    try:
        doc_id = await rag_db.add_regulation_text(
            regulation_text=sample_regulation,
            regulation_name="Data Minimization Principle",
            jurisdiction="Example-Country",
            framework=framework
        )
        print(f"✅ Added regulation with ID: {doc_id}")
    except Exception as e:
        print(f"❌ Failed to add regulation: {e}")
    
    # Example 2: Search for data processing regulations
    print("\n🔍 Example 2: Searching for data processing regulations")
    
    try:
        results = await rag_db.search(
            query="data collection and processing requirements",
            top_k=3
        )
        
        print(f"Found {len(results)} results:")
        for i, result in enumerate(results, 1):
            print(f"\n--- Result {i} (Score: {result.score:.3f}) ---")
            print(f"Source: {result.metadata.get('regulation_name', 'Unknown')}")
            print(f"Content preview: {result.content[:200]}...")
    except Exception as e:
        print(f"❌ Search failed: {e}")
    
    # Example 3: Get regulatory context for a feature
    print("\n🎯 Example 3: Getting context for a specific feature")
    
    feature_description = """
    We are building a user analytics system that tracks:
    - Page views and click events
    - User session duration
    - Geographic location data
    - Device and browser information
    - User preferences and settings
    
    This data helps us improve user experience and service quality.
    """
    
    try:
        context = await rag_db.get_relevant_context(
            feature_description=feature_description,
            jurisdiction="EU",  # Look for EU-specific regulations
            max_context_length=2000
        )
        
        print("📋 Relevant regulatory context:")
        print("-" * 40)
        print(context)
    except Exception as e:
        print(f"❌ Context retrieval failed: {e}")
    
    # Example 4: Database statistics
    print("\n📊 Example 4: Database statistics")
    
    try:
        stats = rag_db.get_collection_stats()
        print(f"Total documents: {stats.get('total_documents', 0)}")
        print(f"Total chunks: {stats.get('total_chunks', 0)}")
        print(f"Jurisdictions: {list(stats.get('jurisdictions', {}).keys())}")
        print(f"Frameworks: {list(stats.get('frameworks', {}).keys())}")
    except Exception as e:
        print(f"❌ Stats retrieval failed: {e}")
    
    # Example 5: Advanced search with filters
    print("\n🔎 Example 5: Advanced search with jurisdiction filter")
    
    try:
        eu_results = await rag_db.search(
            query="consent requirements for data processing",
            top_k=2,
            jurisdiction_filter="EU"
        )
        
        print(f"Found {len(eu_results)} EU-specific results:")
        for result in eu_results:
            regulation_name = result.metadata.get('regulation_name', 'Unknown')
            jurisdiction = result.metadata.get('jurisdiction', 'Unknown')
            print(f"- {regulation_name} ({jurisdiction})")
    except Exception as e:
        print(f"❌ Filtered search failed: {e}")
    
    print("\n🎉 RAG Database example completed!")


async def main():
    """Main function."""
    try:
        await demonstrate_rag_usage()
    except Exception as e:
        print(f"\n💥 Example failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
