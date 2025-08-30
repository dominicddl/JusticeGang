#!/usr/bin/env python3
"""
Intelligent RAG Database Demonstration

This script demonstrates the enhanced RAG system with intelligent metadata extraction
that automatically analyzes regulation content to determine jurisdiction, category,
enforcement level, target entities, and key concepts.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from rag.rag import get_rag_database, extract_regulation_metadata
from schemas.compliance import RegulatoryFramework


async def demonstrate_intelligent_metadata():
    """Demonstrate intelligent metadata extraction."""
    
    print("🤖 Intelligent RAG Database Demonstration")
    print("=" * 60)
    
    # Sample regulation texts from different jurisdictions
    test_regulations = [
        {
            "name": "EU GDPR Article 8",
            "text": """
            Article 8 - Conditions applicable to child's consent in relation to information society services
            
            Where Article 6(1)(a) applies, in relation to the offer of information society services directly 
            to a child, the processing of the personal data of a child shall be lawful where the child is at 
            least 16 years old. Where the child is below the age of 16 years, such processing shall be lawful 
            only if and to the extent that consent is given or authorised by the holder of parental responsibility 
            over the child. Member States may provide by law for a lower age for those purposes provided that 
            such lower age is not below 13 years.
            """
        },
        {
            "name": "US COPPA Section 1303",
            "text": """
            18 USC 1303 - Children's Online Privacy Protection
            
            It is unlawful for an operator of a website or online service directed to children, or any operator 
            that has actual knowledge that it is collecting personal information from a child, to collect personal 
            information from a child in a manner that violates federal regulations. The operator must obtain 
            verifiable parental consent and provide clear disclosure of data collection practices. 
            Violations may result in civil penalties and criminal prosecution.
            """
        },
        {
            "name": "California Social Media Bill",
            "text": """
            California Assembly Bill - Social Media Platform Transparency
            
            Social media platforms operating in California must implement algorithmic transparency measures 
            for content recommendation systems. Platforms shall provide users with meaningful control over 
            algorithmic feeds and disclose data processing practices. Business entities failing to comply 
            face administrative fines up to $250,000 per violation.
            """
        }
    ]
    
    rag_db = get_rag_database()
    
    for i, regulation in enumerate(test_regulations, 1):
        print(f"\n📋 Test {i}: {regulation['name']}")
        print("-" * 40)
        
        # Extract intelligent metadata
        metadata = extract_regulation_metadata(regulation["text"], f"{regulation['name']}.txt")
        
        print(f"🌍 Jurisdiction: {metadata['jurisdiction']}")
        print(f"📂 Category: {metadata['category']}")
        print(f"🎯 Scope: {metadata['scope']}")
        print(f"⚖️  Enforcement Level: {metadata['enforcement_level']}")
        print(f"🏢 Target Entities: {', '.join(metadata['target_entities']) or 'None detected'}")
        print(f"🔑 Key Concepts: {', '.join(metadata['key_concepts']) or 'None detected'}")
        
        # Create framework using extracted data
        framework = RegulatoryFramework(
            id=f"demo_{i}",
            name=regulation["name"],
            full_name=regulation["name"],
            jurisdiction=metadata["jurisdiction"],
            category=metadata["category"],
            active=True
        )
        
        # Prepare metadata for ChromaDB (convert lists to strings)
        full_metadata = {
            "jurisdiction": metadata["jurisdiction"],
            "category": metadata["category"],
            "scope": metadata["scope"],
            "enforcement_level": metadata["enforcement_level"],
            "target_entities": ", ".join(metadata["target_entities"]),
            "key_concepts": ", ".join(metadata["key_concepts"]),
            "document_type": "regulation",
            "demo": "true"
        }
        
        # Add to RAG database
        doc_id = await rag_db.add_regulation_text(
            regulation_text=regulation["text"],
            regulation_name=regulation["name"],
            jurisdiction=metadata["jurisdiction"],
            framework=framework,
            metadata=full_metadata
        )
        
        print(f"✅ Indexed as: {doc_id}")


async def demonstrate_intelligent_search():
    """Demonstrate how intelligent metadata improves search results."""
    
    print(f"\n🔍 Intelligent Search Demonstration")
    print("=" * 60)
    
    rag_db = get_rag_database()
    
    search_queries = [
        {
            "query": "children under 16 parental consent requirements",
            "description": "Child privacy regulations"
        },
        {
            "query": "social media algorithmic transparency business requirements",
            "description": "Platform transparency laws"
        },
        {
            "query": "personal data processing violations criminal penalties",
            "description": "High enforcement regulations"
        }
    ]
    
    for query_info in search_queries:
        print(f"\n🔎 Query: '{query_info['query']}'")
        print(f"📝 Looking for: {query_info['description']}")
        print("-" * 50)
        
        results = await rag_db.search(
            query=query_info["query"],
            top_k=3
        )
        
        for i, result in enumerate(results, 1):
            print(f"\n📄 Result {i} (Relevance: {result.score:.3f})")
            print(f"   📋 Regulation: {result.metadata.get('regulation_name', 'Unknown')}")
            print(f"   🌍 Jurisdiction: {result.metadata.get('jurisdiction', 'Unknown')}")
            print(f"   📂 Category: {result.metadata.get('category', 'Unknown')}")
            print(f"   ⚖️  Enforcement: {result.metadata.get('enforcement_level', 'Unknown')}")
            print(f"   🔑 Key Concepts: {result.metadata.get('key_concepts', 'None')}")
            print(f"   📄 Content Preview: {result.content[:150]}...")


async def demonstrate_context_retrieval():
    """Demonstrate intelligent context retrieval for compliance analysis."""
    
    print(f"\n🎯 Context Retrieval for Compliance Analysis")
    print("=" * 60)
    
    rag_db = get_rag_database()
    
    feature_scenarios = [
        {
            "name": "Children's Gaming App",
            "description": "A mobile gaming app designed for children ages 8-14 that collects usernames, game progress, and device information for leaderboards and personalized content recommendations.",
            "jurisdiction": "EU"
        },
        {
            "name": "Social Media Platform", 
            "description": "A social media platform that uses AI algorithms to curate feeds, allows content sharing, and targets ads based on user behavior and preferences.",
            "jurisdiction": "US-CA"
        }
    ]
    
    for scenario in feature_scenarios:
        print(f"\n🎮 Scenario: {scenario['name']}")
        print(f"📝 Description: {scenario['description']}")
        print(f"🌍 Jurisdiction: {scenario['jurisdiction']}")
        print("-" * 50)
        
        context = await rag_db.get_relevant_context(
            feature_description=scenario["description"],
            jurisdiction=scenario["jurisdiction"],
            max_context_length=1500
        )
        
        print("📋 Relevant Regulatory Context:")
        print(context)


async def main():
    """Main demonstration function."""
    try:
        print("🚀 Starting Intelligent RAG Database Demo\n")
        
        # Demo 1: Intelligent metadata extraction
        await demonstrate_intelligent_metadata()
        
        # Demo 2: Intelligent search
        await demonstrate_intelligent_search()
        
        # Demo 3: Context retrieval
        await demonstrate_context_retrieval()
        
        print(f"\n🎉 Demo completed successfully!")
        print("\n📊 Key Features Demonstrated:")
        print("• Automatic jurisdiction detection (EU, US, US-CA)")
        print("• Category classification (Children's Privacy, Social Media, etc.)")
        print("• Enforcement level analysis (High, Medium, Low)")
        print("• Target entity identification (Platform Operators, Businesses)")
        print("• Key concept extraction (Consent, Transparency, etc.)")
        print("• Intelligent search with metadata filtering")
        print("• Context-aware regulatory guidance")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
