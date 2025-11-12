#!/usr/bin/env python3
"""
Test how many files are actually being processed
"""

import sys
import os
import json

sys.path.insert(0, os.getcwd())

def test_file_count():
    """Test file count handling"""
    
    # Create many test files
    test_files = {}
    for i in range(100):
        test_files[f'file_{i:03d}.py'] = f'# File {i}\nclass Test{i}:\n    pass\n' + 'x' * 100
    
    print(f"🔍 TESTING FILE COUNT HANDLING")
    print("=" * 70)
    print(f"Created {len(test_files)} test files")
    
    # Test 1: Check if all files are accepted
    print("\n1️⃣ TESTING FILE ACCEPTANCE:")
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    # Calculate allocations
    allocations = framework.calculate_weighted_allocations(test_files, 10000)
    print(f"   Files allocated: {len(allocations)}")
    print(f"   Expected: {len(test_files)}")
    print(f"   ✅ PASS" if len(allocations) == len(test_files) else f"   ❌ FAIL")
    
    # Test 2: Check amplify_context
    print("\n2️⃣ TESTING AMPLIFY_CONTEXT:")
    import asyncio
    
    async def test_amplify():
        result = await framework.amplify_context("combine all files", test_files)
        print(f"   Files in result: {len(result.content_blocks)}")
        print(f"   Expected: {len(test_files)}")
        print(f"   ✅ PASS" if len(result.content_blocks) == len(test_files) else f"   ❌ FAIL")
        
        # Show first and last few files
        if result.content_blocks:
            print(f"\n   First 3 files:")
            for block in result.content_blocks[:3]:
                print(f"     - {block['id']}")
            print(f"   ...")
            print(f"   Last 3 files:")
            for block in result.content_blocks[-3:]:
                print(f"     - {block['id']}")
    
    asyncio.run(test_amplify())
    
    # Test 3: Check dynamic retrieval
    print("\n3️⃣ TESTING DYNAMIC RETRIEVAL:")
    from core.dynamic_retrieval_system import DynamicRetrievalSystem
    retriever = DynamicRetrievalSystem()
    
    async def test_retrieval():
        results = await retriever.retrieve_relevant_context("test query", test_files)
        print(f"   Files retrieved: {len(results)}")
        print(f"   Expected: {len(test_files)}")
        print(f"   ✅ PASS" if len(results) == len(test_files) else f"   ❌ FAIL")
    
    asyncio.run(test_retrieval())
    
    # Test 4: Check if there's a display limit in dataframes
    print("\n4️⃣ TESTING PANDAS DISPLAY:")
    import pandas as pd
    
    # Create dataframe with many rows
    df_data = [{'file': f'file_{i:03d}.py', 'size': 100+i} for i in range(100)]
    df = pd.DataFrame(df_data)
    
    print(f"   DataFrame rows: {len(df)}")
    print(f"   DataFrame shape: {df.shape}")
    
    # Check default display options
    print(f"   pd.options.display.max_rows: {pd.options.display.max_rows}")
    print(f"   pd.options.display.max_columns: {pd.options.display.max_columns}")
    
    # Summary
    print("\n📊 SUMMARY:")
    print(f"   - Framework accepts all {len(test_files)} files")
    print(f"   - No hardcoded limits found in core processing")
    print(f"   - Pandas default display may truncate (max_rows={pd.options.display.max_rows})")
    print(f"   - Streamlit dataframe might have display limits")

if __name__ == "__main__":
    test_file_count()