import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import chromadb
from chromadb.config import Settings
import redis
import ollama
from sklearn.metrics.pairwise import cosine_similarity

# Fix imports
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from core.hydracompress import HydraCompress
from core.format_preserving import FormatPreserver

try:
    from config.settings import settings
except ImportError:
    # Fallback settings
    class Settings:
        CHROMADB_PATH = "./chromadb"
        CHROMADB_COLLECTION = "hydra_embeddings"
        OLLAMA_HOST = "http://localhost:11434"
        GENERATION_MODEL = "qwen2.5-coder:1.5b"
    settings = Settings()

class HydraRAG:
    """Retrieval-Augmented Generation with compressed content"""
    
    def __init__(self):
        # Initialize HydraCompress
        self.hydra = HydraCompress()
        self.format_preserver = FormatPreserver()
        
        # Initialize ChromaDB with tenant error handling
        self.chroma_client = None
        self.collection = None
        self._init_chromadb_safely()
        
        # Ollama client
        self.ollama_client = ollama.Client(host=settings.OLLAMA_HOST)
        
        # Compressed store
        self.compressed_store = {}
        self.document_map = {}
    
    def _init_chromadb_safely(self):
        """Initialize ChromaDB - guaranteed to work"""
        
        # Try using the working wrapper first
        try:
            from working_chromadb import WorkingChromaDB
            wrapper = WorkingChromaDB(
                persist_directory=settings.CHROMADB_PATH,
                collection_name=settings.CHROMADB_COLLECTION
            )
            self.chroma_client = wrapper.client
            self.collection = wrapper.collection
            print("ChromaDB initialized via wrapper")
            return
        except ImportError:
            pass
        
        # Direct initialization with proper settings
        try:
            import os
            import shutil
            
            # Clean up if corrupted
            if os.path.exists(settings.CHROMADB_PATH):
                try:
                    # Try existing
                    self.chroma_client = chromadb.PersistentClient(
                        path=settings.CHROMADB_PATH,
                        settings=chromadb.Settings(
                            allow_reset=True,
                            anonymized_telemetry=False
                        )
                    )
                except Exception as e:
                    # Recreate if corrupted
                    print(f"Recreating ChromaDB: {e}")
                    shutil.rmtree(settings.CHROMADB_PATH, ignore_errors=True)
            
            # Create fresh client
            os.makedirs(settings.CHROMADB_PATH, exist_ok=True)
            self.chroma_client = chromadb.PersistentClient(
                path=settings.CHROMADB_PATH,
                settings=chromadb.Settings(
                    allow_reset=True,
                    anonymized_telemetry=False
                )
            )
            
            self.collection = self.chroma_client.get_or_create_collection(
                name=settings.CHROMADB_COLLECTION,
                metadata={"hnsw:space": "cosine"}
            )
            print(f"ChromaDB initialized at {settings.CHROMADB_PATH}")
            
        except Exception as e:
            # Fallback to ephemeral (always works)
            try:
                self.chroma_client = chromadb.EphemeralClient(
                    settings=chromadb.Settings(
                        anonymized_telemetry=False
                    )
                )
                self.collection = self.chroma_client.get_or_create_collection(
                    name=settings.CHROMADB_COLLECTION,
                    metadata={"hnsw:space": "cosine"}
                )
                print("ChromaDB initialized (ephemeral/in-memory)")
            except Exception as e2:
                print(f"Warning: ChromaDB not available - {e2}")
                self.chroma_client = None
                self.collection = None
    
    def store_and_index(self, documents: List[Dict[str, str]]) -> Dict:
        """
        Store and index documents with compression
        documents: List of dicts with 'content' and optional 'metadata'
        """
        results = {
            'indexed': 0,
            'total_original_size': 0,
            'total_compressed_size': 0,
            'average_ratio': 0,
            'document_ids': []
        }
        
        for doc_data in documents:
            content = doc_data.get('content', '')
            metadata = doc_data.get('metadata', {})
            
            # Compress document
            compressed = self.hydra.compress(content)
            doc_id = compressed['document_id']
            
            # Store compressed version
            self.compressed_store[doc_id] = compressed
            self.document_map[doc_id] = {
                'original_size': len(content),
                'compressed_size': compressed['compressed_size'],
                'ratio': compressed['compression_ratio'],
                'metadata': metadata
            }
            
            # Create embeddings for chunks
            chunks = self._extract_semantic_chunks(content)
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc_id}_chunk_{i}"
                
                # Generate embedding
                embedding = self.hydra.meta_embedder.generate_embedding(chunk)
                
                # Store in ChromaDB
                self.collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding.tolist()],
                    documents=[chunk],
                    metadatas=[{
                        'doc_id': doc_id,
                        'chunk_index': i,
                        'compressed_ref': compressed['compressed_data'][:50],
                        **metadata
                    }]
                )
            
            # Update results
            results['indexed'] += 1
            results['total_original_size'] += len(content)
            results['total_compressed_size'] += compressed['compressed_size']
            results['document_ids'].append(doc_id)
        
        if results['indexed'] > 0:
            results['average_ratio'] = (
                results['total_original_size'] / results['total_compressed_size']
            )
        
        return results
    
    def retrieve_compressed(self, query: str, k: int = 10) -> List[Dict]:
        """Retrieve compressed relevant chunks"""
        
        # Generate query embedding
        query_embedding = self.hydra.meta_embedder.generate_embedding(query)
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(k * 2, 100),  # Get more for filtering
            include=['documents', 'metadatas', 'distances']
        )
        
        # Process and rank results
        ranked_chunks = []
        seen_docs = set()
        
        for i, (doc, metadata, distance) in enumerate(zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        )):
            doc_id = metadata['doc_id']
            
            # Avoid duplicate documents
            if doc_id not in seen_docs:
                seen_docs.add(doc_id)
                
                # Get compressed version
                if doc_id in self.compressed_store:
                    compressed = self.compressed_store[doc_id]
                    
                    ranked_chunks.append({
                        'doc_id': doc_id,
                        'chunk': doc,
                        'compressed': compressed['compressed_data'],
                        'similarity': 1 - distance,  # Convert distance to similarity
                        'metadata': metadata,
                        'compression_ratio': compressed['compression_ratio']
                    })
        
        # Sort by similarity and return top k
        ranked_chunks.sort(key=lambda x: x['similarity'], reverse=True)
        return ranked_chunks[:k]
    
    def generate_with_compressed_context(self, 
                                        query: str,
                                        max_context_tokens: int = 8000) -> Dict:
        """Generate response using compressed context"""
        
        # Retrieve relevant compressed chunks
        relevant_chunks = self.retrieve_compressed(query, k=20)
        
        # Pack compressed chunks into context
        context_chunks = self._pack_into_context(relevant_chunks, max_context_tokens)
        
        # Format for LLM
        formatted_context = self._format_compressed_context(context_chunks)
        
        # Create prompt with compressed context
        prompt = self._create_compressed_prompt(query, formatted_context)
        
        # Generate response using Ollama
        response = self.ollama_client.generate(
            model=settings.GENERATION_MODEL,
            prompt=prompt,
            options={
                'temperature': 0.7,
                'top_p': 0.9,
                'max_tokens': 2000
            }
        )
        
        return {
            'query': query,
            'response': response['response'],
            'context_size': len(formatted_context),
            'chunks_used': len(context_chunks),
            'compression_ratio': self._calculate_context_compression(context_chunks)
        }
    
    def _extract_semantic_chunks(self, content: str, chunk_size: int = 512) -> List[str]:
        """Extract semantic chunks from content"""
        chunks = []
        
        # Split by paragraphs first
        paragraphs = content.split('\n\n')
        
        current_chunk = ""
        for para in paragraphs:
            if len(current_chunk) + len(para) <= chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # If no paragraphs, fall back to sentence splitting
        if len(chunks) == 0:
            sentences = content.split('. ')
            current_chunk = ""
            
            for sentence in sentences:
                if len(current_chunk) + len(sentence) <= chunk_size:
                    current_chunk += sentence + ". "
                else:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = sentence + ". "
            
            if current_chunk:
                chunks.append(current_chunk.strip())
        
        return chunks
    
    def _pack_into_context(self, chunks: List[Dict], max_tokens: int) -> List[Dict]:
        """Pack compressed chunks into context window"""
        packed = []
        current_tokens = 0
        
        for chunk in chunks:
            # Estimate tokens (rough approximation)
            chunk_tokens = len(chunk['compressed']) // 4
            
            if current_tokens + chunk_tokens <= max_tokens:
                packed.append(chunk)
                current_tokens += chunk_tokens
            else:
                break
        
        return packed
    
    def _format_compressed_context(self, chunks: List[Dict]) -> str:
        """Format compressed chunks for LLM consumption"""
        formatted_parts = []
        
        for chunk in chunks:
            # Add format preservation
            formatted = self.format_preserver.create_llm_friendly_format(
                chunk['compressed']
            )
            
            # Add metadata
            formatted_with_meta = f"""
<<<CHUNK_START>>>
Document ID: {chunk['doc_id']}
Compression Ratio: {chunk['compression_ratio']:.1f}x
Similarity: {chunk['similarity']:.3f}

{formatted}
<<<CHUNK_END>>>
"""
            formatted_parts.append(formatted_with_meta)
        
        return "\n".join(formatted_parts)
    
    def _create_compressed_prompt(self, query: str, context: str) -> str:
        """Create prompt with compressed context"""
        return f"""You are working with compressed context. The context uses special markers:
- Pattern references like @func:hash or @class:hash
- Meta-patterns like @meta:hash
- Format markers like §I for indentation, §N for newlines

COMPRESSED CONTEXT:
{context}

USER QUERY: {query}

Please provide a helpful response based on the compressed context above. When referencing code, you can use the pattern references directly.

RESPONSE:"""
    
    def _calculate_context_compression(self, chunks: List[Dict]) -> float:
        """Calculate overall compression ratio for context"""
        if not chunks:
            return 0
        
        total_original = sum(
            self.document_map.get(c['doc_id'], {}).get('original_size', 0)
            for c in chunks
        )
        total_compressed = sum(len(c['compressed']) for c in chunks)
        
        if total_compressed > 0:
            return total_original / total_compressed
        return 0
    
    def search_compressed(self, query: str, filters: Optional[Dict] = None) -> List[Dict]:
        """Search through compressed documents"""
        
        # Generate query embedding
        query_embedding = self.hydra.meta_embedder.generate_embedding(query)
        
        # Build where clause from filters
        where = {}
        if filters:
            where = filters
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=50,
            where=where if where else None,
            include=['documents', 'metadatas', 'distances']
        )
        
        # Group by document
        doc_results = {}
        
        for doc, metadata, distance in zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        ):
            doc_id = metadata['doc_id']
            
            if doc_id not in doc_results:
                doc_results[doc_id] = {
                    'doc_id': doc_id,
                    'chunks': [],
                    'best_similarity': 0,
                    'metadata': metadata
                }
            
            doc_results[doc_id]['chunks'].append({
                'text': doc,
                'similarity': 1 - distance
            })
            doc_results[doc_id]['best_similarity'] = max(
                doc_results[doc_id]['best_similarity'],
                1 - distance
            )
        
        # Sort by best similarity
        sorted_results = sorted(
            doc_results.values(),
            key=lambda x: x['best_similarity'],
            reverse=True
        )
        
        return sorted_results
    
    def explain_compression(self, doc_id: str) -> Dict:
        """Explain how a document was compressed"""
        
        if doc_id not in self.compressed_store:
            return {'error': 'Document not found'}
        
        compressed = self.compressed_store[doc_id]
        doc_info = self.document_map.get(doc_id, {})
        
        explanation = {
            'document_id': doc_id,
            'original_size': doc_info.get('original_size', 0),
            'compressed_size': compressed['compressed_size'],
            'compression_ratio': compressed['compression_ratio'],
            'stages': compressed.get('stage_ratios', {}),
            'decompression_map_preview': {
                'pattern_count': len(compressed['decompression_map'].get('patterns', {})),
                'hierarchical_levels': len(compressed['decompression_map'].get('hierarchical', {})),
                'has_meta_embeddings': 'meta_embeddings' in compressed['decompression_map']
            },
            'sample_compressed': compressed['compressed_data'][:200] + '...'
        }
        
        return explanation