#!/usr/bin/env python3
"""
Test to verify HydraCompress handles 72 files properly
"""

import asyncio
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

from core.context_amplification_framework import ContextAmplificationFramework

async def test_72_files_scenario():
    """Test that 72 files are handled properly"""
    
    # Create 72 test files (simulating the actual scenario)
    test_files = {}
    
    # File categories and their typical sizes
    file_templates = [
        # Core engine files (large, critical)
        ("core/compression_engine.py", 5000, "critical"),
        ("core/pattern_extractor.py", 4500, "critical"), 
        ("core/hierarchical_compressor.py", 4000, "critical"),
        ("core/context_manager.py", 3500, "critical"),
        ("core/amplification_framework.py", 6000, "critical"),
        
        # Important utility files (medium)
        ("utils/file_handler.py", 2000, "important"),
        ("utils/tokenizer.py", 1800, "important"),
        ("config/settings.py", 1500, "important"),
        ("storage/database.py", 2500, "important"),
        ("models/embedding.py", 2200, "important"),
        
        # Standard files (smaller)
        ("tests/test_compression.py", 1200, "standard"),
        ("tests/test_patterns.py", 1100, "standard"),
        ("api/endpoints.py", 1000, "standard"),
        ("cli/commands.py", 900, "standard"),
        ("docs/readme.py", 800, "standard"),
    ]
    
    # Generate 72 files using templates and variations
    for i in range(72):
        template_idx = i % len(file_templates)
        template_path, base_size, category = file_templates[template_idx]
        
        # Create unique filename
        base_name = template_path.split('/')[-1].replace('.py', '')
        filename = f"{base_name}_{i:02d}.py"
        
        # Vary size based on index and category
        if category == "critical":
            size_factor = 1.0 + (i % 3) * 0.3  # 1.0x to 1.6x
            content_type = "complex"
        elif category == "important":
            size_factor = 0.8 + (i % 4) * 0.2  # 0.8x to 1.4x
            content_type = "medium"
        else:
            size_factor = 0.5 + (i % 5) * 0.2  # 0.5x to 1.3x
            content_type = "simple"
        
        target_size = int(base_size * size_factor)
        
        # Generate content based on type
        if content_type == "complex":
            content = f'''#!/usr/bin/env python3
"""
{filename} - Complex system component
Auto-generated for testing purposes
"""

import asyncio
import hashlib
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import numpy as np

@dataclass
class SystemComponent_{i}:
    """Component {i} for system processing"""
    name: str
    version: float
    config: Dict[str, Any]
    
class ComplexProcessor_{i}:
    """Complex processing system {i}"""
    
    def __init__(self):
        self.config = {{
            'max_size': {target_size},
            'compression_level': {i % 5 + 1},
            'enable_optimization': True
        }}
        self.cache = {{}}
        self.stats = {{'processed': 0, 'cached': 0}}
    
    async def process_data(self, data: List[Dict]) -> Dict:
        """Process complex data structures"""
        results = []
        for item in data:
            if item.get('type') == 'critical':
                processed = await self.critical_processing(item)
            elif item.get('type') == 'standard':
                processed = self.standard_processing(item)
            else:
                processed = self.default_processing(item)
            results.append(processed)
        return {{'results': results, 'count': len(results)}}
    
    async def critical_processing(self, item: Dict) -> Dict:
        """Handle critical processing"""
        # Simulate complex processing
        await asyncio.sleep(0.01)
        return {{
            'id': item.get('id', 0),
            'processed': True,
            'method': 'critical',
            'timestamp': hash(str(item)) % 1000000
        }}
    
    def standard_processing(self, item: Dict) -> Dict:
        """Handle standard processing"""
        return {{
            'id': item.get('id', 0),
            'processed': True,
            'method': 'standard',
            'hash': hashlib.md5(str(item).encode()).hexdigest()[:8]
        }}
    
    def default_processing(self, item: Dict) -> Dict:
        """Default processing method"""
        return {{'id': item.get('id', 0), 'processed': True, 'method': 'default'}}

def main():
    processor = ComplexProcessor_{i}()
    return processor

if __name__ == "__main__":
    main()
'''
        elif content_type == "medium":
            content = f'''#!/usr/bin/env python3
"""
{filename} - Utility module
"""

import os
import sys
from pathlib import Path
from typing import Union, Optional

class Utility_{i}:
    """Utility class {i}"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or f"config_{i}.json"
        self.data = []
        self.settings = {{
            'debug': False,
            'max_items': {target_size // 10},
            'timeout': 30
        }}
    
    def load_config(self) -> Dict:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path) as f:
                    return json.load(f)
            return self.settings
        except Exception:
            return self.settings
    
    def process_file(self, filepath: Union[str, Path]) -> bool:
        """Process a single file"""
        try:
            path = Path(filepath)
            if path.exists() and path.is_file():
                size = path.stat().st_size
                self.data.append({{'path': str(path), 'size': size}})
                return True
        except Exception:
            pass
        return False
    
    def get_stats(self) -> Dict:
        """Get processing statistics"""
        total_size = sum(item['size'] for item in self.data)
        return {{
            'files_processed': len(self.data),
            'total_size': total_size,
            'average_size': total_size / max(len(self.data), 1)
        }}

# Utility functions
def helper_function_{i}(data: List) -> List:
    """Helper function {i}"""
    return [item for item in data if item is not None]

def validate_input_{i}(value: Any) -> bool:
    """Validate input {i}"""
    return value is not None and str(value).strip() != ''
'''
        else:  # simple
            content = f'''#!/usr/bin/env python3
"""
{filename} - Simple module
"""

def simple_function_{i}():
    """Simple function {i}"""
    return {i} * 2

def another_function_{i}(x):
    """Another simple function"""
    if x > {i}:
        return x * {i}
    return x + {i}

class SimpleClass_{i}:
    """Simple class {i}"""
    
    def __init__(self):
        self.value = {i}
        self.name = "simple_{i}"
    
    def get_value(self):
        return self.value
    
    def set_value(self, new_value):
        self.value = new_value

# Constants
CONSTANT_{i} = {i * 100}
DEFAULT_CONFIG = {{
    'enabled': {str(i % 2 == 0).lower()},
    'max_value': {i * 10},
    'name': 'config_{i}'
}}

if __name__ == "__main__":
    obj = SimpleClass_{i}()
    print(f"Value: {{obj.get_value()}}")
'''
        
        # Ensure content meets target size
        while len(content) < target_size * 0.8:
            content += f"\n\n# Additional content {len(content)}\n"
        
        test_files[filename] = content
    
    print(f"🧪 TESTING 72 FILES SCENARIO")
    print("=" * 60)
    print(f"Created {len(test_files)} test files")
    
    total_original_size = sum(len(content) for content in test_files.values())
    print(f"Total original size: {total_original_size:,} characters")
    
    # Show size distribution
    sizes = [len(content) for content in test_files.values()]
    print(f"File sizes: min={min(sizes):,}, max={max(sizes):,}, avg={sum(sizes)//len(sizes):,}")
    
    # Test the framework
    framework = ContextAmplificationFramework()
    query = "process all files for comprehensive code analysis and compression"
    
    try:
        print(f"\n🚀 Running HydraCompress on 72 files...")
        amplified = await framework.amplify_context(query, test_files)
        
        print(f"\n📊 FINAL RESULTS:")
        print(f"Files in result: {len(amplified.content_blocks)}")
        print(f"Original size: {amplified.original_size:,} chars")
        print(f"Final size: {amplified.amplified_size:,} chars")
        print(f"Amplification factor: {amplified.amplification_factor:.1f}x")
        
        # Verify all files are included
        included_files = set(block['id'] for block in amplified.content_blocks)
        missing_files = set(test_files.keys()) - included_files
        
        if missing_files:
            print(f"\n❌ MISSING FILES ({len(missing_files)}):")
            for missing in sorted(list(missing_files)[:10]):  # Show first 10
                print(f"  - {missing}")
            if len(missing_files) > 10:
                print(f"  ... and {len(missing_files) - 10} more")
            success = False
        else:
            print(f"\n✅ ALL {len(test_files)} FILES INCLUDED!")
            success = True
        
        # Show compression distribution
        print(f"\nCompression levels used:")
        for level, count in sorted(amplified.compression_stats['compression_distribution'].items()):
            print(f"  {level}: {count} files")
        
        # Show token efficiency
        estimated_tokens = amplified.amplified_size // 4  # ~4 chars per token
        print(f"\nToken efficiency:")
        print(f"  Estimated tokens: {estimated_tokens:,}")
        print(f"  Target was 8K tokens: {'✅ UNDER' if estimated_tokens < 8000 else '❌ OVER'}")
        
        return success
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("Testing HydraCompress with 72-file scenario...")
    success = asyncio.run(test_72_files_scenario())
    
    print(f"\n{'='*60}")
    print(f"72-FILE TEST RESULT: {'✅ PASSED' if success else '❌ FAILED'}")
    print(f"{'='*60}")
    
    if success:
        print("\n🎉 CRITICAL ISSUE RESOLVED!")
        print("   ✅ All 72 files are now included!")
        print("   ✅ No more 4/72 file limitation!")
        print("   ✅ Proper space budget allocation implemented!")
        print("   ✅ HydraCompress now fulfills its purpose!")
    else:
        print("\n💔 Issue persists - needs investigation")
    
    return success

if __name__ == "__main__":
    main()