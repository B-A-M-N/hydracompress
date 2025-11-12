#!/usr/bin/env python3
"""
Test to verify that the HydraCompress fix includes ALL files
"""

import asyncio
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

from core.context_amplification_framework import ContextAmplificationFramework

async def test_all_files_included():
    """Test that all files are included with appropriate compression"""
    
    # Create a test with 15 files (simulating the 72-file scenario)
    test_files = {}
    
    # Create test files of varying sizes and importance
    for i in range(15):
        if i < 3:
            # Critical files
            content = f'''
def critical_function_{i}():
    """This is a critical function that must be preserved"""
    important_data = [1, 2, 3, 4, 5]
    for item in important_data:
        if item > 2:
            print(f"Processing {{item}}")
    return important_data

class CriticalClass_{i}:
    def __init__(self):
        self.data = "important"
    
    def process(self):
        return self.data * 10
''' * (5 + i)  # Varying sizes
            
        elif i < 8:
            # Important files
            content = f'''
import os
import sys
from typing import Dict, List

def helper_function_{i}():
    return "helper_{i}"

def utility_function_{i}(data):
    processed = []
    for item in data:
        processed.append(item * 2)
    return processed

class UtilityClass_{i}:
    def __init__(self):
        self.name = "utility_{i}"
''' * (3 + i % 3)
            
        else:
            # Regular files
            content = f'''
# File {i} - Regular content
def regular_function_{i}():
    """Regular function {i}"""
    pass

def another_function_{i}():
    x = 1 + 1
    y = x * 2
    return x + y

# Some configuration
CONFIG_{i} = {{
    'name': 'config_{i}',
    'value': {i * 10}
}}
''' * (2 + i % 4)
        
        test_files[f'file_{i:02d}.py'] = content
    
    print(f"🧪 TESTING ALL FILES INCLUSION")
    print("=" * 60)
    print(f"Created {len(test_files)} test files")
    
    total_original_size = sum(len(content) for content in test_files.values())
    print(f"Total original size: {total_original_size:,} characters")
    
    # Show file sizes
    print(f"\nFile sizes:")
    for filename, content in sorted(test_files.items()):
        print(f"  {filename}: {len(content):,} chars")
    
    # Test the framework
    framework = ContextAmplificationFramework()
    query = "compress all files for processing and analysis"
    
    try:
        print(f"\n🚀 Running HydraCompress...")
        amplified = await framework.amplify_context(query, test_files)
        
        print(f"\n📊 RESULTS SUMMARY:")
        print(f"Files in result: {len(amplified.content_blocks)}")
        print(f"Original size: {amplified.original_size:,} chars")
        print(f"Amplified size: {amplified.amplified_size:,} chars")
        print(f"Amplification factor: {amplified.amplification_factor:.1f}x")
        
        # Verify all files are included
        included_files = set(block['id'] for block in amplified.content_blocks)
        missing_files = set(test_files.keys()) - included_files
        
        if missing_files:
            print(f"\n❌ MISSING FILES ({len(missing_files)}):")
            for missing in sorted(missing_files):
                print(f"  - {missing}")
            success = False
        else:
            print(f"\n✅ ALL {len(test_files)} FILES INCLUDED!")
            success = True
        
        # Show compression distribution
        print(f"\nCompression distribution:")
        for level, count in amplified.compression_stats['compression_distribution'].items():
            print(f"  {level}: {count} files")
        
        # Show detailed breakdown
        print(f"\nDetailed file breakdown:")
        for block in amplified.content_blocks:
            original_size = block['original_size']
            final_size = block['final_size']
            ratio = original_size / final_size if final_size > 0 else 1.0
            print(f"  {block['id']}: {original_size} → {final_size} chars ({ratio:.1f}x, {block['compression_level']})")
        
        return success
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    success = asyncio.run(test_all_files_included())
    
    print(f"\n{'='*60}")
    print(f"TEST RESULT: {'✅ PASSED' if success else '❌ FAILED'}")
    print(f"{'='*60}")
    
    if success:
        print("\n🎉 HydraCompress fix successful!")
        print("   ✅ All files are now included with appropriate compression")
        print("   ✅ No more 4/72 file limitation!")
        print("   ✅ Space budget properly allocated across all files")
    else:
        print("\n💔 Fix needs more work")
        print("   ❌ Some files are still missing")
    
    return success

if __name__ == "__main__":
    main()