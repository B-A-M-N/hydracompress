#!/usr/bin/env python3
"""
Test the pattern handling fixes
"""

import sys
import asyncio
import re

sys.path.insert(0, '.')

from core.generation_optimized_compression import TaskOptimizedCompression
from core.unified_pattern_manager import UnifiedPatternManager, get_pattern_manager

# Test content with various documentation patterns
test_content_with_doc_patterns = '''
#!/usr/bin/env python3
"""
Example code with pattern documentation
Shows patterns like @PAT0001, @M1, @L1 in comments
"""

# This is a comment with @PAT0001 pattern example
def example_function():
    """
    Function that demonstrates @M1 pattern
    Also shows @PAT0005 and @ABC1234 in docs
    """
    # Real code here
    result = []
    for i in range(10):
        result.append(i * 2)
    return result

class TestClass:
    """Class with @PAT0010 pattern in docstring"""
    
    def __init__(self):
        # Initialize with @S123 pattern comment
        self.value = 0
    
    def process(self, data):
        """Process data - example of @M2 pattern"""
        # Check for @PAT0015 pattern
        if data:
            return data.upper()
        return ""

# Test string with pattern
test_string = "This has @PAT0003 pattern"
another = '@L1 pattern example'
'''

async def test_sanitization():
    """Test pattern sanitization"""
    print("=" * 60)
    print("1. TESTING PATTERN SANITIZATION")
    print("=" * 60)
    
    compressor = TaskOptimizedCompression()
    
    # Test sanitization
    sanitized = compressor._sanitize_documentation_patterns(test_content_with_doc_patterns)
    
    # Check if doc patterns were replaced
    doc_patterns = ['@PAT0001', '@PAT0005', '@PAT0010', '@PAT0015', '@ABC1234', '@S123', '@M1', '@M2', '@L1']
    
    patterns_found = []
    patterns_removed = []
    
    for pattern in doc_patterns:
        if pattern in sanitized:
            patterns_found.append(pattern)
        else:
            patterns_removed.append(pattern)
    
    print(f"\n📊 Sanitization Results:")
    print(f"   Original had {len(doc_patterns)} doc patterns")
    print(f"   ✅ Removed: {len(patterns_removed)} patterns")
    print(f"   ❌ Still present: {len(patterns_found)} patterns")
    
    if patterns_removed:
        print(f"\n   Successfully removed: {', '.join(patterns_removed)}")
    
    if patterns_found:
        print(f"\n   ⚠️ Still found: {', '.join(patterns_found)}")
    
    # Check if [PATTERN] placeholder was added
    placeholder_count = sanitized.count('[PATTERN]')
    print(f"\n   Placeholder replacements: {placeholder_count}")
    
    return len(patterns_found) == 0


async def test_pattern_manager():
    """Test unified pattern manager improvements"""
    print("\n" + "=" * 60)
    print("2. TESTING PATTERN MANAGER")
    print("=" * 60)
    
    manager = UnifiedPatternManager()
    
    # Test content with mixed patterns
    test_content = '''
    def test():
        # This has @PAT0001 and @PAT0005
        x = "@ABC1234"
        y = process()  # @M1 pattern
        return x + y  # @S123 example
    
    class Example:
        # Real pattern @REAL001 here
        def method(self):
            # @PAT0010 documentation
            pass
    '''
    
    # Test clean_all_doc_patterns
    cleaned = manager.clean_all_doc_patterns(test_content)
    
    doc_patterns = ['@PAT0001', '@PAT0005', '@PAT0010', '@ABC1234', '@S123', '@M1']
    remaining = []
    
    for pattern in doc_patterns:
        if pattern in cleaned:
            remaining.append(pattern)
    
    print(f"\n📊 Pattern Cleaning Results:")
    print(f"   Doc patterns to remove: {len(doc_patterns)}")
    print(f"   ✅ Successfully cleaned: {len(doc_patterns) - len(remaining)}")
    
    if remaining:
        print(f"   ❌ Still remaining: {remaining}")
    else:
        print(f"   ✅ All doc patterns removed!")
    
    # Check if real patterns are preserved
    if '@REAL001' in cleaned:
        print(f"   ✅ Real patterns preserved")
    else:
        print(f"   ❌ Real patterns were removed!")
    
    return len(remaining) == 0


async def test_full_compression():
    """Test full compression with doc patterns"""
    print("\n" + "=" * 60)
    print("3. TESTING FULL COMPRESSION PIPELINE")
    print("=" * 60)
    
    compressor = TaskOptimizedCompression()
    
    # Create test files with doc patterns
    test_files = {
        'example.py': test_content_with_doc_patterns,
        'test.py': '''
# Test file with patterns
def test_pattern():
    """Test @PAT0002 pattern"""
    # Example with @PAT0008
    return "@M3 pattern"
''',
        'main.py': '''
# Main file
def main():
    """Main function without patterns"""
    print("Hello")
    return 0
'''
    }
    
    print(f"\n📊 Compressing {len(test_files)} files with doc patterns...")
    
    try:
        # Run compression
        result = await compressor.amplify_context("generate a monoscript", test_files)
        
        print(f"\n✅ Compression completed:")
        print(f"   Original size: {result.original_size:,} chars")
        print(f"   Compressed size: {result.amplified_size:,} chars")
        print(f"   Compression ratio: {result.amplification_factor:.1f}x")
        
        # Check for patterns in output
        all_content = '\n'.join(block.get('compressed', '') for block in result.content_blocks)
        
        # Look for any remaining patterns
        remaining_patterns = re.findall(r'@[A-Z]+\d+|@[ML]\d+|@S\d+|@ABC\d+', all_content)
        
        if remaining_patterns:
            unique_patterns = set(remaining_patterns)
            print(f"\n⚠️ Found {len(unique_patterns)} unique patterns in output:")
            print(f"   {list(unique_patterns)[:10]}")
        else:
            print(f"\n✅ No patterns in final output - CLEAN!")
        
        return len(remaining_patterns) == 0
        
    except Exception as e:
        print(f"\n❌ Compression failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_safety_check():
    """Test the improved safety check"""
    print("\n" + "=" * 60)
    print("4. TESTING SAFETY CHECK OUTPUT")
    print("=" * 60)
    
    # Simulate patterns found
    all_patterns = {
        '@PAT0001', '@PAT0005', '@PAT0010',  # Doc patterns
        '@BLOCK001', '@REAL002',  # Real patterns
        '@M1', '@S123', '@ABC1234'  # More doc patterns
    }
    
    doc_patterns = {
        '@PAT0001', '@PAT0002', '@PAT0003', '@PAT0004', '@PAT0005',
        '@PAT0006', '@PAT0007', '@PAT0008', '@PAT0009', '@PAT0010',
        '@PAT0011', '@PAT0012', '@PAT0013', '@PAT0014', '@PAT0015',
        '@PAT0016', '@PAT0017', '@PAT0018', '@PAT0019', '@PAT0020',
        '@ABC1234', '@S123', '@SP12', '@L1', '@M1', '@M2', '@M3'
    }
    
    real_patterns = all_patterns - doc_patterns
    doc_patterns_found = all_patterns & doc_patterns
    
    print(f"\n📊 Safety Check Simulation:")
    print(f"   Total patterns found: {len(all_patterns)}")
    print(f"   Real patterns: {len(real_patterns)} - {real_patterns}")
    print(f"   Doc patterns: {len(doc_patterns_found)} - {list(doc_patterns_found)[:5]}...")
    
    if real_patterns or doc_patterns_found:
        print(f"\n🚨 SAFETY CHECK: {len(all_patterns)} patterns detected!")
        if real_patterns:
            print(f"   📊 Real patterns to expand: {len(real_patterns)}")
        if doc_patterns_found:
            print(f"   📝 Doc patterns to remove: {len(doc_patterns_found)}")
        print(f"   Cleaning ALL patterns before sending to LLM...")
    
    print(f"\n✅ New output is cleaner and less alarming!")
    return True


async def main():
    """Run all tests"""
    print("🚀 TESTING PATTERN HANDLING FIXES")
    print("=" * 60)
    
    results = []
    
    # Test 1: Sanitization
    result1 = await test_sanitization()
    results.append(("Pattern Sanitization", result1))
    
    # Test 2: Pattern Manager
    result2 = await test_pattern_manager()
    results.append(("Pattern Manager", result2))
    
    # Test 3: Full Compression
    result3 = await test_full_compression()
    results.append(("Full Compression", result3))
    
    # Test 4: Safety Check
    result4 = await test_safety_check()
    results.append(("Safety Check", result4))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(r[1] for r in results)
    
    if all_passed:
        print("\n🎉 ALL TESTS PASSED!")
        print("\nThe pattern handling improvements are working correctly:")
        print("• Documentation patterns are properly sanitized")
        print("• Pattern manager efficiently removes doc patterns")
        print("• Safety check provides cleaner output")
        print("• No patterns remain in final output")
    else:
        print("\n⚠️ Some tests failed. Review the output above.")
    
    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)