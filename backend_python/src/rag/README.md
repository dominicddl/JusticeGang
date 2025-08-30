# RAG Database for Regulatory Compliance

This directory contains the implementation of a Retrieval-Augmented Generation (RAG) database system for regulatory documents using ChromaDB and sentence transformers.

## Overview

The RAG system enables:
- **Document Indexing**: Index regulatory documents (PDF, DOCX, TXT, MD) into a vector database
- **Semantic Search**: Search for relevant regulations using natural language queries
- **Context Retrieval**: Get relevant regulatory context for compliance analysis
- **Multi-jurisdiction Support**: Filter by jurisdiction and regulatory framework

## Key Components

### 1. `rag.py`
The main RAG implementation containing:
- `RegulationRAGDatabase`: Core RAG database class
- Document chunking and embedding generation
- Search and retrieval functionality
- Database management utilities

### 2. `rag_manager.py`
Command-line management tool for:
- Indexing sample regulations
- Searching the database
- Managing documents
- Running tests

### 3. `regulations/`
Directory containing sample regulatory documents:
- `gdpr_summary.txt`: GDPR (EU) regulations
- `ccpa_summary.txt`: CCPA (California) regulations  
- `coppa_summary.txt`: COPPA (US Federal) regulations

## Features

### Document Processing
- Supports PDF, DOCX, TXT, and Markdown files
- Automatic text extraction and chunking
- Metadata preservation and enrichment

### Vector Search
- Uses Sentence Transformers for embeddings (`all-MiniLM-L6-v2`)
- ChromaDB for persistent vector storage
- Semantic similarity search with scoring

### Multi-jurisdictional Support
- Filter searches by jurisdiction (EU, US, US-CA, etc.)
- Framework-based organization (GDPR, CCPA, COPPA, etc.)
- Hierarchical metadata structure

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. The system will automatically create the ChromaDB database on first use in `./chroma_db/`

## Quick Start

### 1. Index Sample Regulations
```bash
cd backend_python
python src/rag/rag_manager.py index
```

### 2. Search Regulations
```bash
python src/rag/rag_manager.py search "data processing requirements" --jurisdiction EU
```

### 3. Get Context for Feature Analysis
```bash
python src/rag/rag_manager.py context "user analytics tracking" "EU"
```

### 4. Run Comprehensive Tests
```bash
python src/rag/rag_manager.py test
```

## API Integration

The RAG system is integrated with the FastAPI compliance routes:

### Search Endpoint
```http
POST /compliance/rag/search
{
  "query": "data processing requirements",
  "jurisdiction": "EU",
  "top_k": 5
}
```

### Add Regulation Endpoint
```http
POST /compliance/rag/add-regulation
Form data:
- regulation_name: "Custom Regulation"
- regulation_text: "Full text content..."
- jurisdiction: "US"
```

### Database Stats
```http
GET /compliance/rag/stats
```

## Configuration

Environment variables:
- `RAG_PERSIST_DIR`: Database storage directory (default: `./chroma_db`)
- `RAG_COLLECTION_NAME`: Collection name (default: `regulations`)
- `RAG_EMBEDDING_MODEL`: Embedding model (default: `all-MiniLM-L6-v2`)

## Architecture

```
RAG Database Architecture
├── Document Ingestion
│   ├── File Upload (PDF, DOCX, TXT, MD)
│   ├── Text Extraction
│   └── Metadata Enrichment
├── Text Processing
│   ├── Tokenization (tiktoken)
│   ├── Chunking (512 tokens, 50 overlap)
│   └── Embedding Generation (Sentence Transformers)
├── Vector Storage
│   ├── ChromaDB Persistent Client
│   ├── Similarity Search
│   └── Metadata Filtering
└── Retrieval
    ├── Semantic Search
    ├── Score Ranking
    └── Context Assembly
```

## Use Cases

### 1. Compliance Analysis
Retrieve relevant regulations for feature compliance checking:
```python
context = await rag_db.get_relevant_context(
    feature_description="User data collection and analytics",
    jurisdiction="EU"
)
```

### 2. Regulation Search
Find specific regulatory requirements:
```python
results = await rag_db.search(
    query="children under 13 parental consent",
    jurisdiction_filter="US"
)
```

### 3. Knowledge Base
Build a searchable knowledge base of regulations:
```python
# Add new regulation
doc_id = await rag_db.add_regulation_text(
    regulation_text=full_text,
    regulation_name="New Privacy Law",
    jurisdiction="US-NY"
)
```

## Performance

- **Indexing**: ~1-2 seconds per document (depending on size)
- **Search**: <100ms for typical queries
- **Storage**: ~1KB per text chunk in ChromaDB
- **Memory**: Embedding model requires ~50MB RAM

## Testing

Run the test suite:
```bash
python test_rag.py
```

The test includes:
1. Document indexing
2. Semantic search validation
3. Context retrieval testing
4. Performance benchmarking

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure you're running from the correct directory and have installed dependencies
2. **ChromaDB Errors**: Delete `./chroma_db/` to reset the database
3. **Memory Issues**: Reduce chunk size or use a smaller embedding model
4. **Search Quality**: Add more diverse training documents or tune chunk parameters

### Logs

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Future Enhancements

- [ ] Support for more document formats (HTML, RTF)
- [ ] Multi-language regulation support
- [ ] Advanced metadata extraction
- [ ] Regulatory change tracking
- [ ] Integration with external regulation APIs
- [ ] Custom fine-tuned embedding models
- [ ] Hybrid search (keyword + semantic)
