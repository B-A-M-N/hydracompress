#!/usr/bin/env python3
"""
Test generation-optimized compression
Verify that code generation tasks preserve implementations
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_generation_compression():
    """Test that generation tasks get appropriate compression"""
    
    print("🧪 TESTING GENERATION-OPTIMIZED COMPRESSION")
    print("=" * 70)
    
    # Create realistic codebase
    test_files = {}
    
    # Critical files with full implementations
    test_files['hydracompress.py'] = """
import os
import json
import hashlib
from typing import Dict, List, Optional
import numpy as np

class HydraCompress:
    '''Main compression engine with full implementation'''
    
    def __init__(self, config_path: str = None):
        self.config = self.load_config(config_path)
        self.pattern_dictionary = {}
        self.compression_cache = {}
        
    def load_config(self, path: str) -> Dict:
        if path and os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        return {
            'compression_level': 'standard',
            'max_patterns': 1000,
            'cache_enabled': True
        }
    
    def compress(self, content: str, level: str = 'standard') -> Dict:
        '''Compress content with pattern extraction'''
        # Check cache first
        content_hash = hashlib.md5(content.encode()).hexdigest()
        if content_hash in self.compression_cache:
            return self.compression_cache[content_hash]
        
        # Extract patterns
        patterns = self.extract_patterns(content)
        
        # Apply compression
        compressed = content
        for pattern, replacement in patterns.items():
            if len(pattern) > 20:  # Only compress substantial patterns
                compressed = compressed.replace(pattern, replacement)
                self.pattern_dictionary[replacement] = pattern
        
        result = {
            'compressed': compressed,
            'patterns': len(patterns),
            'ratio': len(content) / len(compressed) if compressed else 1.0,
            'original_size': len(content)
        }
        
        # Cache result
        if self.config.get('cache_enabled'):
            self.compression_cache[content_hash] = result
        
        return result
    
    def extract_patterns(self, content: str) -> Dict:
        '''Extract reusable patterns from content'''
        patterns = {}
        lines = content.split('\\n')
        
        # Find repeated lines
        line_counts = {}
        for line in lines:
            if line.strip():
                line_counts[line] = line_counts.get(line, 0) + 1
        
        # Create patterns for repeated content
        pattern_id = 0
        for line, count in line_counts.items():
            if count > 2 and len(line) > 10:
                patterns[line] = f"@P{pattern_id}"
                pattern_id += 1
        
        return patterns
    
    def decompress(self, compressed: str, patterns: Dict = None) -> str:
        '''Decompress content using patterns'''
        if patterns is None:
            patterns = self.pattern_dictionary
        
        decompressed = compressed
        for replacement, pattern in patterns.items():
            decompressed = decompressed.replace(replacement, pattern)
        
        return decompressed
"""
    
    # Supporting modules
    for i in range(10):
        test_files[f'module_{i}.py'] = f'''
class Module{i}:
    """Module {i} with some implementation"""
    
    def __init__(self):
        self.id = {i}
        self.data = []
    
    def process(self, input_data):
        """Process input data"""
        result = []
        for item in input_data:
            processed = self.transform(item)
            result.append(processed)
        return result
    
    def transform(self, item):
        """Transform single item"""
        return item * {i + 1}
'''
    
    # Test files
    for i in range(5):
        test_files[f'test_{i}.py'] = f'''
import unittest
from module_{i} import Module{i}

class TestModule{i}(unittest.TestCase):
    def test_process(self):
        module = Module{i}()
        result = module.process([1, 2, 3])
        self.assertEqual(len(result), 3)
'''
    
    # Test with generation query
    from core.generation_optimized_compression import GenerationOptimizedCompression
    
    compressor = GenerationOptimizedCompression()
    await compressor.initialize()
    
    result = await compressor.amplify_context(
        "generate a monoscript combining all modules",
        test_files
    )
    
    print(f"\n📊 COMPRESSION RESULTS:")
    print(f"   Files: {len(test_files)}")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    print(f"   Compression ratio: {result.amplification_factor:.1f}x")
    print(f"   Estimated tokens: {result.amplified_size // 4:,}")
    
    # Check compression distribution
    stats = result.compression_stats
    print(f"\n📦 Compression Distribution:")
    print(f"   Light (full code): {stats.get('light_compression', 0)} files")
    print(f"   Moderate (signatures): {stats.get('moderate_compression', 0)} files")
    print(f"   Heavy (structure): {stats.get('heavy_compression', 0)} files")
    
    # Verify critical file preservation
    critical_block = next((b for b in result.content_blocks if 'hydracompress' in b['id'].lower()), None)
    if critical_block:
        print(f"\n🎯 Critical File Analysis (hydracompress.py):")
        print(f"   Original: {critical_block['original_size']} chars")
        print(f"   Compressed: {critical_block['final_size']} chars")
        print(f"   Ratio: {critical_block['compression_ratio']:.1f}x")
        
        # Check for actual implementation
        compressed_content = critical_block['compressed']
        has_impl = all(keyword in compressed_content for keyword in 
                      ['def compress', 'def extract_patterns', 'def decompress'])
        
        if has_impl:
            print("   ✅ Implementation preserved!")
        else:
            print("   ❌ Implementation missing!")
    
    # Check average chars per block
    avg_chars = result.amplified_size / len(result.content_blocks)
    print(f"\n📈 Quality Metrics:")
    print(f"   Average chars per block: {avg_chars:.1f}")
    print(f"   Has implementations: {stats.get('has_implementations', False)}")
    
    # Success criteria
    success = True
    
    # Should have reasonable compression (not over-compressed)
    if result.amplification_factor > 15:
        print(f"   ⚠️ Over-compressed at {result.amplification_factor:.1f}x")
        success = False
    elif result.amplification_factor <= 10:
        print(f"   ✅ Good compression at {result.amplification_factor:.1f}x")
    
    # Should have good chars per block (not 17!)
    if avg_chars < 50:
        print(f"   ⚠️ Too compressed: only {avg_chars:.1f} chars per block")
        success = False
    else:
        print(f"   ✅ Good detail: {avg_chars:.1f} chars per block")
    
    # Should preserve implementations
    if not stats.get('has_implementations'):
        print("   ⚠️ No implementations preserved")
        success = False
    
    # Cleanup
    await compressor.storage.close()
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_generation_compression())
    if success:
        print("\n✅ GENERATION COMPRESSION WORKING CORRECTLY!")
    else:
        print("\n❌ Generation compression needs adjustment")
        sys.exit(1)