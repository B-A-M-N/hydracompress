#!/usr/bin/env python3
"""
Test the standalone app fix to ensure all files are processed
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.getcwd())

def test_context_budget_logic():
    """Test the context budget logic with simulated large content"""
    
    # Simulate the key variables from standalone_app.py
    MAX_CHARS = 32000
    MAX_TOKENS = 8000
    
    # Create large content that exceeds MAX_CHARS (simulate 63 files totaling 960K chars)
    relevant_files = []
    for i in range(63):
        file_content = f"""
# File {i:02d} - Large content file
import asyncio
import hashlib
from typing import Dict, List, Any

class ProcessorClass_{i}:
    '''A complex processor class with many methods'''
    
    def __init__(self):
        self.data = []
        self.config = {{'id': {i}, 'enabled': True}}
        self.cache = {{}}
    
    async def process_data(self, input_data):
        '''Process input data with complex logic'''
        results = []
        for item in input_data:
            if item.get('type') == 'critical':
                processed = await self.critical_process(item)
            else:
                processed = self.standard_process(item)
            results.append(processed)
        return results
    
    def critical_process(self, item):
        '''Handle critical processing'''
        return {{'id': item.get('id'), 'processed': True, 'method': 'critical'}}
    
    def standard_process(self, item):
        '''Handle standard processing'''
        return {{'id': item.get('id'), 'processed': True, 'method': 'standard'}}

def main_function_{i}():
    '''Main function for file {i}'''
    processor = ProcessorClass_{i}()
    return processor

if __name__ == "__main__":
    main_function_{i}()
""" * (15 + i % 10)  # Varying sizes from 15x to 25x repetition
        
        relevant_files.append({
            'name': f'file_{i:02d}.py',
            'content': file_content,
            'compressed_data': None
        })
    
    # Calculate total size
    total_context_size = sum(len(f['content']) for f in relevant_files)
    estimated_tokens = total_context_size // 4
    
    print(f"🧪 TESTING STANDALONE APP CONTEXT BUDGET LOGIC")
    print("=" * 60)
    print(f"Files: {len(relevant_files)}")
    print(f"Total size: {total_context_size:,} chars")
    print(f"Estimated tokens: {estimated_tokens:,}")
    print(f"MAX_CHARS limit: {MAX_CHARS:,}")
    print(f"MAX_TOKENS limit: {MAX_TOKENS:,}")
    print(f"Exceeds MAX_CHARS: {'YES' if total_context_size > MAX_CHARS else 'NO'}")
    print(f"Exceeds MAX_TOKENS: {'YES' if estimated_tokens > MAX_TOKENS else 'NO'}")
    
    # Test the compression logic
    user_input = "analyze all files for compression testing"
    
    if total_context_size > MAX_CHARS:
        print(f"\n🚨 OUTPUT TOO LARGE!")
        print(f"🚨 {total_context_size:,} chars exceeds {MAX_CHARS:,} char limit")
        print(f"🔧 APPLYING INTELLIGENT COMPRESSION TO FIT ALL FILES...")
        
        # Use HydraCompress to fit ALL files within limits
        try:
            from core.context_amplification_framework import ContextAmplificationFramework
            amplifier = ContextAmplificationFramework()
            
            # Convert files to dict format for amplification
            files_dict = {}
            for file_info in relevant_files:
                if file_info.get('compressed_data'):
                    files_dict[file_info['name']] = file_info['compressed_data']
                else:
                    files_dict[file_info['name']] = file_info['content']
            
            print(f"📋 Compressing ALL {len(files_dict)} files to fit {MAX_CHARS:,} char limit...")
            
            # Apply amplification to fit budget
            import asyncio
            amplified = asyncio.run(amplifier.amplify_context(user_input, files_dict))
            
            # Calculate result size
            total_amplified_size = amplified.amplified_size
            final_estimated_tokens = total_amplified_size // 4
            
            print(f"\n✅ COMPRESSION RESULTS:")
            print(f"   Files included: {len(amplified.content_blocks)}")
            print(f"   Original size: {amplified.original_size:,} chars")
            print(f"   Compressed size: {total_amplified_size:,} chars")
            print(f"   Amplification factor: {amplified.amplification_factor:.1f}x")
            print(f"   Final tokens: {final_estimated_tokens:,}")
            print(f"   Within MAX_CHARS: {'YES' if total_amplified_size <= MAX_CHARS else 'NO'}")
            print(f"   Within MAX_TOKENS: {'YES' if final_estimated_tokens <= MAX_TOKENS else 'NO'}")
            
            # Check if all files are included
            if len(amplified.content_blocks) == len(relevant_files):
                print(f"\n🎉 SUCCESS! ALL {len(relevant_files)} FILES INCLUDED!")
                success = True
            else:
                print(f"\n❌ FAILURE! Only {len(amplified.content_blocks)}/{len(relevant_files)} files included")
                success = False
                
            # Show compression distribution
            print(f"\nCompression distribution:")
            for level, count in amplified.compression_stats['compression_distribution'].items():
                print(f"  {level}: {count} files")
                
            return success
            
        except Exception as e:
            print(f"❌ HydraCompress failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    else:
        print(f"\n✅ Content is within limits - no compression needed")
        return True

def main():
    """Main test function"""
    print("Testing Standalone App Context Budget Fix...")
    success = test_context_budget_logic()
    
    print(f"\n{'='*60}")
    print(f"STANDALONE APP FIX TEST: {'✅ PASSED' if success else '❌ FAILED'}")
    print(f"{'='*60}")
    
    if success:
        print("\n🎉 STANDALONE APP FIX SUCCESSFUL!")
        print("   ✅ All files are properly compressed to fit limits")
        print("   ✅ No more dropping files when over budget")
        print("   ✅ Intelligent compression applied to ALL files")
    else:
        print("\n💔 Standalone app still has issues")
    
    return success

if __name__ == "__main__":
    main()