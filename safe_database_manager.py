#!/usr/bin/env python3
"""
Safe Database Manager - Handles ChromaDB tenant issues
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

class SafeDatabaseManager:
    """Database manager that handles ChromaDB initialization safely"""
    
    def __init__(self):
        self.chroma_client = None
        self.use_chromadb = False
        self._init_chromadb_safely()
    
    def _init_chromadb_safely(self):
        """Initialize ChromaDB with fallback options"""
        
        try:
            import chromadb
            
            # Try in-memory first (always works)
            try:
                self.chroma_client = chromadb.Client()
                self.use_chromadb = True
                logger.info("ChromaDB initialized (in-memory)")
                return
            except:
                pass
            
            # Try persistent with new API
            try:
                self.chroma_client = chromadb.PersistentClient(
                    path="./chromadb_data"
                )
                self.use_chromadb = True
                logger.info("ChromaDB initialized (persistent)")
                return
            except:
                pass
            
            # Try with explicit settings
            try:
                from chromadb.config import Settings
                self.chroma_client = chromadb.Client(Settings(
                    chroma_db_impl="duckdb+parquet",
                    persist_directory="./chromadb_data"
                ))
                self.use_chromadb = True
                logger.info("ChromaDB initialized (legacy)")
                return
            except:
                pass
                
        except ImportError:
            logger.warning("ChromaDB not available")
        
        # Fallback: No ChromaDB
        self.use_chromadb = False
        logger.warning("ChromaDB disabled - using fallback storage")
    
    def get_or_create_collection(self, name: str):
        """Get or create a collection safely"""
        if not self.use_chromadb or not self.chroma_client:
            return None
        
        try:
            return self.chroma_client.get_or_create_collection(name)
        except Exception as e:
            logger.error(f"Collection creation failed: {e}")
            return None
    
    def store_embedding(self, collection_name: str, 
                       embedding: list, 
                       document: str,
                       metadata: dict = None):
        """Store an embedding safely"""
        if not self.use_chromadb:
            # Fallback storage (could use SQLite, files, etc.)
            return self._store_embedding_fallback(
                collection_name, embedding, document, metadata
            )
        
        try:
            collection = self.get_or_create_collection(collection_name)
            if collection:
                collection.add(
                    embeddings=[embedding],
                    documents=[document],
                    metadatas=[metadata] if metadata else None,
                    ids=[metadata.get('id', 'doc_1')] if metadata else ['doc_1']
                )
                return True
        except Exception as e:
            logger.error(f"Embedding storage failed: {e}")
            return False
    
    def _store_embedding_fallback(self, collection_name, embedding, 
                                  document, metadata):
        """Fallback storage when ChromaDB not available"""
        # Simple file-based storage
        import json
        from pathlib import Path
        
        storage_dir = Path("./embeddings_fallback")
        storage_dir.mkdir(exist_ok=True)
        
        file_path = storage_dir / f"{collection_name}.jsonl"
        
        with open(file_path, 'a') as f:
            json.dump({
                'embedding': embedding[:10],  # Store first 10 dims only
                'document': document[:1000],  # First 1000 chars
                'metadata': metadata
            }, f)
            f.write('\n')
        
        return True


# Usage example
if __name__ == "__main__":
    manager = SafeDatabaseManager()
    
    if manager.use_chromadb:
        print("✅ ChromaDB is working")
    else:
        print("⚠️ Using fallback storage")
    
    # Test storage
    success = manager.store_embedding(
        collection_name="test",
        embedding=[0.1] * 384,
        document="Test document",
        metadata={"id": "test_1"}
    )
    
    print(f"Storage test: {'✅ Success' if success else '❌ Failed'}")
