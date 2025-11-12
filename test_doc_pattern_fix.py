#!/usr/bin/env python3
"""
Test that documentation patterns are properly sanitized
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_doc_pattern_fix():
    # Create test files with documentation patterns
    test_files = {
        'test_doc.py': '''
#!/usr/bin/env python3
"""
This module shows pattern examples like @M1, @M2, @M3
"""

class TestClass:
    """
    Example patterns: @L1, @M1, @B1
    """
    
    def __init__(self):
        # Example: @M1 is a method pattern
        self.patterns = ['@M1', '@M2', '@M3']  # These are examples
        self.config = {
            '@M1': 'def process',
            '@M2': 'def validate', 
            '@M3': 'def transform'
        }
    
    def process(self):
        """Process using @M1 pattern"""
        pass
''',
        'normal_file.py': '''
class NormalClass:
    def __init__(self):
        self.data = []
    
    def process(self):
        return self.data
'''
    }
    
    compressor = TaskOptimizedCompression()
    
    print("="*60)
    print("TESTING DOCUMENTATION PATTERN SANITIZATION")
    print("="*60)
    
    # Test compression
    result = await compressor.amplify_context('generate a feature', test_files)
    
    # Check if patterns were sanitized
    all_content = ""
    for block in result.content_blocks:
        all_content += block.get('compressed', '')
    
    # Check for unsanitized patterns
    import re
    unsanitized = re.findall(r'@M[123]', all_content)
    sanitized = re.findall(r'<pattern-M[123]>', all_content)
    
    print(f"\n📊 Results:")
    print(f"   Files processed: {len(test_files)}")
    print(f"   Unsanitized @M patterns: {len(unsanitized)}")
    print(f"   Sanitized <pattern-M> patterns: {len(sanitized)}")
    
    if unsanitized:
        print(f"   ❌ Found unsanitized: {unsanitized[:5]}")
    else:
        print(f"   ✅ All documentation patterns sanitized!")
    
    if sanitized:
        print(f"   ✅ Found sanitized versions: {sanitized[:5]}")
    
    # Check for any remaining unexpanded patterns
    all_patterns = re.findall(r'@[A-Z]+[0-9]+', all_content)
    doc_patterns = [p for p in all_patterns if p in ['@M1', '@M2', '@M3', '@L1', '@B1']]
    
    print(f"\n🔍 Pattern Analysis:")
    print(f"   Total patterns found: {len(set(all_patterns))}")
    print(f"   Documentation patterns: {len(set(doc_patterns))}")
    
    if doc_patterns:
        print(f"   ❌ Documentation patterns NOT sanitized: {set(doc_patterns)}")
    else:
        print(f"   ✅ No documentation patterns in output!")
    
    return len(doc_patterns) == 0

if __name__ == "__main__":
    success = asyncio.run(test_doc_pattern_fix())
    
    if success:
        print("\n✅ DOCUMENTATION PATTERN FIX WORKING!")
    else:
        print("\n❌ DOCUMENTATION PATTERNS STILL PRESENT")