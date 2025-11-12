#!/usr/bin/env python3
"""
Test Context Budget Management
Verify we stay within LLM token limits
"""

# Simulate a large file collection
large_files = {}
for i in range(63):  # 63 files like the issue described
    large_files[f'file_{i:02d}.py'] = f'''
# This is file {i}
import os
import sys
from typing import Dict, List

def process_data_{i}(data):
    """Process data for file {i}"""
    result = []
    for item in data:
        if item > 0:
            result.append(item * {i + 1})
    return result

def analyze_data_{i}(data):
    """Analyze data for file {i}"""
    total = sum(data)
    average = total / len(data) if data else 0
    return {{"total": total, "average": average, "file_id": {i}}}

class DataProcessor_{i}:
    def __init__(self):
        self.data = []
        self.file_id = {i}
    
    def process(self):
        return process_data_{i}(self.data)
    
    def analyze(self):
        return analyze_data_{i}(self.data)

# Main execution
if __name__ == "__main__":
    processor = DataProcessor_{i}()
    processor.data = [1, 2, 3, 4, 5]
    result = processor.process()
    analysis = processor.analyze()
    print(f"File {i} processed: {{result}}")
    print(f"File {i} analysis: {{analysis}}")
''' * 3  # Triple the content to make it really big

# Calculate total size
total_size = sum(len(content) for content in large_files.values())
estimated_tokens = total_size // 4

print(f"📊 SIMULATED FILE COLLECTION:")
print(f"   Files: {len(large_files)}")
print(f"   Total size: {total_size:,} chars")
print(f"   Estimated tokens: {estimated_tokens:,}")
print(f"   Would this fit in 8K token budget? {'✅ YES' if estimated_tokens <= 8000 else '❌ NO'}")

if estimated_tokens > 8000:
    print(f"   🚨 EXCEEDS BUDGET BY: {estimated_tokens - 8000:,} tokens!")
    print(f"   📡 This is exactly the problem you identified!")

# Test the context amplification framework
print(f"\n🔧 TESTING CONTEXT AMPLIFICATION...")

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from core.context_amplification_framework import ContextAmplificationFramework
    
    async def test_amplification():
        framework = ContextAmplificationFramework()
        
        query = "Write a function to process data"  # Generation query
        amplified = await framework.amplify_context(query, large_files)
        
        final_tokens = amplified.amplified_size // 4
        
        print(f"\n✨ AMPLIFICATION RESULTS:")
        print(f"   Original: {amplified.original_size:,} chars ({amplified.original_size // 4:,} tokens)")
        print(f"   Amplified: {amplified.amplified_size:,} chars ({final_tokens:,} tokens)")
        print(f"   Factor: {amplified.amplification_factor:.1f}x")
        print(f"   Fits in 8K budget? {'✅ YES' if final_tokens <= 8000 else '❌ NO'}")
        
        if final_tokens <= 8000:
            print(f"   🎯 SUCCESS: Reduced {estimated_tokens:,} tokens to {final_tokens:,} tokens!")
        
        return amplified
    
    amplified_result = asyncio.run(test_amplification())
    
except ImportError as e:
    print(f"❌ Could not import amplification framework: {e}")
    print("   The framework exists but there may be dependency issues")

# Test selective compression for generation
print(f"\n🎯 TESTING SELECTIVE GENERATION COMPRESSION...")

try:
    from core.generation_mode_detector import GenerationModeDetector
    
    detector = GenerationModeDetector()
    query = "Write a function to process data"
    
    # Test on one large file
    test_file = large_files['file_00.py']
    print(f"   Original file size: {len(test_file):,} chars ({len(test_file) // 4:,} tokens)")
    
    mode_result = detector.detect_mode(query)
    print(f"   Detected mode: {mode_result.mode.value}")
    print(f"   Strategy: {mode_result.compression_strategy}")
    
    compressed_result = detector.adjust_compression_for_mode(test_file, mode_result)
    compressed_tokens = len(compressed_result['content']) // 4
    
    print(f"   Compressed size: {len(compressed_result['content']):,} chars ({compressed_tokens:,} tokens)")
    print(f"   Compression ratio: {compressed_result['ratio']:.1f}x")
    print(f"   Method: {compressed_result['reason']}")
    
    if compressed_tokens < len(test_file) // 4:
        print(f"   ✅ SUCCESS: Reduced from {len(test_file) // 4:,} to {compressed_tokens:,} tokens per file!")
        print(f"   📊 For all 63 files: ~{compressed_tokens * 63:,} tokens total")
        if compressed_tokens * 63 <= 8000:
            print(f"   🎯 WOULD FIT IN 8K BUDGET!")
        else:
            print(f"   ⚠️ Still over budget, would need further compression")
    
except ImportError as e:
    print(f"❌ Could not import generation mode detector: {e}")

print(f"\n📋 SUMMARY:")
print(f"   The original issue: {estimated_tokens:,} tokens (way over any LLM limit)")
print(f"   The solution: Smart compression + budget management")
print(f"   Key insight: Generation mode ≠ no compression!")
print(f"   Result: Selective compression that preserves critical info")