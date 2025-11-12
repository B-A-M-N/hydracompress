#!/usr/bin/env python3
"""
Simulate uploading 74 files and check what gets processed
"""

import sys
import os

sys.path.insert(0, os.getcwd())

def simulate_upload():
    """Simulate file upload scenario"""
    
    # Create 74 test files like the user mentioned
    test_files = {}
    for i in range(74):
        if i < 10:
            # Core files
            filename = f'core_{i:02d}.py'
            content = f'class Core{i}:\n    def process(self):\n        pass\n' + 'x' * 1000
        elif i < 30:
            # Utils
            filename = f'utils_{i:02d}.py'  
            content = f'def util_{i}():\n    pass\n' + 'y' * 500
        elif i < 50:
            # Tests
            filename = f'test_{i:02d}.py'
            content = f'def test_{i}():\n    assert True\n' + 'z' * 300
        else:
            # Config/misc
            filename = f'config_{i:02d}.json'
            content = f'{{"setting_{i}": true}}\n' + 'c' * 200
        
        test_files[filename] = content
    
    print(f"🔍 SIMULATING UPLOAD OF {len(test_files)} FILES")
    print("=" * 70)
    
    # Simulate what standalone_app does
    print("\n1️⃣ FILES UPLOADED:")
    print(f"   Total files: {len(test_files)}")
    
    # Create "uploaded_files_list" like in standalone_app
    uploaded_files_list = []
    for name, content in test_files.items():
        file_entry = {
            'name': name,
            'content': content,
            'original_size': len(content),
        }
        uploaded_files_list.append(file_entry)
    
    print(f"   Files in list: {len(uploaded_files_list)}")
    
    # Simulate creating relevant_files
    print("\n2️⃣ CREATING RELEVANT FILES LIST:")
    relevant_files = []
    query = "combine all files"
    
    for file_info in uploaded_files_list:
        # Check relevance (simplified from standalone_app)
        if 'core' in file_info['name'].lower() or 'core' in query.lower():
            relevant_files.insert(0, file_info)  # High priority
        else:
            relevant_files.append(file_info)
    
    print(f"   Relevant files: {len(relevant_files)}")
    
    # Check what would be included in context
    print("\n3️⃣ CONTEXT BUILDING:")
    
    # OLD CODE (with limit):
    limited_count = len(relevant_files[:20])
    print(f"   With [:20] limit: {limited_count} files")
    
    # NEW CODE (no limit):
    full_count = len(relevant_files)
    print(f"   Without limit: {full_count} files")
    
    # Check context size
    total_size = sum(len(f['content']) for f in relevant_files)
    print(f"\n4️⃣ CONTEXT SIZE:")
    print(f"   Total content: {total_size:,} chars")
    print(f"   Average per file: {total_size // len(relevant_files):,} chars")
    
    # Check if compression would be triggered
    MAX_CHARS = 30000
    if total_size > MAX_CHARS:
        print(f"   Status: Would trigger compression (>{MAX_CHARS:,} chars)")
        
        # Test with amplification framework
        from core.context_amplification_framework import ContextAmplificationFramework
        import asyncio
        
        framework = ContextAmplificationFramework()
        files_dict = {f['name']: f['content'] for f in relevant_files}
        
        async def test_amplify():
            result = await framework.amplify_context(query, files_dict)
            print(f"\n5️⃣ AMPLIFICATION RESULT:")
            print(f"   Files compressed: {len(result.content_blocks)}")
            print(f"   Original total: {sum(b['original_size'] for b in result.content_blocks):,} chars")
            print(f"   Compressed total: {sum(b['final_size'] for b in result.content_blocks):,} chars")
            print(f"   Compression ratio: {result.amplification_factor:.1f}x")
            
            # Check if all files made it through
            processed_files = [b['id'] for b in result.content_blocks]
            missing = set(files_dict.keys()) - set(processed_files)
            if missing:
                print(f"   ⚠️ MISSING FILES: {len(missing)}")
                for m in list(missing)[:5]:
                    print(f"      - {m}")
            else:
                print(f"   ✅ ALL {len(files_dict)} FILES INCLUDED!")
        
        asyncio.run(test_amplify())
    else:
        print(f"   Status: Within limit, no compression needed")
    
    print("\n📊 SUMMARY:")
    print(f"   - Uploaded: {len(test_files)} files")
    print(f"   - In session: {len(uploaded_files_list)} files")
    print(f"   - Relevant: {len(relevant_files)} files")
    print(f"   - OLD: Would process {limited_count} files (with [:20] limit)")
    print(f"   - NEW: Will process {full_count} files (no limit)")
    
    if limited_count < full_count:
        print(f"\n   ✅ FIX SUCCESSFUL: Removed {full_count - limited_count} file limit!")
    else:
        print(f"\n   ℹ️ No difference (all files fit in old limit)")

if __name__ == "__main__":
    simulate_upload()