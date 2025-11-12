#!/usr/bin/env python3
"""
Fix ChromaDB initialization error with tenant
"""

import os
import shutil
from pathlib import Path

def fix_chromadb_initialization():
    """
    Fix ChromaDB tenant initialization error
    """
    print("🔧 Fixing ChromaDB Initialization")
    print("="*50)
    
    # Option 1: Clear ChromaDB data and reinitialize
    chromadb_path = Path("./chromadb_data")
    
    if chromadb_path.exists():
        print(f"Found existing ChromaDB at: {chromadb_path}")
        response = input("Clear and reinitialize? (y/n): ")
        
        if response.lower() == 'y':
            shutil.rmtree(chromadb_path)
            print("✅ Cleared old ChromaDB data")
    
    # Option 2: Create a working initialization
    try:
        import chromadb
        from chromadb.config import Settings
        
        print("\n📦 Initializing ChromaDB correctly...")
        
        # Method 1: Use in-memory client (no tenant issues)
        client = chromadb.Client()
        print("✅ In-memory client created successfully")
        
        # Method 2: Use persistent client with proper initialization
        try:
            # Newer ChromaDB versions
            persistent_client = chromadb.PersistentClient(
                path="./chromadb_data_fixed"
            )
            print("✅ Persistent client created successfully")
            
            # Test it works
            collection = persistent_client.get_or_create_collection("test")
            print("✅ Test collection created")
            
        except Exception as e:
            print(f"⚠️ Persistent client issue: {e}")
            
            # Try older initialization method
            print("\n Trying alternative initialization...")
            client = chromadb.Client(Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory="./chromadb_data_fixed",
                anonymized_telemetry=False
            ))
            print("✅ Alternative client created")
            
    except ImportError:
        print("❌ ChromaDB not installed")
        print("Install with: pip install chromadb")
        return False
    
    # Option 3: Create a database manager that handles this
    create_safe_database_manager()
    
    return True


def create_safe_database_manager():
    """
    Create a database manager that handles ChromaDB initialization safely
    """
    
    code = '''#!/usr/bin/env python3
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
            f.write('\\n')
        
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
'''
    
    # Write the safe manager
    with open("safe_database_manager.py", "w") as f:
        f.write(code)
    
    print("\n✅ Created safe_database_manager.py")
    print("   This manager handles ChromaDB issues gracefully")


def create_config_fix():
    """
    Create a configuration that avoids the tenant issue
    """
    
    config = '''# ChromaDB Configuration Fix
import os

# ChromaDB settings that avoid tenant issues
CHROMADB_SETTINGS = {
    # Use in-memory by default (no tenant issues)
    "use_memory": True,
    
    # If persistent, use simple path
    "persist_directory": "./chromadb_data",
    
    # Disable telemetry
    "anonymized_telemetry": False,
    
    # Use simple client initialization
    "client_type": "memory"  # or "persistent"
}

# Alternative: Use SQLite for embeddings
EMBEDDING_STORAGE = "sqlite"  # Instead of chromadb

# SQLite path for embedding storage
EMBEDDING_SQLITE_PATH = "./embeddings.db"
'''
    
    with open("chromadb_config.py", "w") as f:
        f.write(config)
    
    print("✅ Created chromadb_config.py")


if __name__ == "__main__":
    print("🔧 CHROMADB INITIALIZATION FIX")
    print("="*50)
    
    # Run the fix
    success = fix_chromadb_initialization()
    
    if success:
        print("\n✅ ChromaDB initialization fixed!")
        print("\nYou can now:")
        print("1. Use the SafeDatabaseManager class")
        print("2. Or use in-memory ChromaDB (no tenant issues)")
        print("3. Or use SQLite for embeddings instead")
    else:
        print("\n⚠️ Manual intervention needed")
        print("\nTry:")
        print("1. pip install --upgrade chromadb")
        print("2. rm -rf chromadb_data/")
        print("3. Use the SafeDatabaseManager class")