#!/usr/bin/env python3
"""
Test the metadata sidecar system for embeddings
Verifies drift detection and re-embedding functionality
"""

import sys
import json
import hashlib
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, '.')

from core.embedding_metadata_sidecar import (
    EmbeddingMetadataSidecar,
    ChunkMetadata,
    DocumentMetadata,
    EmbeddingStatus
)


def test_document_tracking():
    """Test document metadata storage and retrieval"""
    print("=" * 60)
    print("1. TESTING DOCUMENT TRACKING")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        sidecar = EmbeddingMetadataSidecar(storage_path=tmpdir)
        
        # Create test document
        doc_content = "This is a test document for embedding metadata tracking."
        doc_hash = hashlib.sha256(doc_content.encode()).hexdigest()
        
        # Store document metadata
        doc_metadata = sidecar.store_document_metadata(
            document_id="doc_001",
            original_hash=doc_hash,
            file_path="/test/document.txt",
            metadata={"author": "test", "version": "1.0"}
        )
        
        print(f"\n✅ Stored document metadata:")
        print(f"   Document ID: {doc_metadata.document_id}")
        print(f"   Hash: {doc_metadata.original_hash[:16]}...")
        print(f"   Chunks: {doc_metadata.total_chunks}")
        
        # Retrieve document metadata
        retrieved = sidecar.get_document_metadata("doc_001")
        
        if retrieved and retrieved.original_hash == doc_hash:
            print(f"\n✅ Successfully retrieved document metadata")
            return True
        else:
            print(f"\n❌ Failed to retrieve document metadata")
            return False


def test_chunk_tracking():
    """Test chunk metadata storage and retrieval"""
    print("\n" + "=" * 60)
    print("2. TESTING CHUNK TRACKING")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        sidecar = EmbeddingMetadataSidecar(storage_path=tmpdir)
        
        # Store document first
        doc_content = "This is a longer document that will be split into chunks. " * 20
        doc_hash = hashlib.sha256(doc_content.encode()).hexdigest()
        
        doc_metadata = sidecar.store_document_metadata(
            document_id="doc_002",
            original_hash=doc_hash,
            file_path="/test/long_document.txt"
        )
        
        # Store multiple chunks
        chunks_stored = []
        for i in range(5):
            chunk_content = f"Chunk {i}: {doc_content[i*50:(i+1)*50]}"
            chunk_hash = hashlib.sha256(chunk_content.encode()).hexdigest()
            
            chunk = sidecar.store_chunk_metadata(
                chunk_id=f"chunk_{i:03d}",
                original_hash=chunk_hash,
                document_id="doc_002",
                chunk_index=i,
                start_offset=i*50,
                end_offset=(i+1)*50,
                embedding_id=f"emb_{i:03d}",
                compressed_size=30 + i*5,
                compression_ratio=1.5 + i*0.1
            )
            chunks_stored.append(chunk)
        
        print(f"\n✅ Stored {len(chunks_stored)} chunks")
        
        # Retrieve chunks for document
        retrieved_chunks = sidecar.get_chunks_for_document("doc_002")
        
        print(f"\n📊 Retrieved {len(retrieved_chunks)} chunks for document")
        
        if len(retrieved_chunks) == 5:
            print(f"✅ All chunks retrieved successfully")
            
            # Verify chunk order
            sorted_chunks = sorted(retrieved_chunks, key=lambda c: c.chunk_index)
            for i, chunk in enumerate(sorted_chunks):
                if chunk.chunk_index != i:
                    print(f"❌ Chunk order incorrect")
                    return False
            
            print(f"✅ Chunk order verified")
            return True
        else:
            print(f"❌ Incorrect number of chunks retrieved")
            return False


def test_drift_detection():
    """Test drift detection when document changes"""
    print("\n" + "=" * 60)
    print("3. TESTING DRIFT DETECTION")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        sidecar = EmbeddingMetadataSidecar(storage_path=tmpdir)
        
        # Store original document
        original_content = "This is the original document content that will be embedded."
        original_hash = hashlib.sha256(original_content.encode()).hexdigest()
        
        doc_metadata = sidecar.store_document_metadata(
            document_id="doc_003",
            original_hash=original_hash,
            file_path="/test/drift_test.txt"
        )
        
        # Store chunks
        for i in range(3):
            chunk_content = original_content[i*20:(i+1)*20]
            chunk_hash = hashlib.sha256(chunk_content.encode()).hexdigest()
            
            sidecar.store_chunk_metadata(
                chunk_id=f"drift_chunk_{i}",
                original_hash=chunk_hash,
                document_id="doc_003",
                chunk_index=i,
                start_offset=i*20,
                end_offset=(i+1)*20,
                embedding_id=f"drift_emb_{i}"
            )
        
        print(f"\n✅ Stored original document and chunks")
        
        # Simulate document change
        modified_content = "This is the MODIFIED document content that has changed."
        modified_hash = hashlib.sha256(modified_content.encode()).hexdigest()
        
        # Check for drift
        has_drift = sidecar.check_document_drift("doc_003", modified_hash)
        
        if has_drift:
            print(f"\n✅ Drift detected correctly!")
            print(f"   Original: {original_hash[:16]}...")
            print(f"   Current:  {modified_hash[:16]}...")
            
            # Get chunks needing re-embedding
            chunks_to_reembed = sidecar.get_chunks_needing_reembedding("doc_003")
            
            print(f"\n📊 Chunks needing re-embedding: {len(chunks_to_reembed)}")
            
            if len(chunks_to_reembed) == 3:
                print(f"✅ All chunks marked for re-embedding")
                return True
            else:
                print(f"❌ Incorrect number of chunks for re-embedding")
                return False
        else:
            print(f"\n❌ Drift not detected")
            return False


def test_reembedding_pipeline():
    """Test the re-embedding pipeline after drift detection"""
    print("\n" + "=" * 60)
    print("4. TESTING RE-EMBEDDING PIPELINE")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        sidecar = EmbeddingMetadataSidecar(storage_path=tmpdir)
        
        # Setup initial document
        doc_content = "Document for re-embedding test"
        doc_hash = hashlib.sha256(doc_content.encode()).hexdigest()
        
        sidecar.store_document_metadata(
            document_id="doc_004",
            original_hash=doc_hash,
            file_path="/test/reembed.txt"
        )
        
        # Store chunk with embedding
        chunk_hash = hashlib.sha256(doc_content.encode()).hexdigest()
        chunk = sidecar.store_chunk_metadata(
            chunk_id="reembed_chunk_001",
            original_hash=chunk_hash,
            document_id="doc_004",
            chunk_index=0,
            start_offset=0,
            end_offset=len(doc_content),
            embedding_id="old_embedding_001",
            embedding_status=EmbeddingStatus.ACTIVE
        )
        
        print(f"\n✅ Initial chunk stored with status: {chunk.embedding_status}")
        
        # Mark for re-embedding
        success = sidecar.mark_for_reembedding("doc_004")
        
        if success:
            print(f"✅ Document marked for re-embedding")
            
            # Check chunk status
            chunks = sidecar.get_chunks_for_document("doc_004")
            if chunks and chunks[0].embedding_status == EmbeddingStatus.NEEDS_UPDATE:
                print(f"✅ Chunk status updated to: {chunks[0].embedding_status}")
                
                # Simulate re-embedding
                new_content = "Updated document content"
                new_hash = hashlib.sha256(new_content.encode()).hexdigest()
                
                # Update with new embedding
                updated = sidecar.update_chunk_embedding(
                    chunk_id="reembed_chunk_001",
                    new_embedding_id="new_embedding_001",
                    new_hash=new_hash
                )
                
                if updated:
                    print(f"✅ Chunk re-embedded successfully")
                    
                    # Verify new embedding
                    final_chunk = sidecar.get_chunk_metadata("reembed_chunk_001")
                    if final_chunk and final_chunk.embedding_id == "new_embedding_001":
                        print(f"✅ New embedding verified: {final_chunk.embedding_id}")
                        print(f"   Status: {final_chunk.embedding_status}")
                        return True
                    else:
                        print(f"❌ New embedding not saved correctly")
                        return False
                else:
                    print(f"❌ Failed to update chunk embedding")
                    return False
            else:
                print(f"❌ Chunk status not updated")
                return False
        else:
            print(f"❌ Failed to mark for re-embedding")
            return False


def test_version_tracking():
    """Test embedding version tracking"""
    print("\n" + "=" * 60)
    print("5. TESTING VERSION TRACKING")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        sidecar = EmbeddingMetadataSidecar(storage_path=tmpdir)
        
        # Create document
        sidecar.store_document_metadata(
            document_id="doc_005",
            original_hash="version_test_hash",
            file_path="/test/version.txt"
        )
        
        # Store multiple versions of the same chunk
        versions = []
        for version in range(1, 4):
            chunk = sidecar.store_chunk_metadata(
                chunk_id=f"version_chunk_v{version}",
                original_hash=f"hash_v{version}",
                document_id="doc_005",
                chunk_index=0,
                start_offset=0,
                end_offset=100,
                embedding_id=f"embedding_v{version}",
                embedding_version=version
            )
            versions.append(chunk)
            print(f"   Stored version {version}: {chunk.chunk_id}")
        
        # Get latest version
        all_chunks = sidecar.get_chunks_for_document("doc_005")
        
        if len(all_chunks) == 3:
            print(f"\n✅ All {len(all_chunks)} versions tracked")
            
            # Check version numbers
            sorted_versions = sorted(all_chunks, key=lambda c: c.embedding_version)
            latest = sorted_versions[-1]
            
            if latest.embedding_version == 3:
                print(f"✅ Latest version identified: v{latest.embedding_version}")
                return True
            else:
                print(f"❌ Latest version incorrect: v{latest.embedding_version}")
                return False
        else:
            print(f"❌ Version tracking failed")
            return False


def test_orphan_cleanup():
    """Test cleanup of orphaned metadata"""
    print("\n" + "=" * 60)
    print("6. TESTING ORPHAN CLEANUP")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        sidecar = EmbeddingMetadataSidecar(storage_path=tmpdir)
        
        # Create documents and chunks
        for i in range(3):
            doc_id = f"orphan_doc_{i}"
            sidecar.store_document_metadata(
                document_id=doc_id,
                original_hash=f"hash_{i}",
                file_path=f"/test/orphan_{i}.txt"
            )
            
            # Add chunks
            for j in range(2):
                sidecar.store_chunk_metadata(
                    chunk_id=f"orphan_chunk_{i}_{j}",
                    original_hash=f"chunk_hash_{i}_{j}",
                    document_id=doc_id,
                    chunk_index=j,
                    start_offset=j*100,
                    end_offset=(j+1)*100,
                    embedding_id=f"orphan_emb_{i}_{j}"
                )
        
        print(f"\n✅ Created 3 documents with 6 chunks total")
        
        # Mark some as orphaned (simulate deleted documents)
        orphaned_docs = ["orphan_doc_1", "orphan_doc_2"]
        
        # Clean orphans
        removed = sidecar.cleanup_orphaned_metadata(orphaned_docs)
        
        print(f"\n📊 Cleanup results:")
        print(f"   Removed {removed['documents']} documents")
        print(f"   Removed {removed['chunks']} chunks")
        
        # Verify cleanup
        remaining_chunks = sidecar.get_chunks_for_document("orphan_doc_0")
        orphaned_chunks = sidecar.get_chunks_for_document("orphan_doc_1")
        
        if remaining_chunks and len(remaining_chunks) == 2:
            print(f"✅ Active document chunks preserved: {len(remaining_chunks)}")
        else:
            print(f"❌ Active chunks incorrectly removed")
            return False
        
        if not orphaned_chunks or len(orphaned_chunks) == 0:
            print(f"✅ Orphaned chunks removed successfully")
            return True
        else:
            print(f"❌ Orphaned chunks still present: {len(orphaned_chunks)}")
            return False


def test_compression_tracking():
    """Test compression ratio and size tracking"""
    print("\n" + "=" * 60)
    print("7. TESTING COMPRESSION TRACKING")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        sidecar = EmbeddingMetadataSidecar(storage_path=tmpdir)
        
        # Create document
        sidecar.store_document_metadata(
            document_id="compression_test",
            original_hash="compression_hash",
            file_path="/test/compression.txt"
        )
        
        # Store chunks with compression info
        total_original = 0
        total_compressed = 0
        
        for i in range(5):
            original_size = 1000 + i * 100
            compressed_size = 300 + i * 30
            ratio = original_size / compressed_size
            
            total_original += original_size
            total_compressed += compressed_size
            
            sidecar.store_chunk_metadata(
                chunk_id=f"comp_chunk_{i}",
                original_hash=f"comp_hash_{i}",
                document_id="compression_test",
                chunk_index=i,
                start_offset=total_original - original_size,
                end_offset=total_original,
                embedding_id=f"comp_emb_{i}",
                compressed_size=compressed_size,
                compression_ratio=ratio
            )
        
        print(f"\n✅ Stored 5 chunks with compression data")
        print(f"   Total original: {total_original:,} bytes")
        print(f"   Total compressed: {total_compressed:,} bytes")
        
        # Get compression stats
        chunks = sidecar.get_chunks_for_document("compression_test")
        
        if chunks:
            actual_compressed = sum(c.compressed_size for c in chunks if c.compressed_size)
            actual_ratio = total_original / actual_compressed if actual_compressed > 0 else 0
            
            print(f"\n📊 Compression Statistics:")
            print(f"   Average ratio: {actual_ratio:.2f}x")
            print(f"   Space saved: {(1 - actual_compressed/total_original)*100:.1f}%")
            
            if abs(actual_compressed - total_compressed) < 1:
                print(f"✅ Compression tracking accurate")
                return True
            else:
                print(f"❌ Compression tracking mismatch")
                return False
        else:
            print(f"❌ Failed to retrieve compression data")
            return False


def main():
    """Run all metadata sidecar tests"""
    print("🚀 TESTING METADATA SIDECAR SYSTEM")
    print("=" * 60)
    
    results = []
    
    # Run all tests
    tests = [
        ("Document Tracking", test_document_tracking),
        ("Chunk Tracking", test_chunk_tracking),
        ("Drift Detection", test_drift_detection),
        ("Re-embedding Pipeline", test_reembedding_pipeline),
        ("Version Tracking", test_version_tracking),
        ("Orphan Cleanup", test_orphan_cleanup),
        ("Compression Tracking", test_compression_tracking)
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ {test_name} failed with error: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(r[1] for r in results)
    
    if all_passed:
        print("\n🎉 ALL TESTS PASSED!")
        print("\nThe metadata sidecar system is working correctly:")
        print("• Document and chunk metadata properly stored")
        print("• Drift detection identifies changed documents")
        print("• Re-embedding pipeline updates stale embeddings")
        print("• Version tracking maintains embedding history")
        print("• Orphan cleanup removes unused metadata")
        print("• Compression metrics accurately tracked")
    else:
        print("\n⚠️ Some tests failed. Review the output above.")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)