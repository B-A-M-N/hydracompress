#!/usr/bin/env python3
"""
Test that compression is actually working with storage optimization
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_compression():
    """Test that we get actual compression, not 1.0x"""
    
    print("🔬 TESTING ACTUAL COMPRESSION")
    print("=" * 70)
    
    # Create realistic test files with compressible content
    test_files = {}
    for i in range(10):
        test_files[f'component_{i}.py'] = f"""
# Component {i} - Large file with lots of redundancy
import os
import sys
import json
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Configuration:
    '''Configuration class for component {i}'''
    name: str = "component_{i}"
    version: str = "1.0.0"
    debug: bool = False
    max_retries: int = 3
    timeout: int = 30
    buffer_size: int = 1024
    cache_enabled: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        '''Convert configuration to dictionary'''
        return {{
            'name': self.name,
            'version': self.version,
            'debug': self.debug,
            'max_retries': self.max_retries,
            'timeout': self.timeout,
            'buffer_size': self.buffer_size,
            'cache_enabled': self.cache_enabled
        }}

class Component{i}:
    '''Main component class with lots of boilerplate'''
    
    def __init__(self, config: Optional[Configuration] = None):
        '''Initialize component with configuration'''
        self.config = config or Configuration()
        self.data = {{}}
        self.cache = defaultdict(list)
        self.initialized = False
        logger.info(f"Initializing {{self.config.name}}")
    
    def process_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        '''Process input data and return results'''
        logger.debug(f"Processing data: {{input_data}}")
        
        # Validate input
        if not input_data:
            raise ValueError("Input data cannot be empty")
        
        # Process each item
        results = {{}}
        for key, value in input_data.items():
            # Apply transformation
            processed = self._transform(value)
            # Store in cache if enabled
            if self.config.cache_enabled:
                self.cache[key].append(processed)
            # Add to results
            results[key] = processed
        
        logger.info(f"Processed {{len(results)}} items")
        return results
    
    def _transform(self, value: Any) -> Any:
        '''Internal transformation method'''
        # Simulate complex transformation
        if isinstance(value, str):
            return value.upper()
        elif isinstance(value, int):
            return value * 2
        elif isinstance(value, list):
            return [self._transform(v) for v in value]
        else:
            return value
    
    def validate(self) -> bool:
        '''Validate component state'''
        return self.initialized and self.config is not None

# Export configuration
DEFAULT_CONFIG = Configuration()
"""
    
    # Test with storage-optimized amplification
    print("\n📦 Testing Storage-Optimized Compression:")
    from core.amplification_with_storage import StorageOptimizedAmplification
    
    amplifier = StorageOptimizedAmplification()
    await amplifier.initialize()
    
    # First run - should compress
    result = await amplifier.amplify_context("compress all files", test_files)
    
    print(f"\n📊 RESULTS:")
    print(f"   Files: {len(test_files)}")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    print(f"   Compression ratio: {result.amplification_factor:.1f}x")
    
    # Check if we got real compression
    if result.amplification_factor > 2.0:
        print(f"   ✅ SUCCESS: Got {result.amplification_factor:.1f}x compression!")
        success = True
    else:
        print(f"   ❌ FAILURE: Only {result.amplification_factor:.1f}x compression")
        success = False
    
    # Check individual blocks
    print(f"\n📦 Block Analysis:")
    for i, block in enumerate(result.content_blocks[:3]):
        orig = block.get('original_size', 0)
        comp = block.get('final_size', len(block['compressed']))
        ratio = orig / comp if comp > 0 else 1.0
        print(f"   Block {i}: {orig:,} → {comp:,} chars ({ratio:.1f}x)")
    
    # Cleanup
    await amplifier.storage.close()
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_compression())
    if not success:
        print("\n⚠️ Compression not working as expected")
        sys.exit(1)