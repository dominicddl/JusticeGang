import os
import logging
import hashlib
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path
import asyncio
from dataclasses import dataclass

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import tiktoken

from src.utils.document_processor import process_document
from src.schemas.compliance import RegulatoryFramework

logger = logging.getLogger(__name__)

REGULATIONS_DIRECTORY = Path(__file__).parent / "regulations"

@dataclass
class DocumentChunk:
    """Represents a chunk of a document with metadata."""
    content: str
    metadata: Dict[str, Any]
    chunk_id: str
    document_id: str
    chunk_index: int


@dataclass
class RAGSearchResult:
    """Represents a search result from the RAG database."""
    content: str
    score: float
    metadata: Dict[str, Any]
    document_id: str
    chunk_id: str


class RegulationRAGDatabase:
    """
    RAG (Retrieval-Augmented Generation) database for regulatory documents using ChromaDB.
    
    This class provides functionality to:
    - Index regulatory documents into a vector database
    - Perform semantic search on regulations
    - Retrieve relevant context for compliance analysis
    """

    def __init__(
        self,
        collection_name: str = "regulations",
        persist_directory: str = "./chroma_db",
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 512,
        chunk_overlap: int = 50
    ):
        """
        Initialize the RAG database.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist the database
            embedding_model: Sentence transformer model for embeddings
            chunk_size: Size of text chunks in tokens
            chunk_overlap: Overlap between chunks in tokens
        """
        self.collection_name = collection_name
        self.persist_directory = Path(persist_directory)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Initialize embeddings model
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize tokenizer for chunking
        self.tokenizer = tiktoken.get_encoding("cl100k_base")
        
        # Initialize ChromaDB
        self._initialize_chroma()
        
        logger.info(f"RAG database initialized with collection: {collection_name}")

    def _initialize_chroma(self) -> None:
        """Initialize ChromaDB client and collection."""
        try:
            # Ensure persist directory exists
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            
            # Initialize ChromaDB client
            self.chroma_client = chromadb.PersistentClient(
                path=str(self.persist_directory),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            try:
                self.collection = self.chroma_client.get_collection(
                    name=self.collection_name
                )
                logger.info(f"Loaded existing collection: {self.collection_name}")
            except Exception:
                self.collection = self.chroma_client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "Regulatory documents for compliance analysis"}
                )
                logger.info(f"Created new collection: {self.collection_name}")
                
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise

    def _chunk_text(self, text: str, document_id: str) -> List[DocumentChunk]:
        """
        Split text into overlapping chunks for better retrieval.
        
        Args:
            text: Text to chunk
            document_id: Unique identifier for the source document
            
        Returns:
            List of DocumentChunk objects
        """
        # Tokenize the text
        tokens = self.tokenizer.encode(text)
        chunks = []
        
        start_idx = 0
        chunk_index = 0
        
        while start_idx < len(tokens):
            # Calculate end index for this chunk
            end_idx = min(start_idx + self.chunk_size, len(tokens))
            
            # Extract chunk tokens and decode back to text
            chunk_tokens = tokens[start_idx:end_idx]
            chunk_text = self.tokenizer.decode(chunk_tokens)
            
            # Create chunk ID
            chunk_content_hash = hashlib.md5(chunk_text.encode()).hexdigest()
            chunk_id = f"{document_id}_chunk_{chunk_index}_{chunk_content_hash[:8]}"
            
            # Create DocumentChunk
            chunk = DocumentChunk(
                content=chunk_text,
                metadata={
                    "document_id": document_id,
                    "chunk_index": chunk_index,
                    "start_token": start_idx,
                    "end_token": end_idx,
                    "chunk_size": len(chunk_tokens)
                },
                chunk_id=chunk_id,
                document_id=document_id,
                chunk_index=chunk_index
            )
            
            chunks.append(chunk)
            chunk_index += 1
            
            # Move start index with overlap
            start_idx += self.chunk_size - self.chunk_overlap
            
            # Break if we've reached the end
            if end_idx >= len(tokens):
                break
        
        logger.debug(f"Created {len(chunks)} chunks for document {document_id}")
        return chunks

    async def add_document(
        self,
        file_content: bytes,
        filename: str,
        content_type: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add a document to the RAG database.
        
        Args:
            file_content: Binary content of the file
            filename: Name of the file
            content_type: MIME type of the file
            metadata: Additional metadata for the document
            
        Returns:
            Document ID of the added document
        """
        try:
            # Process the document to extract text
            text_content = await process_document(file_content, filename, content_type)
            
            # Create document ID
            content_hash = hashlib.md5(file_content).hexdigest()
            document_id = f"{Path(filename).stem}_{content_hash[:8]}"
            
            # Prepare document metadata
            doc_metadata = {
                "filename": filename,
                "content_type": content_type,
                "file_size": len(file_content),
                "document_id": document_id,
                **(metadata or {})
            }
            
            # Chunk the document
            chunks = self._chunk_text(text_content, document_id)
            
            # Prepare data for ChromaDB
            chunk_ids = [chunk.chunk_id for chunk in chunks]
            chunk_texts = [chunk.content for chunk in chunks]
            chunk_metadatas = [
                {**chunk.metadata, **doc_metadata} 
                for chunk in chunks
            ]
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(chunk_texts).tolist()
            
            # Add to ChromaDB
            self.collection.add(
                ids=chunk_ids,
                embeddings=embeddings,
                documents=chunk_texts,
                metadatas=chunk_metadatas
            )
            
            logger.info(f"Added document {document_id} with {len(chunks)} chunks")
            return document_id
            
        except Exception as e:
            logger.error(f"Failed to add document {filename}: {e}")
            raise

    async def add_regulation_text(
        self,
        regulation_text: str,
        regulation_name: str,
        jurisdiction: str,
        framework: Optional[RegulatoryFramework] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add regulatory text directly to the database.
        
        Args:
            regulation_text: Text content of the regulation
            regulation_name: Name of the regulation
            jurisdiction: Jurisdiction the regulation applies to
            framework: Optional regulatory framework information
            metadata: Additional metadata
            
        Returns:
            Document ID of the added regulation
        """
        try:
            # Create document ID
            content_hash = hashlib.md5(regulation_text.encode()).hexdigest()
            document_id = f"{regulation_name.replace(' ', '_')}_{content_hash[:8]}"
            
            # Prepare metadata
            doc_metadata = {
                "regulation_name": regulation_name,
                "jurisdiction": jurisdiction,
                "content_type": "text/plain",
                "document_type": "regulation",
                "document_id": document_id,
                **(metadata or {})
            }
            
            # Add framework metadata if provided
            if framework:
                doc_metadata.update({
                    "framework_id": framework.id,
                    "framework_name": framework.name,
                    "framework_full_name": framework.full_name,
                    "framework_category": framework.category
                })
            
            # Chunk the regulation text
            chunks = self._chunk_text(regulation_text, document_id)
            
            # Prepare data for ChromaDB
            chunk_ids = [chunk.chunk_id for chunk in chunks]
            chunk_texts = [chunk.content for chunk in chunks]
            chunk_metadatas = [
                {**chunk.metadata, **doc_metadata}
                for chunk in chunks
            ]
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(chunk_texts).tolist()
            
            # Add to ChromaDB
            self.collection.add(
                ids=chunk_ids,
                embeddings=embeddings,
                documents=chunk_texts,
                metadatas=chunk_metadatas
            )
            
            logger.info(f"Added regulation {regulation_name} with {len(chunks)} chunks")
            return document_id
            
        except Exception as e:
            logger.error(f"Failed to add regulation {regulation_name}: {e}")
            raise

    async def search(
        self,
        query: str,
        top_k: int = 5,
        jurisdiction_filter: Optional[str] = None,
        framework_filter: Optional[str] = None,
        include_metadata: bool = True
    ) -> List[RAGSearchResult]:
        """
        Search for relevant regulatory content.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            jurisdiction_filter: Filter by jurisdiction
            framework_filter: Filter by regulatory framework
            include_metadata: Whether to include metadata in results
            
        Returns:
            List of RAGSearchResult objects
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()[0]
            
            # Prepare filters
            where_clause = {}
            if jurisdiction_filter:
                where_clause["jurisdiction"] = jurisdiction_filter
            if framework_filter:
                where_clause["framework_name"] = framework_filter
            
            # Search in ChromaDB
            search_kwargs = {
                "query_embeddings": [query_embedding],
                "n_results": top_k,
                "include": ["documents", "distances"]
            }
            
            if include_metadata:
                search_kwargs["include"].append("metadatas")
            
            if where_clause:
                search_kwargs["where"] = where_clause
            
            results = self.collection.query(**search_kwargs)
            
            # Convert to RAGSearchResult objects
            search_results = []
            for i in range(len(results["documents"][0])):
                result = RAGSearchResult(
                    content=results["documents"][0][i],
                    score=1.0 - results["distances"][0][i],  # Convert distance to similarity
                    metadata=results["metadatas"][0][i] if include_metadata else {},
                    document_id=results["metadatas"][0][i].get("document_id", "") if include_metadata else "",
                    chunk_id=results["ids"][0][i]
                )
                search_results.append(result)
            
            logger.debug(f"Found {len(search_results)} results for query: {query}")
            return search_results
            
        except Exception as e:
            logger.error(f"Search failed for query '{query}': {e}")
            raise

    async def get_relevant_context(
        self,
        feature_description: str,
        jurisdiction: str,
        max_context_length: int = 4000
    ) -> str:
        """
        Get relevant regulatory context for a feature description.
        
        Args:
            feature_description: Description of the feature to analyze
            jurisdiction: Jurisdiction to focus on
            max_context_length: Maximum length of context in characters
            
        Returns:
            Concatenated relevant regulatory context
        """
        try:
            # Search for relevant regulations
            search_results = await self.search(
                query=feature_description,
                top_k=10,
                jurisdiction_filter=jurisdiction
            )
            
            # Build context string
            context_parts = []
            total_length = 0
            
            for result in search_results:
                content = result.content.strip()
                
                # Add source information
                source_info = f"\n[Source: {result.metadata.get('regulation_name', 'Unknown')}]\n"
                full_content = source_info + content + "\n"
                
                # Check if adding this content would exceed max length
                if total_length + len(full_content) > max_context_length:
                    break
                
                context_parts.append(full_content)
                total_length += len(full_content)
            
            context = "\n".join(context_parts)
            
            if not context:
                logger.warning(f"No relevant context found for jurisdiction: {jurisdiction}")
                return "No relevant regulatory context found for the specified jurisdiction."
            
            logger.info(f"Generated context of {len(context)} characters from {len(context_parts)} sources")
            return context
            
        except Exception as e:
            logger.error(f"Failed to get relevant context: {e}")
            return "Error retrieving regulatory context."

    async def list_documents(self) -> List[Dict[str, Any]]:
        """
        List all documents in the database.
        
        Returns:
            List of document metadata
        """
        try:
            # Get all documents with metadata
            results = self.collection.get(include=["metadatas"])
            
            # Group by document_id to avoid duplicates
            documents = {}
            for metadata in results["metadatas"]:
                doc_id = metadata.get("document_id")
                if doc_id and doc_id not in documents:
                    documents[doc_id] = {
                        "document_id": doc_id,
                        "filename": metadata.get("filename", "Unknown"),
                        "regulation_name": metadata.get("regulation_name"),
                        "jurisdiction": metadata.get("jurisdiction"),
                        "framework_name": metadata.get("framework_name"),
                        "content_type": metadata.get("content_type"),
                        "document_type": metadata.get("document_type", "unknown")
                    }
            
            return list(documents.values())
            
        except Exception as e:
            logger.error(f"Failed to list documents: {e}")
            return []

    async def delete_document(self, document_id: str) -> bool:
        """
        Delete a document and all its chunks from the database.
        
        Args:
            document_id: ID of the document to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Find all chunks for this document
            results = self.collection.get(
                where={"document_id": document_id},
                include=["metadatas"]
            )
            
            chunk_ids = results["ids"]
            
            if chunk_ids:
                # Delete all chunks
                self.collection.delete(ids=chunk_ids)
                logger.info(f"Deleted document {document_id} with {len(chunk_ids)} chunks")
                return True
            else:
                logger.warning(f"Document {document_id} not found")
                return False
                
        except Exception as e:
            logger.error(f"Failed to delete document {document_id}: {e}")
            return False

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the RAG database.
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            collection_count = self.collection.count()
            
            # Get documents synchronously to avoid event loop issues
            try:
                results = self.collection.get(include=["metadatas"])
                documents = {}
                for metadata in results["metadatas"]:
                    doc_id = metadata.get("document_id")
                    if doc_id and doc_id not in documents:
                        documents[doc_id] = {
                            "document_id": doc_id,
                            "filename": metadata.get("filename", "Unknown"),
                            "regulation_name": metadata.get("regulation_name"),
                            "jurisdiction": metadata.get("jurisdiction"),
                            "framework_name": metadata.get("framework_name"),
                            "content_type": metadata.get("content_type"),
                            "document_type": metadata.get("document_type", "unknown")
                        }
                documents_list = list(documents.values())
            except Exception:
                documents_list = []
            
            # Count by jurisdiction
            jurisdiction_counts = {}
            framework_counts = {}
            
            for doc in documents_list:
                jurisdiction = doc.get("jurisdiction")
                if jurisdiction:
                    jurisdiction_counts[jurisdiction] = jurisdiction_counts.get(jurisdiction, 0) + 1
                
                framework = doc.get("framework_name")
                if framework:
                    framework_counts[framework] = framework_counts.get(framework, 0) + 1
            
            return {
                "total_chunks": collection_count,
                "total_documents": len(documents_list),
                "jurisdictions": jurisdiction_counts,
                "frameworks": framework_counts,
                "collection_name": self.collection_name,
                "persist_directory": str(self.persist_directory)
            }
            
        except Exception as e:
            logger.error(f"Failed to get collection stats: {e}")
            return {}

    async def reset_database(self) -> bool:
        """
        Reset the entire database (delete all data).
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Delete the collection
            self.chroma_client.delete_collection(name=self.collection_name)
            
            # Recreate the collection
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "Regulatory documents for compliance analysis"}
            )
            
            logger.info("RAG database reset successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to reset database: {e}")
            return False


# Global instance
_rag_db_instance: Optional[RegulationRAGDatabase] = None


def get_rag_database() -> RegulationRAGDatabase:
    """
    Get the global RAG database instance.
    
    Returns:
        RegulationRAGDatabase instance
    """
    global _rag_db_instance
    
    if _rag_db_instance is None:
        # Get configuration from environment variables
        persist_dir = os.getenv("RAG_PERSIST_DIR", "./chroma_db")
        collection_name = os.getenv("RAG_COLLECTION_NAME", "regulations")
        embedding_model = os.getenv("RAG_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        
        _rag_db_instance = RegulationRAGDatabase(
            collection_name=collection_name,
            persist_directory=persist_dir,
            embedding_model=embedding_model
        )
    
    return _rag_db_instance


# Utility functions for common operations
async def index_regulations_from_directory(
    directory_path: str = REGULATIONS_DIRECTORY,
    jurisdiction: str = "unknown",
    rag_db: Optional[RegulationRAGDatabase] = None
) -> List[str]:
    """
    Index all regulation files from a directory.
    
    Args:
        directory_path: Path to directory containing regulation files
        jurisdiction: Jurisdiction for the regulations
        rag_db: RAG database instance (uses global if None)
        
    Returns:
        List of document IDs that were added
    """
    if rag_db is None:
        rag_db = get_rag_database()
    
    directory = Path(directory_path)
    if not directory.exists():
        raise ValueError(f"Directory does not exist: {directory_path}")
    
    document_ids = []
    supported_extensions = {".pdf", ".docx", ".doc", ".txt", ".md"}
    
    for file_path in directory.rglob("*"):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            try:
                logger.info(f"Processing regulation file: {file_path.name}")
                
                # Read file content
                with open(file_path, "rb") as f:
                    file_content = f.read()
                
                # Determine content type
                content_type_map = {
                    ".pdf": "application/pdf",
                    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    ".doc": "application/msword",
                    ".txt": "text/plain",
                    ".md": "text/markdown"
                }
                content_type = content_type_map.get(file_path.suffix.lower(), "text/plain")
                
                # Extract text content from file
                text_content = await process_document(
                    file_content,
                    file_path.name,
                    content_type
                )
                
                # Extract intelligent metadata from content
                extracted_metadata = extract_regulation_metadata(text_content, file_path.name)
                
                # Use extracted jurisdiction if it's more specific than the provided one
                final_jurisdiction = extracted_metadata["jurisdiction"] if extracted_metadata["jurisdiction"] != "unknown" else jurisdiction
                
                # Create an intelligent framework for the regulation
                regulation_name = file_path.stem.replace("_", " ").replace("-", " ").title()
                framework = RegulatoryFramework(
                    id=file_path.stem.lower(),
                    name=regulation_name,
                    full_name=regulation_name,
                    jurisdiction=final_jurisdiction,
                    description=f"Regulation from {file_path.name} - {extracted_metadata['category']}",
                    category=extracted_metadata["category"],
                    active=True
                )
                
                # Combine extracted metadata with file metadata (convert lists to strings for ChromaDB)
                full_metadata = {
                    "jurisdiction": extracted_metadata["jurisdiction"],
                    "category": extracted_metadata["category"],
                    "scope": extracted_metadata["scope"],
                    "enforcement_level": extracted_metadata["enforcement_level"],
                    "target_entities": ", ".join(extracted_metadata["target_entities"]),
                    "key_concepts": ", ".join(extracted_metadata["key_concepts"]),
                    "file_path": str(file_path),
                    "document_type": "regulation",
                    "source": "directory_scan",
                    "file_size": len(file_content),
                    "file_type": content_type
                }
                
                # Add as regulation text
                doc_id = await rag_db.add_regulation_text(
                    regulation_text=text_content,
                    regulation_name=regulation_name,
                    jurisdiction=final_jurisdiction,
                    framework=framework,
                    metadata=full_metadata
                )
                
                document_ids.append(doc_id)
                logger.info(f"Successfully indexed: {file_path.name} -> {doc_id} | Jurisdiction: {final_jurisdiction} | Category: {extracted_metadata['category']} | Concepts: {', '.join(extracted_metadata['key_concepts'][:3])}")
                
            except Exception as e:
                logger.error(f"Failed to index file {file_path}: {e}")
                continue
    
    return document_ids

def extract_regulation_metadata(regulation_text: str, filename: str) -> dict:
    """
    Extract metadata from regulation content based on text analysis.
    
    Args:
        regulation_text: The full text content of the regulation
        filename: The filename for additional context
        
    Returns:
        Dictionary with extracted metadata including jurisdiction, category, etc.
    """
    text_lower = regulation_text.lower()
    
    # Default values
    metadata = {
        "jurisdiction": "unknown",
        "category": "General Regulation",
        "scope": "unknown",
        "enforcement_level": "unknown",
        "target_entities": [],
        "key_concepts": []
    }
    
    # Jurisdiction detection
    if any(term in text_lower for term in ["california", "ca ", "state of california"]):
        metadata["jurisdiction"] = "US-CA"
    elif any(term in text_lower for term in ["european union", "eu ", "celex", "regulation (eu)"]):
        metadata["jurisdiction"] = "EU"
    elif any(term in text_lower for term in ["united states", "us code", "federal", "congress"]):
        metadata["jurisdiction"] = "US"
    elif any(term in text_lower for term in ["florida", "fl ", "state of florida"]):
        metadata["jurisdiction"] = "US-FL"
    
    # Category detection
    if any(term in text_lower for term in ["privacy", "data protection", "personal data", "personal information"]):
        metadata["category"] = "Data Protection"
    elif any(term in text_lower for term in ["children", "minor", "child", "under 13", "under 16", "under 18"]):
        metadata["category"] = "Children's Privacy"
    elif any(term in text_lower for term in ["social media", "platform", "online service"]):
        metadata["category"] = "Social Media Regulation"
    elif any(term in text_lower for term in ["artificial intelligence", "ai ", "machine learning", "algorithm"]):
        metadata["category"] = "AI/Algorithm Regulation"
    elif any(term in text_lower for term in ["cybersecurity", "security breach", "data breach"]):
        metadata["category"] = "Cybersecurity"
    
    # Scope detection
    if any(term in text_lower for term in ["business", "commercial", "enterprise", "company"]):
        metadata["scope"] = "Commercial"
    elif any(term in text_lower for term in ["government", "public", "federal agency", "state agency"]):
        metadata["scope"] = "Government"
    else:
        metadata["scope"] = "General"
    
    # Enforcement level
    if any(term in text_lower for term in ["fine", "penalty", "civil action", "criminal", "imprisonment"]):
        metadata["enforcement_level"] = "High"
    elif any(term in text_lower for term in ["violation", "compliance", "must", "shall", "required"]):
        metadata["enforcement_level"] = "Medium"
    else:
        metadata["enforcement_level"] = "Low"
    
    # Target entities
    if any(term in text_lower for term in ["operator", "service provider", "platform operator"]):
        metadata["target_entities"].append("Platform Operators")
    if any(term in text_lower for term in ["business", "commercial entity", "company"]):
        metadata["target_entities"].append("Businesses")
    if any(term in text_lower for term in ["data controller", "controller"]):
        metadata["target_entities"].append("Data Controllers")
    if any(term in text_lower for term in ["website", "online service", "mobile application"]):
        metadata["target_entities"].append("Digital Services")
    
    # Key concepts
    concepts = []
    if "consent" in text_lower:
        concepts.append("Consent")
    if any(term in text_lower for term in ["data subject rights", "user rights", "consumer rights"]):
        concepts.append("User Rights")
    if "age verification" in text_lower:
        concepts.append("Age Verification")
    if any(term in text_lower for term in ["data minimization", "data limitation"]):
        concepts.append("Data Minimization")
    if any(term in text_lower for term in ["transparency", "disclosure", "notice"]):
        concepts.append("Transparency")
    if "algorithmic" in text_lower or "algorithm" in text_lower:
        concepts.append("Algorithmic Governance")
    
    metadata["key_concepts"] = concepts
    
    return metadata


async def index_preset_regulations(
    rag_db: Optional[RegulationRAGDatabase] = None
) -> List[str]:
    """
    Index the preset regulations with intelligent metadata extraction.
    """
    if rag_db is None:
        rag_db = get_rag_database()
    
    directory = Path(REGULATIONS_DIRECTORY)

    document_ids = []

    # index SB976
    sb976_file = directory / "SB976.pdf"
    if sb976_file.exists():
        try:
            with open(sb976_file, "rb") as f:
                sb976_content_bytes = f.read()
            
            # Extract text from PDF
            sb976_content = await process_document(
                sb976_content_bytes,
                "SB976.pdf",
                "application/pdf"
            )
            
            # Extract intelligent metadata from content
            extracted_metadata = extract_regulation_metadata(sb976_content, "SB976.pdf")
            
            sb976_framework = RegulatoryFramework(
                id="sb976",
                name="SB976",
                full_name="California Senate Bill 976 - Protecting Our Kids from Social Media Addiction Act",
                jurisdiction=extracted_metadata["jurisdiction"],
                description="California legislation addressing social media addiction among minors",
                category=extracted_metadata["category"],
                active=True
            )
            
            # Combine extracted metadata with document type (convert lists to strings for ChromaDB)
            full_metadata = {
                "jurisdiction": extracted_metadata["jurisdiction"],
                "category": extracted_metadata["category"],
                "scope": extracted_metadata["scope"],
                "enforcement_level": extracted_metadata["enforcement_level"],
                "target_entities": ", ".join(extracted_metadata["target_entities"]),
                "key_concepts": ", ".join(extracted_metadata["key_concepts"]),
                "document_type": "regulation",
                "regulation_type": "state_legislation",
                "effective_date": "2027-01-01",
                "source": "California Legislature"
            }
            
            doc_id = await rag_db.add_regulation_text(
                regulation_text=sb976_content,
                regulation_name="SB976 - Protecting Our Kids from Social Media Addiction Act",
                jurisdiction=extracted_metadata["jurisdiction"],
                framework=sb976_framework,
                metadata=full_metadata)

            document_ids.append(doc_id)
            logger.info(f"Indexed SB976 with document ID: {doc_id} | Jurisdiction: {extracted_metadata['jurisdiction']} | Category: {extracted_metadata['category']}")
        except Exception as e:
            logger.error(f"Failed to index SB976: {e}")

    # index US Code 2258A
    us_code_2258a_file = directory / "18_US_Code_2258A.pdf"
    if us_code_2258a_file.exists():
        try:
            with open(us_code_2258a_file, "rb") as f:
                us_code_2258a_content_bytes = f.read()
            
            # Extract text from PDF
            us_code_2258a_content = await process_document(
                us_code_2258a_content_bytes,
                "18_US_Code_2258A.pdf",
                "application/pdf"
            )
            
            # Extract intelligent metadata from content
            extracted_metadata = extract_regulation_metadata(us_code_2258a_content, "18_US_Code_2258A.pdf")
            
            us_code_2258a_framework = RegulatoryFramework(
                id="us_code_2258a",
                name="18 USC 2258A",
                full_name="18 U.S. Code § 2258A - Reporting requirements of providers",
                jurisdiction=extracted_metadata["jurisdiction"],
                description="Federal law requiring electronic communication service providers to report child exploitation",
                category=extracted_metadata["category"],
                active=True
            )
            
            # Combine extracted metadata with document type (convert lists to strings for ChromaDB)
            full_metadata = {
                "jurisdiction": extracted_metadata["jurisdiction"],
                "category": extracted_metadata["category"],
                "scope": extracted_metadata["scope"],
                "enforcement_level": extracted_metadata["enforcement_level"],
                "target_entities": ", ".join(extracted_metadata["target_entities"]),
                "key_concepts": ", ".join(extracted_metadata["key_concepts"]),
                "document_type": "regulation",
                "regulation_type": "federal_code",
                "chapter": "18 USC Chapter 110",
                "source": "US Congress"
            }
            
            doc_id = await rag_db.add_regulation_text(
                regulation_text=us_code_2258a_content,
                regulation_name="18 USC 2258A - Reporting requirements of providers",
                jurisdiction=extracted_metadata["jurisdiction"],
                framework=us_code_2258a_framework,
                metadata=full_metadata)
                
            document_ids.append(doc_id)
            logger.info(f"Indexed US Code 2258A with document ID: {doc_id} | Jurisdiction: {extracted_metadata['jurisdiction']} | Category: {extracted_metadata['category']}")
        except Exception as e:
            logger.error(f"Failed to index US Code 2258A: {e}")

    # index CELEX 32022R2065
    celex_32022r2065_file = directory / "CELEX_32022R2065_EN_TXT.pdf"
    if celex_32022r2065_file.exists():
        try:
            with open(celex_32022r2065_file, "rb") as f:
                celex_32022r2065_content_bytes = f.read()
            
            # Extract text from PDF
            celex_32022r2065_content = await process_document(
                celex_32022r2065_content_bytes,
                "CELEX_32022R2065_EN_TXT.pdf",
                "application/pdf"
            )
            
            # Extract intelligent metadata from content
            extracted_metadata = extract_regulation_metadata(celex_32022r2065_content, "CELEX_32022R2065_EN_TXT.pdf")
                
            celex_32022r2065_framework = RegulatoryFramework(
                id="celex_32022r2065",
                name="DSA",
                full_name="Regulation (EU) 2022/2065 - Digital Services Act",
                jurisdiction=extracted_metadata["jurisdiction"],
                description="EU regulation on digital services, platform transparency, and content moderation",
                category=extracted_metadata["category"],
                active=True
            )
            
            # Combine extracted metadata with document type (convert lists to strings for ChromaDB)
            full_metadata = {
                "jurisdiction": extracted_metadata["jurisdiction"],
                "category": extracted_metadata["category"],
                "scope": extracted_metadata["scope"],
                "enforcement_level": extracted_metadata["enforcement_level"],
                "target_entities": ", ".join(extracted_metadata["target_entities"]),
                "key_concepts": ", ".join(extracted_metadata["key_concepts"]),
                "document_type": "regulation",
                "regulation_type": "eu_regulation",
                "celex_number": "32022R2065",
                "effective_date": "2024-02-17",
                "source": "European Union"
            }
                
            doc_id = await rag_db.add_regulation_text(
                regulation_text=celex_32022r2065_content,
                regulation_name="Digital Services Act (EU 2022/2065)",
                jurisdiction=extracted_metadata["jurisdiction"],
                framework=celex_32022r2065_framework,
                metadata=full_metadata)
                
            document_ids.append(doc_id)
            logger.info(f"Indexed CELEX 32022R2065 with document ID: {doc_id} | Jurisdiction: {extracted_metadata['jurisdiction']} | Category: {extracted_metadata['category']}")
        except Exception as e:
            logger.error(f"Failed to index CELEX 32022R2065: {e}")

    # Index CS-CS-HB_3 
    cs_cs_hb_3_file = directory / "CS-CS-HB_3.pdf"
    if cs_cs_hb_3_file.exists():
        try:
            with open(cs_cs_hb_3_file, "rb") as f:
                cs_cs_hb_3_content_bytes = f.read()
            
            # Extract text from PDF
            cs_cs_hb_3_content = await process_document(
                cs_cs_hb_3_content_bytes,
                "CS-CS-HB_3.pdf",
                "application/pdf"
            )
            
            # Extract intelligent metadata from content
            extracted_metadata = extract_regulation_metadata(cs_cs_hb_3_content, "CS-CS-HB_3.pdf")
                
            cs_cs_hb_3_framework = RegulatoryFramework(
                id="cs_cs_hb_3",
                name="Florida HB 3",
                full_name="Florida House Bill 3 - Online Safety for Minors",
                jurisdiction=extracted_metadata["jurisdiction"],
                description="Florida legislation protecting minors from harmful online content and social media platforms",
                category=extracted_metadata["category"],
                active=True
            )
            
            # Combine extracted metadata with document type (convert lists to strings for ChromaDB)
            full_metadata = {
                "jurisdiction": extracted_metadata["jurisdiction"],
                "category": extracted_metadata["category"],
                "scope": extracted_metadata["scope"],
                "enforcement_level": extracted_metadata["enforcement_level"],
                "target_entities": ", ".join(extracted_metadata["target_entities"]),
                "key_concepts": ", ".join(extracted_metadata["key_concepts"]),
                "document_type": "regulation",
                "regulation_type": "state_legislation",
                "bill_number": "HB 3",
                "source": "Florida Legislature"
            }
            
            doc_id = await rag_db.add_regulation_text(
                regulation_text=cs_cs_hb_3_content,
                regulation_name="Florida HB 3 - Online Safety for Minors",
                jurisdiction=extracted_metadata["jurisdiction"],
                framework=cs_cs_hb_3_framework,
                metadata=full_metadata)
                
            document_ids.append(doc_id)
            logger.info(f"Indexed CS-CS-HB_3 with document ID: {doc_id} | Jurisdiction: {extracted_metadata['jurisdiction']} | Category: {extracted_metadata['category']}")
        except Exception as e:
            logger.error(f"Failed to index CS-CS-HB_3: {e}")
    
    return document_ids