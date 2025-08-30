#!/usr/bin/env python3
"""
Test script for the RAG database implementation.

This script demonstrates the key functionality of the RAG database
including indexing documents, searching, and retrieving context.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from rag.rag_manager import test_rag_system


async def main():
    """Run the RAG test."""
    print("=" * 60)
    print("RAG Database Test Suite")
    print("=" * 60)
    
    try:
        await test_rag_system()
        print("\n🎉 RAG database test completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
