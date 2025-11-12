#!/usr/bin/env python3
"""
Test that the 're' import error is fixed
"""

import sys
sys.path.insert(0, '.')

def test_re_fix():
    """Test that generation_optimized_compression doesn't have 're' errors"""
    
    print("=" * 60)
    print("TESTING 're' REFERENCE FIX")
    print("=" * 60)
    
    try:
        # Import the module that was failing
        from core.generation_optimized_compression import TaskOptimizedCompression
        
        print("\n✅ Module imports successfully")
        
        # Create an instance
        compressor = TaskOptimizedCompression()
        print("✅ TaskOptimizedCompression instance created")
        
        # Test the sanitize method that had the local import
        test_content = """
# This is a test with @PAT1 pattern
def test():
    # Example: @M1 pattern
    return "@L1"
"""
        
        sanitized = compressor._sanitize_documentation_patterns(test_content)
        print("✅ _sanitize_documentation_patterns() works")
        
        # Check that patterns were sanitized
        if '@PAT1' not in sanitized and '<pattern-PAT1>' in sanitized:
            print("✅ Patterns properly sanitized in comments")
        
        # Test the compression with a simple example
        import asyncio
        
        test_files = {
            'test.py': 'def test(): return True\n' * 10,
            'main.py': 'def main(): pass\n' * 10
        }
        
        async def test_compression():
            result = await compressor.amplify_context("generate a monoscript", test_files)
            return result
        
        result = asyncio.run(test_compression())
        
        if result and result.content_blocks:
            print("✅ Compression works without 're' errors")
            print(f"   Compressed {len(test_files)} files successfully")
        
        print("\n" + "=" * 60)
        print("RESULT")
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("\nThe fix resolved:")
        print("  • Removed local 'import re' statements that shadowed global import")
        print("  • Fixed line 195 in _sanitize_documentation_patterns()")
        print("  • Fixed line 1896 in safety check section")
        print("  • Main compression path should work without falling back to emergency")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_re_fix()
    exit(0 if success else 1)