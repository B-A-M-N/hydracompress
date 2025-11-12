#!/usr/bin/env python3
"""
Test real compression scenario with the pattern fixes
"""

import sys
import asyncio
import os

sys.path.insert(0, '.')

from core.emergency_fix import FixedCompressionPipeline

# Create realistic test files that would have doc patterns
test_files = {
    'pattern_examples.py': '''#!/usr/bin/env python3
"""
Pattern examples for documentation
Shows how patterns like @PAT0001, @M1 work
"""

# Example: @PAT0001 is a line pattern
def example_with_pattern():
    """This demonstrates @M1 pattern usage"""
    # Process with @PAT0005 pattern
    data = []
    for i in range(10):
        data.append(i * 2)  # @L1 pattern
    return data

class PatternDemo:
    """Demo class showing @PAT0010 pattern"""
    
    def __init__(self):
        # Initialize with @S123 pattern
        self.patterns = {
            '@PAT0001': 'line pattern',
            '@M1': 'method pattern',
            '@ABC1234': 'test pattern'
        }
    
    def process(self, input_data):
        """Process using @M2 pattern"""
        # Check @PAT0015 pattern
        if not input_data:
            return []
        
        result = []
        for item in input_data:
            # Apply @PAT0008 pattern
            if item > 0:
                result.append(item * 2)
        
        return result
''',
    'main_app.py': '''#!/usr/bin/env python3
"""
Main application without pattern references
"""

import sys
import asyncio
from typing import Dict, List

class Application:
    """Main application class"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.data = []
        self.results = []
    
    async def initialize(self):
        """Initialize the application"""
        print("Initializing application...")
        # Setup resources
        self.resources = await self._load_resources()
        return True
    
    async def _load_resources(self):
        """Load required resources"""
        resources = {}
        for key, value in self.config.items():
            resources[key] = await self._process_config(value)
        return resources
    
    async def _process_config(self, config_item):
        """Process a configuration item"""
        await asyncio.sleep(0.01)  # Simulate async work
        return config_item
    
    async def run(self):
        """Run the main application"""
        await self.initialize()
        
        # Main processing loop
        for i in range(10):
            result = await self.process_item(i)
            self.results.append(result)
        
        return self.results
    
    async def process_item(self, item):
        """Process a single item"""
        await asyncio.sleep(0.01)
        return item * 2

async def main():
    """Main entry point"""
    app = Application({'debug': True, 'verbose': False})
    results = await app.run()
    print(f"Processed {len(results)} items")
    return results
''',
    'utils.py': '''#!/usr/bin/env python3
"""
Utility functions
"""

import re
import json
from typing import Any, Dict, List

def validate_input(data: Any) -> bool:
    """Validate input data"""
    if data is None:
        return False
    if isinstance(data, (list, dict, str)):
        return len(data) > 0
    return True

def process_data(items: List) -> List:
    """Process a list of items"""
    results = []
    for item in items:
        if validate_input(item):
            results.append(transform_item(item))
    return results

def transform_item(item: Any) -> Any:
    """Transform a single item"""
    if isinstance(item, str):
        return item.upper()
    elif isinstance(item, (int, float)):
        return item * 2
    elif isinstance(item, list):
        return [transform_item(x) for x in item]
    elif isinstance(item, dict):
        return {k: transform_item(v) for k, v in item.items()}
    return item

def parse_json_safe(json_str: str) -> Dict:
    """Safely parse JSON string"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return {}

def format_output(data: Any, indent: int = 2) -> str:
    """Format data for output"""
    if isinstance(data, (dict, list)):
        return json.dumps(data, indent=indent)
    return str(data)
'''
}

def test_real_world_compression():
    """Test compression with real-world scenario"""
    print("🚀 REAL-WORLD COMPRESSION TEST")
    print("=" * 60)
    
    print(f"\n📁 Test Files:")
    for filename in test_files:
        print(f"   • {filename}")
    
    # Test with generation task
    print(f"\n📊 Testing GENERATION task compression...")
    print("-" * 40)
    
    pipeline = FixedCompressionPipeline()
    
    try:
        result = pipeline.compress_for_generation(
            test_files,
            target_tokens=8000,
            task_type='generate'
        )
        
        print(f"\n✅ Compression Results:")
        print(f"   Size: {result['size']:,} chars")
        print(f"   Compression: {result['compression_ratio']:.1f}x")
        print(f"   Patterns expanded: {result.get('patterns_expanded', 'Yes')}")
        
        # Check for doc patterns in output
        content = result['content']
        doc_patterns = ['@PAT0001', '@PAT0005', '@PAT0010', '@PAT0015', 
                       '@ABC1234', '@S123', '@M1', '@M2', '@L1']
        
        found_patterns = []
        for pattern in doc_patterns:
            if pattern in content:
                found_patterns.append(pattern)
        
        if found_patterns:
            print(f"\n⚠️ Doc patterns found in output: {found_patterns}")
        else:
            print(f"\n✅ No documentation patterns in output!")
        
        # Check for any patterns at all
        import re
        all_patterns = re.findall(r'@[A-Z]+\d+|@[ML]\d+', content)
        if all_patterns:
            unique = set(all_patterns)
            print(f"\n⚠️ Total patterns in output: {len(unique)} unique")
            print(f"   First 5: {list(unique)[:5]}")
        else:
            print(f"✅ Output is completely clean of patterns!")
        
        # Show a sample of the output
        print(f"\n📝 Output Sample (first 500 chars):")
        print("-" * 40)
        print(content[:500])
        print("-" * 40)
        
        return len(found_patterns) == 0
        
    except Exception as e:
        print(f"\n❌ Compression failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_real_world_compression()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ REAL-WORLD TEST PASSED!")
        print("\nThe fixes successfully:")
        print("• Remove documentation patterns from code")
        print("• Provide cleaner compression output")
        print("• Prevent pattern confusion")
    else:
        print("⚠️ Issues detected - review output above")
    
    sys.exit(0 if success else 1)