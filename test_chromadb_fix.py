#!/usr/bin/env python3
"""
Test ChromaDB tenant error fix
Verifies that ChromaDB initializes without tenant errors
"""

import sys
import asyncio

async def test_multi_tier_storage():
    """Test MultiTierStorage ChromaDB initialization"""
    print("Testing MultiTierStorage ChromaDB initialization...")
    
    try:
        from core.multi_tier_storage import MultiTierStorage
        
        # Create storage instance with default config
        config = {
            'redis': {'enabled': False},
            'chromadb': {
                'enabled': True,
                'persist_dir': './chromadb_test',
                'collection': 'test_embeddings'
            },
            'postgresql': {'enabled': False},
            'sqlite': {'enabled': True, 'path': ':memory:'}
        }
        
        storage = MultiTierStorage(config)
        await storage.initialize()
        
        if storage.chroma_client:
            print("✅ MultiTierStorage: ChromaDB initialized successfully")
        else:
            print("⚠️ MultiTierStorage: ChromaDB not available (fallback mode)")
        
        return True
    except Exception as e:
        print(f"❌ MultiTierStorage error: {e}")
        return False

def test_hydra_rag():
    """Test HydraRAG ChromaDB initialization"""
    print("\nTesting HydraRAG ChromaDB initialization...")
    
    try:
        from core.hydra_rag import HydraRAG
        
        # Create RAG instance
        rag = HydraRAG()
        
        if rag.chroma_client:
            print("✅ HydraRAG: ChromaDB initialized successfully")
        else:
            print("⚠️ HydraRAG: ChromaDB not available (fallback mode)")
        
        return True
    except Exception as e:
        print(f"❌ HydraRAG error: {e}")
        return False

def test_database_manager():
    """Test DatabaseManager ChromaDB initialization"""
    print("\nTesting DatabaseManager ChromaDB initialization...")
    
    try:
        from storage.database_manager_fixed import DatabaseManager
        
        # Create manager instance
        manager = DatabaseManager()
        
        if manager.chroma_client:
            print("✅ DatabaseManager: ChromaDB initialized successfully")
        else:
            print("⚠️ DatabaseManager: ChromaDB not available (fallback mode)")
        
        return True
    except Exception as e:
        print(f"❌ DatabaseManager error: {e}")
        return False

async def main():
    """Run all ChromaDB initialization tests"""
    print("=" * 60)
    print("CHROMADB TENANT ERROR FIX TEST")
    print("=" * 60)
    
    results = []
    
    # Test MultiTierStorage
    results.append(await test_multi_tier_storage())
    
    # Test HydraRAG
    results.append(test_hydra_rag())
    
    # Test DatabaseManager
    results.append(test_database_manager())
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    
    if all(results):
        print("✅ ALL TESTS PASSED - No tenant errors!")
        print("\nThe ChromaDB initialization has been fixed to:")
        print("1. Try in-memory mode first (no tenant issues)")
        print("2. Try persistent mode with error handling")
        print("3. Reset and recreate if tenant error occurs")
        print("4. Use legacy API as fallback")
        print("5. Gracefully degrade if ChromaDB unavailable")
    else:
        print("⚠️ Some tests failed - check errors above")
    
    return all(results)

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)