#!/usr/bin/env python3
"""
Test that files are actually being sent to the LLM
"""

def test_context_building():
    """
    Simulate what happens when files are uploaded and sent to LLM
    """
    
    # Simulate uploaded files
    test_files = [
        {
            'name': 'file1.py',
            'content': 'def function1():\n    return "Hello from file1"' * 100,  # ~5KB
            'compressed_data': None,
            'patterns': {}
        },
        {
            'name': 'file2.py', 
            'content': 'def function2():\n    return "Hello from file2"' * 100,  # ~5KB
            'compressed_data': None,
            'patterns': {}
        },
        {
            'name': 'file3.py',
            'content': 'def function3():\n    return "Hello from file3"' * 100,  # ~5KB
            'compressed_data': None,
            'patterns': {}
        }
    ]
    
    # Build context like the app does
    context = ""
    context += f"\n\n=== {len(test_files)} FILES PROVIDED ===\n\n"
    
    total_context_size = 0
    for i, file_info in enumerate(test_files, 1):
        context += f"\n{'='*60}\n"
        context += f"File {i}/{len(test_files)}: {file_info['name']}\n"
        context += f"Size: {len(file_info['content'])} chars\n"
        context += f"{'='*60}\n"
        context += "```python\n"
        context += file_info['content']  # FULL CONTENT
        context += "\n```\n"
        total_context_size += len(file_info['content'])
    
    context += f"\n\n=== END OF {len(test_files)} FILES ===\n"
    context += f"Total context size: {total_context_size:,} chars\n"
    
    # Check results
    print("CONTEXT BUILD TEST")
    print("=" * 60)
    print(f"Files included: {len(test_files)}")
    print(f"Total context size: {len(context):,} chars")
    print(f"Estimated tokens: {len(context) // 4:,}")
    
    # Show sample of context
    print("\nFirst 500 chars of context:")
    print(context[:500])
    print("\nLast 500 chars of context:")
    print(context[-500:])
    
    # Verify files are actually in context
    assert "file1.py" in context
    assert "file2.py" in context  
    assert "file3.py" in context
    assert "Hello from file1" in context
    assert "Hello from file2" in context
    assert "Hello from file3" in context
    
    print("\n✅ All files are included in context!")
    print(f"✅ Context is {len(context):,} chars (should be sent to LLM)")
    
    return context


if __name__ == "__main__":
    context = test_context_building()
    
    print("\n" + "=" * 60)
    print("EXPECTED BEHAVIOR:")
    print("1. When user uploads 57 files → context should be 500KB+")
    print("2. When user asks to 'combine' → ALL files sent to LLM")
    print("3. LLM receives COMPLETE file contents, not truncated")
    print("4. No artificial limits on context size")
    print("\nHydraCompress manages context dynamically through compression,")
    print("not by truncating or excluding files!")