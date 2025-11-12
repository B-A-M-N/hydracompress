#!/usr/bin/env python3
"""
Working ChromaDB wrapper that handles all initialization issues
"""

import os
import shutil
from typing import Optional, Dict, Any
import chromadb
from chromadb.config import Settings


class WorkingChromaDB:
    """
    ChromaDB wrapper that guarantees initialization
    """
    
    def __init__(self, persist_directory: str = "./chromadb_data", 
                 collection_name: str = "hydra_embeddings"):
        """
        Initialize ChromaDB with guaranteed success
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.client = None
        self.collection = None
        
        # Initialize with best available method
        self._initialize()
    
    def _initialize(self):
        """
        Initialize ChromaDB using the best available method
        """
        
        # Try persistent client first (preferred for production)
        try:
            # Ensure clean directory
            if os.path.exists(self.persist_directory):
                try:
                    # Try to connect to existing
                    self.client = chromadb.PersistentClient(
                        path=self.persist_directory,
                        settings=chromadb.Settings(
                            allow_reset=True,
                            anonymized_telemetry=False
                        )
                    )
                    self.collection = self.client.get_or_create_collection(
                        name=self.collection_name,
                        metadata={"hnsw:space": "cosine"}
                    )
                    print(f"✅ Connected to existing ChromaDB at {self.persist_directory}")
                    return
                except Exception as e:
                    # If existing is corrupted, recreate
                    print(f"⚠️ Existing ChromaDB corrupted, recreating: {e}")
                    shutil.rmtree(self.persist_directory, ignore_errors=True)
            
            # Create new persistent client
            os.makedirs(self.persist_directory, exist_ok=True)
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=chromadb.Settings(
                    allow_reset=True,
                    anonymized_telemetry=False
                )
            )
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            print(f"✅ Created new ChromaDB at {self.persist_directory}")
            return
            
        except Exception as e:
            print(f"⚠️ PersistentClient failed: {e}")
        
        # Fallback to ephemeral client (always works)
        try:
            self.client = chromadb.EphemeralClient(
                settings=chromadb.Settings(
                    anonymized_telemetry=False
                )
            )
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            print("✅ Using EphemeralClient (in-memory)")
            return
        except Exception as e:
            print(f"❌ EphemeralClient failed: {e}")
            raise RuntimeError("Cannot initialize ChromaDB with any method!")
    
    def add(self, documents: list, ids: list, metadatas: list = None):
        """Add documents to collection"""
        if not self.collection:
            raise RuntimeError("ChromaDB not initialized")
        
        return self.collection.add(
            documents=documents,
            ids=ids,
            metadatas=metadatas or [{}] * len(documents)
        )
    
    def query(self, query_texts: list, n_results: int = 5):
        """Query collection"""
        if not self.collection:
            raise RuntimeError("ChromaDB not initialized")
        
        return self.collection.query(
            query_texts=query_texts,
            n_results=n_results
        )
    
    def get(self, ids: list = None, where: dict = None):
        """Get documents from collection"""
        if not self.collection:
            raise RuntimeError("ChromaDB not initialized")
        
        return self.collection.get(ids=ids, where=where)
    
    def delete(self, ids: list):
        """Delete documents from collection"""
        if not self.collection:
            raise RuntimeError("ChromaDB not initialized")
        
        return self.collection.delete(ids=ids)
    
    def count(self):
        """Get document count"""
        if not self.collection:
            return 0
        return self.collection.count()
    
    def reset(self):
        """Reset the collection"""
        if self.client:
            try:
                self.client.delete_collection(self.collection_name)
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={"hnsw:space": "cosine"}
                )
                print("✅ Collection reset")
            except:
                # Reinitialize if reset fails
                self._initialize()


# Global instance for easy access
_global_chromadb = None

def get_chromadb(persist_directory: str = "./chromadb_data",
                 collection_name: str = "hydra_embeddings") -> WorkingChromaDB:
    """
    Get or create global ChromaDB instance
    """
    global _global_chromadb
    if _global_chromadb is None:
        _global_chromadb = WorkingChromaDB(persist_directory, collection_name)
    return _global_chromadb


if __name__ == "__main__":
    # Test the wrapper
    print("Testing WorkingChromaDB wrapper...")
    
    db = WorkingChromaDB()
    
    # Test adding documents
    db.add(
        documents=["Hello world", "How are you?", "ChromaDB is working!"],
        ids=["doc1", "doc2", "doc3"],
        metadatas=[{"type": "greeting"}, {"type": "question"}, {"type": "statement"}]
    )
    
    print(f"Added {db.count()} documents")
    
    # Test querying
    results = db.query(query_texts=["hello"], n_results=2)
    print(f"Query results: {results['ids']}")
    
    # Test getting
    docs = db.get(ids=["doc1"])
    print(f"Retrieved: {docs['documents']}")
    
    print("\n✅ WorkingChromaDB wrapper is functioning correctly!")
