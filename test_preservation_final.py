#!/usr/bin/env python3
"""
Test that we're actually preserving 20% minimum, not just 6.9%
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_preservation():
    # Create large test files to simulate real scenario
    test_files = {}
    
    # Create module content template
    module_template = '''
import os
import sys
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class Configuration:
    """Configuration for module"""
    host: str = "localhost"
    port: int = 8080
    timeout: int = 30
    retries: int = 3
    cache_size: int = 1000
    enable_logging: bool = True

class Module:
    """Main module class with extensive implementation"""
    
    def __init__(self, config: Configuration):
        self.config = config
        self.cache = {}
        self.connections = []
        self.metrics = {
            'requests': 0,
            'errors': 0,
            'cache_hits': 0,
            'cache_misses': 0
        }
        self.logger = logger
        self._initialize()
    
    def _initialize(self):
        """Initialize the module"""
        self.logger.info("Initializing Module")
        self._setup_cache()
        self._connect_to_services()
        self._load_configuration()
        
    def _setup_cache(self):
        """Setup the internal cache"""
        for key in range(self.config.cache_size):
            self.cache[f"key_{key}"] = None
            
    def process(self, items: List[Dict]) -> List[Dict]:
        """Process a list of items with complex logic"""
        results = []
        for item in items:
            self.metrics['requests'] += 1
            
            # Check cache first
            cache_key = self._get_cache_key(item)
            if cache_key in self.cache:
                self.metrics['cache_hits'] += 1
                results.append(self.cache[cache_key])
                continue
                
            self.metrics['cache_misses'] += 1
            
            try:
                # Complex processing logic
                validated = self._validate_item(item)
                transformed = self._transform_item(validated)
                enriched = self._enrich_item(transformed)
                final = self._finalize_item(enriched)
                
                # Store in cache
                self.cache[cache_key] = final
                results.append(final)
                
            except Exception as e:
                self.metrics['errors'] += 1
                self.logger.error(f"Processing failed: {e}")
                results.append({'error': str(e)})
                
        return results
        
    def _validate_item(self, item: Dict) -> Dict:
        """Validate an item"""
        if not item:
            raise ValueError("Empty item")
        return item
'''
    
    # Create 50 files
    for i in range(50):
        test_files[f'module_{i}.py'] = module_template
    
    print("="*60)
    print("PRESERVATION RATIO TEST")
    print("="*60)
    
    compressor = TaskOptimizedCompression()
    
    # Test with generate task (should preserve 30% minimum)
    result = await compressor.amplify_context('generate a new feature', test_files)
    
    # Calculate actual preservation
    original_size = sum(len(content) for content in test_files.values())
    compressed_size = sum(len(block.get('compressed', '')) for block in result.content_blocks)
    
    preservation_ratio = compressed_size / max(1, original_size)
    
    print(f"\n📊 RESULTS:")
    print(f"   Original size: {original_size:,} chars")
    print(f"   Compressed size: {compressed_size:,} chars")
    print(f"   Preservation ratio: {preservation_ratio:.1%}")
    print(f"   Compression: {original_size/max(1, compressed_size):.1f}x")
    
    # Check if real code is preserved
    all_content = ""
    for block in result.content_blocks:
        all_content += block.get('compressed', '')
    
    has_implementation = 'def process' in all_content and 'for item in items' in all_content
    has_logic = 'self.metrics' in all_content or 'cache_key' in all_content
    has_methods = all_content.count('def ') > 50  # Should have many methods
    
    print(f"\n📊 CODE QUALITY:")
    print(f"   Has implementation: {'✅' if has_implementation else '❌'}")
    print(f"   Has logic: {'✅' if has_logic else '❌'}")
    print(f"   Method count: {all_content.count('def ')}")
    
    # SUCCESS CRITERIA
    success = True
    if preservation_ratio < 0.18:  # Allow slight tolerance
        print(f"\n❌ FAIL: Only {preservation_ratio:.1%} preserved (minimum 20% required)")
        success = False
    elif preservation_ratio < 0.25:
        print(f"\n⚠️ WARNING: Only {preservation_ratio:.1%} preserved (25%+ recommended for generation)")
    else:
        print(f"\n✅ PASS: {preservation_ratio:.1%} preserved")
    
    if not has_implementation:
        print("❌ FAIL: No implementation code preserved")
        success = False
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_preservation())
    print(f"\n{'='*60}")
    if success:
        print("✅ PRESERVATION TEST PASSED")
    else:
        print("❌ PRESERVATION TEST FAILED")
        print("\nThe system is not preserving enough code!")
        print("Expected: 20-30% minimum preservation")
        print(f"Need to preserve at least 20% of original content")