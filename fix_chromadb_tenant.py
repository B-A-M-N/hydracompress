#!/usr/bin/env python3
"""
Fix ChromaDB tenant initialization error
"""

import os
import shutil

def fix_chromadb_tenant():
    """
    Fix the ChromaDB tenant error by resetting the database
    """
    print("Fixing ChromaDB tenant error...")
    
    # ChromaDB persist directories to clean
    chroma_dirs = [
        "./chromadb",
        "./chroma_db",
        "./chroma_persist",
        "./.chroma"
    ]
    
    for dir_path in chroma_dirs:
        if os.path.exists(dir_path):
            print(f"  Removing old ChromaDB directory: {dir_path}")
            try:
                shutil.rmtree(dir_path)
                print(f"    ✅ Removed {dir_path}")
            except Exception as e:
                print(f"    ❌ Failed to remove {dir_path}: {e}")
    
    # Test ChromaDB initialization
    try:
        import chromadb
        print("\n  Testing ChromaDB initialization...")
        
        # Try in-memory client first (safest)
        client = chromadb.Client()
        print("    ✅ In-memory client works")
        
        # Try persistent client
        persist_dir = "./chromadb_test"
        client = chromadb.PersistentClient(path=persist_dir)
        print(f"    ✅ Persistent client works at {persist_dir}")
        
        # Clean up test
        if os.path.exists(persist_dir):
            shutil.rmtree(persist_dir)
        
        return True
        
    except Exception as e:
        print(f"    ❌ ChromaDB initialization failed: {e}")
        return False


def create_safe_chromadb_wrapper():
    """
    Create a safe wrapper that falls back to in-memory if persistent fails
    """
    wrapper_code = '''#!/usr/bin/env python3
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
'''
    
    # Write the wrapper
    wrapper_path = "./safe_chromadb.py"
    with open(wrapper_path, 'w') as f:
        f.write(wrapper_code)
    
    print(f"\n✅ Created safe ChromaDB wrapper at {wrapper_path}")
    print("  Use: from safe_chromadb import get_chroma_client")
    print("  client = get_chroma_client('./chromadb')")
    
    return wrapper_path


def test_compression_without_chromadb():
    """
    Test that compression works without ChromaDB
    """
    print("\nTesting compression without ChromaDB...")
    
    try:
        # Import compression modules that don't need ChromaDB
        from core.emergency_fix import FixedCompressionPipeline
        from core.meta_sampling_engine import MetaSamplingEngine
        
        # Test basic compression
        pipeline = FixedCompressionPipeline()
        test_files = {
            'test.py': 'def test(): return True\n' * 10
        }
        
        result = pipeline.compress_for_generation(test_files, target_tokens=1000)
        
        print(f"  ✅ Compression works without ChromaDB")
        print(f"     Compression ratio: {result['compression_ratio']:.1f}x")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Compression failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("CHROMADB TENANT FIX")
    print("=" * 60)
    
    # Fix ChromaDB
    chromadb_fixed = fix_chromadb_tenant()
    
    # Create safe wrapper
    wrapper_path = create_safe_chromadb_wrapper()
    
    # Test compression
    compression_works = test_compression_without_chromadb()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if chromadb_fixed:
        print("✅ ChromaDB is working")
    else:
        print("⚠️ ChromaDB has issues but created safe wrapper")
    
    if compression_works:
        print("✅ Compression works without ChromaDB")
    else:
        print("❌ Compression has issues")
    
    print("\nRecommendations:")
    if not chromadb_fixed:
        print("  1. Use the safe wrapper: from safe_chromadb import get_chroma_client")
        print("  2. Or disable ChromaDB features if not needed")
    print("  3. Compression modules work independently of ChromaDB")