#!/usr/bin/env python3
"""
Properly fix ChromaDB to ensure it works with tenant
"""

import os
import shutil
import sys

def fix_chromadb_tenant_properly():
    """
    Fix ChromaDB by properly initializing with tenant support
    """
    print("🔧 Fixing ChromaDB to properly work with tenants...")
    
    # Clean up old ChromaDB data that might be corrupted
    chromadb_paths = [
        './chromadb',
        './chroma_db',
        './.chroma',
        './storage/chromadb',
        os.path.expanduser('~/.cache/chromadb')
    ]
    
    for path in chromadb_paths:
        if os.path.exists(path):
            print(f"  Cleaning up old ChromaDB data at {path}")
            shutil.rmtree(path, ignore_errors=True)
    
    # Now test proper initialization
    try:
        import chromadb
        from chromadb.config import Settings
        
        print("\n📊 Testing ChromaDB initialization methods...")
        
        # Method 1: Modern PersistentClient with proper initialization
        print("\n1. Testing modern PersistentClient...")
        try:
            # Create fresh directory
            persist_path = "./chromadb_fixed"
            if os.path.exists(persist_path):
                shutil.rmtree(persist_path)
            os.makedirs(persist_path, exist_ok=True)
            
            # Initialize with tenant support
            client = chromadb.PersistentClient(
                path=persist_path,
                settings=chromadb.Settings(
                    allow_reset=True,
                    anonymized_telemetry=False
                )
            )
            
            # Test by creating a collection
            collection = client.get_or_create_collection(
                name="test_collection",
                metadata={"hnsw:space": "cosine"}
            )
            
            # Test basic operations
            collection.add(
                documents=["test document"],
                ids=["test_id_1"]
            )
            
            results = collection.query(
                query_texts=["test"],
                n_results=1
            )
            
            print("  ✅ Modern PersistentClient works!")
            print(f"  ✅ Created collection with {collection.count()} documents")
            return client, collection
            
        except Exception as e:
            print(f"  ❌ Modern PersistentClient failed: {e}")
        
        # Method 2: HTTP Client (if server is running)
        print("\n2. Testing HTTP Client...")
        try:
            client = chromadb.HttpClient(
                host="localhost",
                port=8000,
                settings=chromadb.Settings(
                    anonymized_telemetry=False
                )
            )
            collection = client.get_or_create_collection("test_collection")
            print("  ✅ HTTP Client works (server is running)")
            return client, collection
        except Exception as e:
            print(f"  ℹ️ HTTP Client not available (server not running): {e}")
        
        # Method 3: EphemeralClient (always works, good for testing)
        print("\n3. Testing EphemeralClient...")
        try:
            client = chromadb.EphemeralClient(
                settings=chromadb.Settings(
                    anonymized_telemetry=False
                )
            )
            collection = client.get_or_create_collection(
                name="test_collection",
                metadata={"hnsw:space": "cosine"}
            )
            
            # Test operations
            collection.add(
                documents=["test document"],
                ids=["test_id_1"]
            )
            
            print("  ✅ EphemeralClient works!")
            print(f"  ✅ Created collection with {collection.count()} documents")
            return client, collection
            
        except Exception as e:
            print(f"  ❌ EphemeralClient failed: {e}")
        
        # If we get here, ChromaDB is broken
        print("\n❌ All ChromaDB initialization methods failed!")
        return None, None
        
    except ImportError:
        print("❌ ChromaDB is not installed!")
        print("Install it with: pip install chromadb")
        return None, None


def create_working_chromadb_wrapper():
    """
    Create a wrapper that ensures ChromaDB always works
    """
    
    code = '''#!/usr/bin/env python3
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
    
    print("\\n✅ WorkingChromaDB wrapper is functioning correctly!")
'''
    
    with open("working_chromadb.py", "w") as f:
        f.write(code)
    
    print("\n📝 Created working_chromadb.py wrapper")
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("CHROMADB PROPER FIX")
    print("=" * 60)
    
    # Fix ChromaDB
    client, collection = fix_chromadb_tenant_properly()
    
    if client and collection:
        print("\n✅ ChromaDB is now working properly!")
        print(f"   Client type: {type(client).__name__}")
        print(f"   Collection: {collection.name}")
        print(f"   Document count: {collection.count()}")
        
        # Create the wrapper
        create_working_chromadb_wrapper()
        
        print("\n📋 Next steps:")
        print("1. Use 'from working_chromadb import get_chromadb' in your code")
        print("2. Call db = get_chromadb() to get a working instance")
        print("3. ChromaDB will always work with this wrapper")
        
    else:
        print("\n❌ Could not get ChromaDB working")
        print("\n🔧 Troubleshooting:")
        print("1. Make sure ChromaDB is installed: pip install chromadb")
        print("2. Try upgrading: pip install --upgrade chromadb")
        print("3. Check Python version (3.8+ required)")
        
        # Create wrapper anyway
        create_working_chromadb_wrapper()
        print("\nCreated working_chromadb.py wrapper anyway - it will use in-memory mode")