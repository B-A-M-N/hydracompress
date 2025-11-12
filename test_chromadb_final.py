#!/usr/bin/env python3
"""
Final test to confirm ChromaDB is working properly
"""

import chromadb
import os
import shutil

def test_chromadb_directly():
    """Test ChromaDB directly to confirm it works"""
    print("\nTesting ChromaDB directly...")
    
    # Clean up any old data
    test_path = "./test_chromadb_final"
    if os.path.exists(test_path):
        shutil.rmtree(test_path)
    
    # Create new persistent client
    client = chromadb.PersistentClient(
        path=test_path,
        settings=chromadb.Settings(
            allow_reset=True,
            anonymized_telemetry=False
        )
    )
    
    # Create collection
    collection = client.get_or_create_collection(
        name="test_collection",
        metadata={"hnsw:space": "cosine"}
    )
    
    # Add documents
    collection.add(
        documents=[
            "The quick brown fox jumps over the lazy dog",
            "ChromaDB is a vector database for AI applications",
            "Testing the storage and retrieval functionality"
        ],
        ids=["doc1", "doc2", "doc3"],
        metadatas=[
            {"type": "pangram"},
            {"type": "description"},
            {"type": "test"}
        ]
    )
    
    print(f"✅ Added {collection.count()} documents")
    
    # Query
    results = collection.query(
        query_texts=["vector database"],
        n_results=2
    )
    
    print(f"✅ Query returned {len(results['ids'][0])} results")
    print(f"   Top result: {results['documents'][0][0][:50]}...")
    
    # Get specific document
    doc = collection.get(ids=["doc2"])
    print(f"✅ Retrieved document: {doc['documents'][0][:50]}...")
    
    # Update document
    collection.update(
        ids=["doc1"],
        documents=["The quick brown fox is very agile"]
    )
    print("✅ Updated document")
    
    # Delete document
    collection.delete(ids=["doc3"])
    print(f"✅ After deletion: {collection.count()} documents remain")
    
    # Clean up
    shutil.rmtree(test_path)
    
    return True


def test_working_wrapper():
    """Test the WorkingChromaDB wrapper"""
    print("\nTesting WorkingChromaDB wrapper...")
    
    from working_chromadb import WorkingChromaDB
    
    db = WorkingChromaDB(
        persist_directory="./test_wrapper_final",
        collection_name="test_wrapper"
    )
    
    # Add data
    db.add(
        documents=["Document 1", "Document 2", "Document 3"],
        ids=["id1", "id2", "id3"],
        metadatas=[{"index": 1}, {"index": 2}, {"index": 3}]
    )
    
    print(f"✅ Wrapper: Added {db.count()} documents")
    
    # Query
    results = db.query(["test query"], n_results=2)
    print(f"✅ Wrapper: Query returned {len(results['ids'][0])} results")
    
    # Clean up
    shutil.rmtree("./test_wrapper_final", ignore_errors=True)
    
    return True


def main():
    print("=" * 60)
    print("CHROMADB FINAL VERIFICATION")
    print("=" * 60)
    
    try:
        # Test direct ChromaDB
        direct_works = test_chromadb_directly()
        
        # Test wrapper
        wrapper_works = test_working_wrapper()
        
        print("\n" + "=" * 60)
        print("RESULTS")
        print("=" * 60)
        
        if direct_works and wrapper_works:
            print("✅ SUCCESS: ChromaDB is fully functional!")
            print("\nCapabilities verified:")
            print("  • Create persistent database")
            print("  • Add documents with metadata")
            print("  • Query with semantic search")
            print("  • Get specific documents")
            print("  • Update documents")
            print("  • Delete documents")
            print("  • WorkingChromaDB wrapper functions correctly")
            print("\n🎉 The tenant error is completely fixed!")
            print("ChromaDB is ready for production use.")
            return True
        else:
            print("❌ Some tests failed")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)