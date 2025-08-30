#!/usr/bin/env python3
"""
RAG Database Management Script

This script provides utilities for managing the regulatory RAG database,
including indexing documents, searching, and database maintenance.
"""

import asyncio
import argparse
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from rag import RegulationRAGDatabase, get_rag_database, index_preset_regulations
from schemas.compliance import RegulatoryFramework

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def index_sample_regulations():
    """Index the sample regulation files."""
    try:
        rag_db = get_rag_database()
        
        # Get the regulations directory
        regulations_dir = Path(__file__).parent / "sample"
        
        if not regulations_dir.exists():
            logger.error(f"Regulations directory not found: {regulations_dir}")
            return
        
        logger.info("Indexing sample regulations...")
        
        # Index GDPR
        gdpr_file = regulations_dir / "gdpr_summary.txt"
        if gdpr_file.exists():
            with open(gdpr_file, 'r', encoding='utf-8') as f:
                gdpr_text = f.read()
            
            gdpr_framework = RegulatoryFramework(
                id="gdpr",
                name="GDPR",
                full_name="General Data Protection Regulation",
                jurisdiction="EU",
                description="European Union data protection regulation",
                category="Data Protection",
                active=True
            )
            
            doc_id = await rag_db.add_regulation_text(
                regulation_text=gdpr_text,
                regulation_name="GDPR",
                jurisdiction="EU",
                framework=gdpr_framework,
                metadata={"source": "sample", "language": "en"}
            )
            logger.info(f"Indexed GDPR with document ID: {doc_id}")
        
        # Index CCPA
        ccpa_file = regulations_dir / "ccpa_summary.txt"
        if ccpa_file.exists():
            with open(ccpa_file, 'r', encoding='utf-8') as f:
                ccpa_text = f.read()
            
            ccpa_framework = RegulatoryFramework(
                id="ccpa",
                name="CCPA",
                full_name="California Consumer Privacy Act",
                jurisdiction="US-CA",
                description="California state privacy regulation",
                category="Data Protection",
                active=True
            )
            
            doc_id = await rag_db.add_regulation_text(
                regulation_text=ccpa_text,
                regulation_name="CCPA",
                jurisdiction="US-CA",
                framework=ccpa_framework,
                metadata={"source": "sample", "language": "en"}
            )
            logger.info(f"Indexed CCPA with document ID: {doc_id}")
        
        # Index COPPA
        coppa_file = regulations_dir / "coppa_summary.txt"
        if coppa_file.exists():
            with open(coppa_file, 'r', encoding='utf-8') as f:
                coppa_text = f.read()
            
            coppa_framework = RegulatoryFramework(
                id="coppa",
                name="COPPA",
                full_name="Children's Online Privacy Protection Act",
                jurisdiction="US",
                description="US federal children's privacy regulation",
                category="Children's Privacy",
                active=True
            )
            
            doc_id = await rag_db.add_regulation_text(
                regulation_text=coppa_text,
                regulation_name="COPPA",
                jurisdiction="US",
                framework=coppa_framework,
                metadata={"source": "sample", "language": "en"}
            )
            logger.info(f"Indexed COPPA with document ID: {doc_id}")
        
        logger.info("Sample regulations indexed successfully!")
        
        # Show stats
        stats = rag_db.get_collection_stats()
        logger.info(f"Database stats: {json.dumps(stats, indent=2)}")
        
    except Exception as e:
        logger.error(f"Failed to index sample regulations: {e}")


async def search_regulations(query: str, jurisdiction: str = None, top_k: int = 5):
    """Search for regulations using a query."""
    try:
        rag_db = get_rag_database()
        
        logger.info(f"Searching for: '{query}'")
        if jurisdiction:
            logger.info(f"Jurisdiction filter: {jurisdiction}")
        
        results = await rag_db.search(
            query=query,
            top_k=top_k,
            jurisdiction_filter=jurisdiction
        )
        
        logger.info(f"Found {len(results)} results:")
        
        for i, result in enumerate(results, 1):
            print(f"\n--- Result {i} (Score: {result.score:.3f}) ---")
            print(f"Source: {result.metadata.get('regulation_name', 'Unknown')}")
            print(f"Jurisdiction: {result.metadata.get('jurisdiction', 'Unknown')}")
            print(f"Framework: {result.metadata.get('framework_name', 'Unknown')}")
            print(f"Content: {result.content[:500]}...")
            if len(result.content) > 500:
                print("(truncated)")
        
    except Exception as e:
        logger.error(f"Search failed: {e}")


async def get_context_for_feature(feature_description: str, jurisdiction: str):
    """Get relevant regulatory context for a feature."""
    try:
        rag_db = get_rag_database()
        
        logger.info(f"Getting context for feature: '{feature_description}'")
        logger.info(f"Jurisdiction: {jurisdiction}")
        
        context = await rag_db.get_relevant_context(
            feature_description=feature_description,
            jurisdiction=jurisdiction
        )
        
        print(f"\n--- Relevant Regulatory Context ---")
        print(context)
        
    except Exception as e:
        logger.error(f"Failed to get context: {e}")


async def list_documents():
    """List all documents in the database."""
    try:
        rag_db = get_rag_database()
        
        documents = await rag_db.list_documents()
        
        logger.info(f"Found {len(documents)} documents:")
        
        for doc in documents:
            print(f"\n--- Document ---")
            print(f"ID: {doc['document_id']}")
            print(f"Name: {doc.get('regulation_name', doc.get('filename', 'Unknown'))}")
            print(f"Jurisdiction: {doc.get('jurisdiction', 'Unknown')}")
            print(f"Framework: {doc.get('framework_name', 'Unknown')}")
            print(f"Type: {doc.get('document_type', 'Unknown')}")
        
    except Exception as e:
        logger.error(f"Failed to list documents: {e}")


async def show_stats():
    """Show database statistics."""
    try:
        rag_db = get_rag_database()
        stats = rag_db.get_collection_stats()
        
        print("\n--- RAG Database Statistics ---")
        print(json.dumps(stats, indent=2))
        
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")


async def reset_database():
    """Reset the entire database."""
    try:
        rag_db = get_rag_database()
        
        confirm = input("Are you sure you want to reset the entire database? This will delete all data. (yes/no): ")
        if confirm.lower() not in ['yes', 'y']:
            logger.info("Database reset cancelled.")
            return
        
        success = await rag_db.reset_database()
        if success:
            logger.info("Database reset successfully!")
        else:
            logger.error("Failed to reset database.")
        
    except Exception as e:
        logger.error(f"Failed to reset database: {e}")


async def test_rag_system():
    """Run comprehensive tests on the RAG system."""
    try:
        # reset database first
        await reset_database()

        logger.info("Running RAG system tests...")
        
        # Test 1: Index sample regulations
        logger.info("Test 1: Indexing sample regulations")
        await index_sample_regulations()
        
        # Test 2: Search for data processing
        logger.info("\nTest 2: Searching for data processing regulations")
        await search_regulations("data processing and collection", top_k=3)
        
        # Test 3: Search for children's privacy (COPPA)
        logger.info("\nTest 3: Searching for children's privacy regulations")
        await search_regulations("children under 13 parental consent", top_k=3)
        
        # Test 4: Get context for a specific feature
        logger.info("\nTest 4: Getting context for user analytics feature")
        await get_context_for_feature(
            "We collect user analytics data including page views, click events, and user behavior patterns for improving our service",
            "EU"
        )
        
        # Test 5: Show final stats
        logger.info("\nTest 5: Final database statistics")
        await show_stats()
        
        logger.info("\n✅ All tests completed successfully!")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")

async def test_with_pdf_files():
    """Test the RAG system with regulatory PDF files."""
    try:
        # reset database first
        await reset_database()

        logger.info("Running RAG system tests with PDF files...")
        
        # Test 1: Index sample regulations
        logger.info("Test 1: Indexing sample regulations")
        await index_preset_regulations()
        
        # Test 2: Search for data processing
        logger.info("\nTest 2: Searching for data processing regulations")
        await search_regulations("data processing and collection", top_k=3)
        
        # Test 3: Search for children's privacy (COPPA)
        logger.info("\nTest 3: Searching for children's privacy regulations")
        await search_regulations("children under 13 parental consent", top_k=3)
        
        # Test 4: Get context for a specific feature
        logger.info("\nTest 4: Getting context for user analytics feature")
        await get_context_for_feature(
            "We collect user analytics data including page views, click events, and user behavior patterns for improving our service",
            "EU"
        )
        
        # Test 5: Show final stats
        logger.info("\nTest 5: Final database statistics")
        await show_stats()
        
        logger.info("\n✅ All tests completed successfully!")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")

def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description="RAG Database Management")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Index command
    index_parser = subparsers.add_parser('index', help='Index sample regulations')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search regulations')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--jurisdiction', '-j', help='Filter by jurisdiction')
    search_parser.add_argument('--top-k', '-k', type=int, default=5, help='Number of results')
    
    # Context command
    context_parser = subparsers.add_parser('context', help='Get context for a feature')
    context_parser.add_argument('feature', help='Feature description')
    context_parser.add_argument('jurisdiction', help='Jurisdiction')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all documents')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show database statistics')
    
    # Reset command
    reset_parser = subparsers.add_parser('reset', help='Reset database')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Run comprehensive tests')
    
    # Test PDF command
    test_pdf_parser = subparsers.add_parser('test_pdf', help='Run tests with PDF files')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Run the appropriate command
    if args.command == 'index':
        asyncio.run(index_sample_regulations())
    elif args.command == 'search':
        asyncio.run(search_regulations(args.query, args.jurisdiction, args.top_k))
    elif args.command == 'context':
        asyncio.run(get_context_for_feature(args.feature, args.jurisdiction))
    elif args.command == 'list':
        asyncio.run(list_documents())
    elif args.command == 'stats':
        asyncio.run(show_stats())
    elif args.command == 'reset':
        asyncio.run(reset_database())
    elif args.command == 'test':
        asyncio.run(test_rag_system())
    elif args.command == 'test_pdf':
        asyncio.run(test_with_pdf_files())

if __name__ == "__main__":
    main()
