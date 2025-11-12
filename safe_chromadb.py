#!/usr/bin/env python3
"""
Safe ChromaDB wrapper that handles tenant errors
"""

import chromadb
from chromadb.config import Settings
import os


class SafeChromaClient:
    """
    Safe ChromaDB client that handles initialization errors
    """
    
    def __init__(self, persist_directory=None):
        self.client = None
        self.is_persistent = False
        
        # Try persistent client first if directory specified
        if persist_directory:
            try:
                self.client = chromadb.PersistentClient(path=persist_directory)
                self.is_persistent = True
                print(f"✅ ChromaDB initialized with persistence at {persist_directory}")
            except Exception as e:
                print(f"⚠️ Persistent ChromaDB failed: {e}")
                print("  Falling back to in-memory client...")
        
        # Fall back to in-memory client
        if self.client is None:
            try:
                self.client = chromadb.Client()
                print("✅ ChromaDB initialized in-memory (no persistence)")
            except Exception as e:
                print(f"❌ ChromaDB initialization failed completely: {e}")
                raise
    
    def get_or_create_collection(self, name, **kwargs):
        """Get or create a collection"""
        try:
            return self.client.get_or_create_collection(name=name, **kwargs)
        except Exception as e:
            print(f"⚠️ Collection error: {e}")
            # Try to delete and recreate
            try:
                self.client.delete_collection(name=name)
            except:
                pass
            return self.client.create_collection(name=name, **kwargs)
    
    def __getattr__(self, name):
        """Proxy all other methods to the underlying client"""
        return getattr(self.client, name)


# Global instance
_global_client = None

def get_chroma_client(persist_directory=None):
    """Get or create the global ChromaDB client"""
    global _global_client
    
    if _global_client is None:
        _global_client = SafeChromaClient(persist_directory)
    
    return _global_client
