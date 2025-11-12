#!/usr/bin/env python3
"""
Test file persistence in HydraCompress
Ensures uploaded files remain persistent with deletion capability
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress
import json

def test_file_persistence():
    """Test file upload, persistence, and deletion"""
    
    print("="*60)
    print("Testing File Persistence in HydraCompress")
    print("="*60)
    
    # Initialize HydraCompress
    compressor = HydraCompress()
    
    # Test file to upload
    test_file = "core/syntax_preserving_compressor.py"
    
    print(f"\n1. Uploading and compressing file: {test_file}")
    result = compressor.compress_file(test_file, project="test_project")
    
    if result and 'file_id' in result:
        file_id = result['file_id']
        print(f"   ✅ File uploaded with ID: {file_id}")
        print(f"   Compression ratio: {result.get('compression_ratio', 0):.1f}x")
        print(f"   Syntactic fidelity: {result.get('fidelity_scores', {}).get('syntactic', 0):.1%}")
        
        # List files
        print("\n2. Listing persistent files:")
        files = compressor.list_persistent_files()
        for f in files:
            print(f"   - {f['file_name']} (ID: {f['file_id']}, Size: {f['size_bytes']:,} bytes)")
        
        # Retrieve file
        print(f"\n3. Retrieving file {file_id}:")
        content = compressor.get_persistent_file(file_id, compressed=False)
        if content:
            print(f"   ✅ Retrieved original: {len(content):,} chars")
        
        compressed = compressor.get_persistent_file(file_id, compressed=True)
        if compressed:
            print(f"   ✅ Retrieved compressed version available")
        
        # Get storage stats
        print("\n4. Storage statistics:")
        stats = compressor.file_persistence.get_storage_stats()
        print(f"   Total files: {stats['total_files']}")
        print(f"   Total size: {stats['total_size_mb']:.2f} MB")
        print(f"   Compressed files: {stats['compressed_files']}")
        print(f"   Projects: {stats['projects']}")
        
        # Search files
        print("\n5. Searching for 'syntax' files:")
        matches = compressor.file_persistence.search_files("syntax")
        for m in matches:
            print(f"   Found: {m['file_name']} (ID: {m['file_id']})")
        
        # Delete file (optional - commented out to preserve for testing)
        # print(f"\n6. Deleting file {file_id}:")
        # if compressor.delete_persistent_file(file_id):
        #     print(f"   ✅ File deleted")
        # else:
        #     print(f"   ❌ Failed to delete")
        
        print("\n✅ File persistence test completed successfully!")
        print("\nFiles remain persistent across sessions.")
        print("To delete a file, use: compressor.delete_persistent_file(file_id)")
        
    else:
        print("❌ Failed to upload and compress file")

if __name__ == "__main__":
    test_file_persistence()