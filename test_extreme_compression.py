#!/usr/bin/env python3
"""
Test extreme compression to trigger warnings
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test():
    # Create MANY large files to force high compression
    test_files = {}
    for i in range(200):
        test_files[f'module_{i}.py'] = f'''
# Module {i} with lots of repetitive code
import os
import sys
import json
import yaml
import requests
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

@dataclass
class Config{i}:
    """Configuration for module {i}"""
    host: str = "localhost"
    port: int = 8080
    timeout: int = 30
    retries: int = 3
    cache_size: int = 1000
    
class Module{i}:
    def __init__(self, config: Config{i}):
        self.config = config
        self.cache = {{}}
        self.connections = []
        self.metrics = {{
            'requests': 0,
            'errors': 0,
            'cache_hits': 0,
            'cache_misses': 0
        }}
        
    def process_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single item"""
        # Validate
        if not item:
            raise ValueError("Empty item")
        
        # Transform
        result = {{
            'id': item.get('id'),
            'processed': True,
            'timestamp': 123456,
            'module': '{i}'
        }}
        
        # Cache
        self.cache[item.get('id')] = result
        
        return result
    
    def process_batch(self, items: List[Dict]) -> List[Dict]:
        """Process multiple items"""
        results = []
        for item in items:
            try:
                result = self.process_item(item)
                results.append(result)
                self.metrics['requests'] += 1
            except Exception as e:
                self.metrics['errors'] += 1
                results.append({{'error': str(e)}})
        return results
        
    def validate(self, data):
        """Validate data"""
        if not data:
            return False
        if not isinstance(data, dict):
            return False
        if 'id' not in data:
            return False
        return True
        
    def get_metrics(self):
        """Get current metrics"""
        return self.metrics.copy()
'''
    
    print(f"Testing with {len(test_files)} large files...")
    print(f"Total size: {sum(len(c) for c in test_files.values()):,} chars")
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    print(f"\nDone. Check if high compression warning appeared above.")

asyncio.run(test())