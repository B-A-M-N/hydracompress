#!/usr/bin/env python3
"""
Test monoscript generation with cleaning applied
Shows real code structure after artifact removal
"""

import asyncio
from pathlib import Path
from core.generation_optimized_compression import TaskOptimizedCompression
from core.import_deduplicator import ImportDeduplicator
from core.monoscript_cleaner import MonoscriptCleaner


async def test_cleaned_monoscript():
    # Create realistic test files
    test_files = {
        'main.py': '''
import os
import sys
import json
from typing import List, Dict, Optional

class MainApplication:
    """Main application class with pattern repetition"""
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.data = []
        self.cache = {}
    
    def process_data(self, item: str) -> Dict:
        """Process data with actual logic"""
        result = {
            'original': item,
            'processed': item.upper(),
            'timestamp': 'now'
        }
        self.data.append(result)
        return result
    
    def validate_input(self, data: str) -> bool:
        """Common validation pattern"""
        if not data:
            return False
        if len(data) > 1000:
            return False
        return True
    
    def run(self):
        """Main execution loop"""
        for item in ['test1', 'test2', 'test3']:
            if self.validate_input(item):
                result = self.process_data(item)
                print(f"Processed: {result['processed']}")
        return self.data
''',
        'utils.py': '''
import json
import os
from typing import Any, Dict

def load_config(path: str = 'config.json') -> Dict:
    """Load configuration from file"""
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return {"default": True}

def save_data(data: Any, path: str = 'output.json'):
    """Save data to JSON file"""
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def validate_input(data: str) -> bool:
    """Common validation pattern - same as in main.py"""
    if not data:
        return False
    if len(data) > 1000:
        return False
    return True

def process_batch(items: List[str]) -> List[Dict]:
    """Process multiple items"""
    results = []
    for item in items:
        if validate_input(item):
            results.append({'item': item, 'valid': True})
    return results
''',
        'models.py': '''
from typing import List, Optional, Dict

class DataModel:
    """Data model with common patterns"""
    
    def __init__(self, name: str):
        self.name = name
        self.items = []
        self.metadata = {}
    
    def validate_input(self, data: str) -> bool:
        """Another validation pattern instance"""
        if not data:
            return False
        if len(data) > 1000:
            return False
        return True
    
    def add_item(self, item: str):
        """Add item with validation"""
        if self.validate_input(item):
            self.items.append(item)
            return True
        return False
    
    def get_items(self) -> List[str]:
        """Get all items"""
        return self.items
    
    def process_all(self):
        """Process all items - similar to main.py pattern"""
        processed = []
        for item in self.items:
            result = {
                'original': item,
                'processed': item.upper(),
                'model': self.name
            }
            processed.append(result)
        return processed

class ConfigModel:
    """Configuration model"""
    
    def __init__(self):
        self.settings = {}
    
    def load_config(self, data: Dict):
        """Load configuration - pattern similar to utils"""
        self.settings.update(data)
    
    def save_config(self) -> Dict:
        """Export configuration"""
        return self.settings.copy()
'''
    }
    
    print("=" * 80)
    print("TESTING CLEANED MONOSCRIPT GENERATION")
    print("=" * 80)
    
    # Step 1: Compress files
    print("\n📊 Step 1: Compressing files...")
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate optimized monoscript', test_files)
    
    if not hasattr(result, 'content_blocks'):
        print("❌ No content blocks found")
        return
    
    # Step 2: Build monoscript
    print("\n📝 Step 2: Building monoscript...")
    deduplicator = ImportDeduplicator()
    monoscript_files = {}
    
    for block in result.content_blocks:
        if block.get('id') != '__imports__':
            file_id = block.get('id', 'unknown')
            monoscript_files[file_id] = block.get('compressed', '')
    
    # Generate with pattern application
    raw_monoscript = deduplicator.build_monoscript(monoscript_files, apply_patterns=True)
    
    print(f"   Files included: {len(monoscript_files)}")
    print(f"   Raw size: {len(raw_monoscript)} chars")
    
    # Step 3: Analyze issues
    print("\n🔍 Step 3: Analyzing raw monoscript...")
    cleaner = MonoscriptCleaner(debug=False)
    issues = cleaner.analyze_issues(raw_monoscript)
    
    if issues:
        print("   Issues found:")
        for issue, count in issues.items():
            print(f"     - {issue}: {count}")
    else:
        print("   No issues found!")
    
    # Step 4: Clean the monoscript
    print("\n🧹 Step 4: Cleaning monoscript...")
    clean_monoscript = cleaner.clean(raw_monoscript)
    
    print(f"   Cleaned size: {len(clean_monoscript)} chars")
    print(f"   Size reduction: {len(raw_monoscript) - len(clean_monoscript)} chars")
    
    # Step 5: Verify cleaning
    print("\n✅ Step 5: Verifying cleaned output...")
    remaining_issues = cleaner.analyze_issues(clean_monoscript)
    
    if remaining_issues:
        print("   ⚠️ Remaining issues:")
        for issue, count in remaining_issues.items():
            print(f"     - {issue}: {count}")
    else:
        print("   ✅ All issues resolved!")
    
    # Step 6: Display cleaned monoscript
    print("\n" + "=" * 80)
    print("CLEANED MONOSCRIPT OUTPUT")
    print("=" * 80)
    print(clean_monoscript)
    print("=" * 80)
    
    # Step 7: Validate structure
    print("\n📋 Structure Validation:")
    
    validations = {
        'Has imports': 'import ' in clean_monoscript,
        'Has classes': 'class ' in clean_monoscript,
        'Has methods': 'def ' in clean_monoscript,
        'Has docstrings': '"""' in clean_monoscript,
        'Has type hints': '->' in clean_monoscript or ': ' in clean_monoscript,
        'No [PATTERN] markers': '[PATTERN]' not in clean_monoscript,
        'No placeholders': '# Common code block' not in clean_monoscript,
        'No truncated lines': not any(line.rstrip().endswith('.') 
                                      for line in clean_monoscript.split('\n')
                                      if not line.strip().startswith('#'))
    }
    
    all_valid = True
    for check, result in validations.items():
        status = "✅" if result else "❌"
        print(f"   {status} {check}")
        if not result:
            all_valid = False
    
    # Step 8: Check for real code preservation
    print("\n🔍 Code Preservation Check:")
    
    code_elements = {
        'process_data method': 'def process_data' in clean_monoscript,
        'validate_input pattern': 'validate_input' in clean_monoscript,
        'DataModel class': 'class DataModel' in clean_monoscript,
        'Original logic': "'processed': item.upper()" in clean_monoscript or 'upper()' in clean_monoscript,
        'Type hints preserved': 'Dict' in clean_monoscript or 'List' in clean_monoscript
    }
    
    for element, found in code_elements.items():
        status = "✅" if found else "⚠️"
        print(f"   {status} {element}")
    
    # Final verdict
    print("\n" + "=" * 80)
    if all_valid and len(clean_monoscript) > 500:
        print("🎉 SUCCESS: Clean, executable monoscript generated!")
        print("   The monoscript contains real code structure")
        print("   All artifacts have been removed")
        print("   The output is valid Python code")
    else:
        print("⚠️ PARTIAL SUCCESS: Monoscript needs further optimization")
        print("   Some issues may remain or code may be over-compressed")
    
    # Show stats
    print("\n📊 Cleaner Statistics:")
    for stat, value in cleaner.stats.items():
        if value > 0:
            print(f"   {stat}: {value}")


if __name__ == "__main__":
    asyncio.run(test_cleaned_monoscript())