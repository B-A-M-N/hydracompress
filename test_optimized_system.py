#!/usr/bin/env python3
"""
Test the fully optimized HydraCompress system
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression
from core.optimized_compression_engine import OptimizedCompressionEngine

async def test_optimized_system():
    print("="*60)
    print("TESTING FULLY OPTIMIZED HYDRACOMPRESS")
    print("="*60)
    
    # Create test files with various sizes
    test_files = {}
    
    # Small files (critical)
    for i in range(10):
        test_files[f'core_{i}.py'] = f'''
import asyncio
from typing import Dict, List
from dataclasses import dataclass

@dataclass
class Core{i}:
    """Core component {i}"""
    name: str = "core_{i}"
    version: str = "1.0.0"
    
    def __init__(self):
        self.initialized = True
        self.components = []
        
    async def initialize(self):
        """Initialize core component"""
        await asyncio.sleep(0.1)
        self.components = ["sub1", "sub2", "sub3"]
        return True
        
    def process(self, data: Dict) -> Dict:
        """Process incoming data"""
        result = {{
            "status": "success",
            "processed_by": self.name,
            "timestamp": "2024-01-01"
        }}
        return result
'''
    
    # Medium files (supporting)
    for i in range(20):
        test_files[f'module_{i}.py'] = f'''
import logging
from typing import Optional, List, Dict
from abc import ABC, abstractmethod

class Module{i}(ABC):
    """Module {i} implementation"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {{}}
        self.logger = logging.getLogger(__name__)
        self.cache = {{}}
        self.state = "initialized"
        
    @abstractmethod
    def process(self, data: any) -> any:
        """Process data - must be implemented"""
        pass
        
    def validate(self, data: any) -> bool:
        """Validate input data"""
        if not data:
            self.logger.warning("Empty data received")
            return False
        
        if isinstance(data, dict):
            required_keys = ["id", "type", "content"]
            for key in required_keys:
                if key not in data:
                    self.logger.error(f"Missing required key: {{key}}")
                    return False
        
        return True
        
    def transform(self, data: any) -> any:
        """Transform data according to rules"""
        if isinstance(data, str):
            return data.upper()
        elif isinstance(data, list):
            return [self.transform(item) for item in data]
        elif isinstance(data, dict):
            return {{k: self.transform(v) for k, v in data.items()}}
        else:
            return data
            
    def reset(self):
        """Reset to initial state"""
        self.cache.clear()
        self.state = "initialized"
        self.logger.info("Module reset completed")
'''
    
    # Large files (reference)
    for i in range(10):
        test_files[f'utility_{i}.py'] = f'''
import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

class Utility{i}:
    """Utility class {i} with helper functions"""
    
    @staticmethod
    def read_file(path: Union[str, Path]) -> str:
        """Read file contents"""
        with open(path, 'r') as f:
            return f.read()
            
    @staticmethod
    def write_file(path: Union[str, Path], content: str):
        """Write content to file"""
        with open(path, 'w') as f:
            f.write(content)
            
    @staticmethod
    def parse_json(json_str: str) -> Dict:
        """Parse JSON string"""
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {{e}}")
            return {{}}
            
    @staticmethod
    def format_timestamp(ts: Optional[float] = None) -> str:
        """Format timestamp"""
        if ts is None:
            ts = time.time()
        return datetime.fromtimestamp(ts).isoformat()
        
    @staticmethod
    def validate_path(path: Union[str, Path]) -> bool:
        """Validate if path exists"""
        return Path(path).exists()
        
    @staticmethod
    def create_directory(path: Union[str, Path]):
        """Create directory if not exists"""
        Path(path).mkdir(parents=True, exist_ok=True)
        
    @classmethod
    def get_system_info(cls) -> Dict:
        """Get system information"""
        return {{
            "platform": sys.platform,
            "python_version": sys.version,
            "cwd": os.getcwd(),
            "path": sys.path[:3]
        }}
''' * 3  # Make reference files larger
    
    # Test different task types
    tasks = [
        ("generate a REST API", "generate"),
        ("debug the authentication flow", "debug"),
        ("analyze the architecture", "analyze")
    ]
    
    compressor = TaskOptimizedCompression()
    engine = OptimizedCompressionEngine()
    
    for query, task_type in tasks:
        print(f"\n{'='*60}")
        print(f"Testing: {task_type.upper()} - '{query}'")
        print(f"{'='*60}")
        
        result = await compressor.amplify_context(query, test_files)
        
        # Analyze results
        print(f"\n📊 Results:")
        print(f"   Files: {len(test_files)}")
        print(f"   Compression: {result.amplification_factor:.1f}x")
        if hasattr(result, 'estimated_tokens'):
            print(f"   Tokens: {result.estimated_tokens:,} / 31,500")
        else:
            print(f"   Token estimate not available")
        
        # Check compression levels
        levels = {}
        for block in result.content_blocks:
            level = block.get('compression_level', 'unknown')
            levels[level] = levels.get(level, 0) + 1
        
        print(f"\n📈 Compression Distribution:")
        for level, count in sorted(levels.items()):
            print(f"   {level}: {count} files")
        
        # Check for patterns
        import re
        all_content = "".join(block.get('compressed', '') for block in result.content_blocks)
        patterns = re.findall(r'@[A-Z]+\d+', all_content)
        escaped = re.findall(r'AT_[A-Z]+\d+', all_content)
        
        print(f"\n🔍 Pattern Analysis:")
        print(f"   Unexpanded patterns: {len(set(patterns))}")
        print(f"   Escaped patterns: {len(set(escaped))}")
        
        if patterns:
            print(f"   ❌ Found unexpanded: {list(set(patterns))[:5]}")
        else:
            print(f"   ✅ All patterns expanded!")
        
        if escaped:
            print(f"   ❌ Found escaped: {list(set(escaped))[:5]}")
        else:
            print(f"   ✅ No escaped patterns!")
        
        # Test dynamic budget calculation
        file_counts = {
            'critical': 10,
            'supporting': 20, 
            'reference': 10
        }
        
        budget = engine.calculate_dynamic_budget(file_counts, task_type)
        
        print(f"\n💰 Dynamic Budget Allocation:")
        for category, details in budget.items():
            per_file = details.get('per_file', 0)
            compression = details.get('compression', 'unknown')
            print(f"   {category}: {per_file:,} chars/file ({compression})")
        
        # Validate compression quality
        quality_results = []
        for block in result.content_blocks[:3]:  # Check first 3 files
            compressed = block.get('compressed', '')
            original_size = block.get('original_size', 1)
            level = block.get('compression_level', 'unknown')
            
            quality = engine.validate_compression_quality(
                compressed, 
                'x' * original_size,  # Mock original
                level
            )
            quality_results.append(quality['acceptable'])
        
        print(f"\n✅ Quality Validation:")
        print(f"   Acceptable: {sum(quality_results)}/{len(quality_results)} files")
    
    print("\n" + "="*60)
    print("✨ OPTIMIZATION TESTING COMPLETE!")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_optimized_system())