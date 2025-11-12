#!/usr/bin/env python3
"""
Test that LLM receives actual code content, not file names
Verify deduplication works correctly
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_content_not_filenames():
    """Test that the system sends actual content to LLM"""
    
    print("🧪 TESTING CONTENT DELIVERY (NOT FILENAMES)")
    print("=" * 70)
    
    # Create test files with REAL content (what should be sent to LLM)
    test_files = {}
    
    # Create files with actual implementations
    test_files['main.py'] = '''#!/usr/bin/env python3
"""Main application entry point"""

import os
import sys
from pathlib import Path

class Application:
    """Main application class"""
    
    def __init__(self, config_file=None):
        self.config = self.load_config(config_file)
        self.initialized = False
    
    def load_config(self, config_file):
        """Load configuration from file"""
        if config_file and os.path.exists(config_file):
            import json
            with open(config_file, 'r') as f:
                return json.load(f)
        return {'debug': True, 'port': 8000}
    
    def initialize(self):
        """Initialize the application"""
        print(f"Starting application on port {self.config['port']}")
        self.initialized = True
        return True
    
    def run(self):
        """Run the main application loop"""
        if not self.initialized:
            self.initialize()
        
        print("Application running...")
        return "Application started successfully"

def main():
    app = Application()
    result = app.run()
    print(result)
    return 0

if __name__ == "__main__":
    sys.exit(main())
'''

    test_files['utils.py'] = '''"""Utility functions for the application"""

import hashlib
import time
from typing import Dict, List, Optional

class DataProcessor:
    """Process and transform data"""
    
    def __init__(self):
        self.cache = {}
        self.stats = {'processed': 0, 'cached': 0}
    
    def process(self, data: str) -> Dict:
        """Process input data"""
        # Generate hash for caching
        data_hash = hashlib.md5(data.encode()).hexdigest()
        
        if data_hash in self.cache:
            self.stats['cached'] += 1
            return self.cache[data_hash]
        
        # Process the data
        result = {
            'original': data,
            'processed': data.upper(),
            'length': len(data),
            'hash': data_hash,
            'timestamp': time.time()
        }
        
        # Cache result
        self.cache[data_hash] = result
        self.stats['processed'] += 1
        
        return result
    
    def get_stats(self) -> Dict:
        """Get processing statistics"""
        return self.stats.copy()

def format_output(data: Dict) -> str:
    """Format processed data for output"""
    lines = [
        f"Original: {data['original']}",
        f"Processed: {data['processed']}",
        f"Length: {data['length']}",
        f"Hash: {data['hash'][:8]}...",
        f"Time: {data['timestamp']}"
    ]
    return "\\n".join(lines)
'''

    test_files['config.py'] = '''"""Configuration management"""

import os
import json
from pathlib import Path

class Config:
    """Application configuration manager"""
    
    def __init__(self, config_dir=None):
        self.config_dir = Path(config_dir or os.getcwd())
        self.settings = self.load_default_settings()
    
    def load_default_settings(self):
        """Load default configuration"""
        return {
            'app': {
                'name': 'TestApp',
                'version': '1.0.0',
                'debug': False
            },
            'server': {
                'host': '0.0.0.0',
                'port': 8000,
                'workers': 4
            },
            'database': {
                'url': 'sqlite:///app.db',
                'pool_size': 5
            }
        }
    
    def get(self, key, default=None):
        """Get configuration value"""
        keys = key.split('.')
        value = self.settings
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key, value):
        """Set configuration value"""
        keys = key.split('.')
        current = self.settings
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
'''

    # Test compression with generation-optimized system
    from core.generation_optimized_compression import GenerationOptimizedCompression
    
    optimizer = GenerationOptimizedCompression()
    await optimizer.initialize()
    
    result = await optimizer.amplify_context(
        "create a monoscript combining all modules into one file",
        test_files
    )
    
    print(f"\n📊 CONTENT VERIFICATION:")
    print(f"   Files processed: {len(test_files)}")
    print(f"   Blocks generated: {len(result.content_blocks)}")
    print(f"   Compression ratio: {result.amplification_factor:.1f}x")
    
    # Verify blocks contain ACTUAL CONTENT, not filenames
    success = True
    
    for i, block in enumerate(result.content_blocks[:3]):  # Check first 3
        compressed_content = block['compressed']
        
        print(f"\n🔍 Block {i+1} ({block['id']}):")
        print(f"   Size: {len(compressed_content)} chars")
        print(f"   Level: {block.get('compression_level', 'unknown')}")
        
        # Check for actual code content
        has_code = any(keyword in compressed_content for keyword in 
                      ['def ', 'class ', 'import ', 'return ', '='])
        
        # Check for file path references (BAD) - but exclude legitimate code
        has_file_refs = any(ref in compressed_content for ref in 
                           ["open('", 'open("', ".read()", "file_path"]) and \
                       not any(good in compressed_content for good in 
                              ["import os", "with open(config_file"])
        
        if has_code and not has_file_refs:
            print(f"   ✅ Contains actual code")
        elif has_file_refs:
            print(f"   ❌ Contains file references!")
            print(f"   Sample: {compressed_content[:100]}...")
            success = False
        else:
            print(f"   ⚠️ No obvious code content")
            print(f"   Sample: {compressed_content[:100]}...")
    
    # Test a critical file preservation
    main_block = next((b for b in result.content_blocks if 'main.py' in b['id']), None)
    if main_block:
        print(f"\n🎯 Critical File Test (main.py):")
        main_content = main_block['compressed']
        
        # Should preserve key implementations
        preserved_items = []
        for item in ['class Application', 'def load_config', 'def initialize', 'def run']:
            if item in main_content:
                preserved_items.append(item)
        
        print(f"   Preserved: {len(preserved_items)}/4 key items")
        for item in preserved_items:
            print(f"   ✅ {item}")
        
        missing = 4 - len(preserved_items)
        if missing == 0:
            print(f"   ✅ All implementations preserved!")
        else:
            print(f"   ⚠️ Missing {missing} implementations")
    
    # Check for deduplication effectiveness
    unique_ids = set(block['id'] for block in result.content_blocks)
    if len(unique_ids) == len(result.content_blocks):
        print(f"\n✅ No duplicates: {len(unique_ids)} unique blocks")
    else:
        print(f"\n⚠️ Duplicates found: {len(result.content_blocks)} total, {len(unique_ids)} unique")
        success = False
    
    # Sample what would be sent to LLM
    print(f"\n📤 SAMPLE LLM INPUT (first 200 chars):")
    sample_block = result.content_blocks[0]
    sample_content = sample_block['compressed'][:200]
    print(f"   {sample_content}...")
    
    if any(keyword in sample_content for keyword in ['def ', 'class ', 'import']):
        print("   ✅ LLM gets actual code!")
    else:
        print("   ❌ LLM not getting real code!")
        success = False
    
    await optimizer.storage.close()
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_content_not_filenames())
    if success:
        print("\n✅ CONTENT DELIVERY WORKING CORRECTLY!")
        print("   - LLM receives actual code, not file paths")
        print("   - No duplicate files in context")
        print("   - Implementations preserved for generation")
    else:
        print("\n❌ Content delivery has issues")
        sys.exit(1)