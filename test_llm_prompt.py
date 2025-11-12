#!/usr/bin/env python3
"""
Test what's actually being sent to the LLM
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_llm_prompt():
    # Create substantial test files
    test_files = {}
    for i in range(10):
        test_files[f'module_{i}.py'] = f'''
class Module{i}:
    """Module {i} implementation"""
    
    def __init__(self):
        self.data = []
        self.config = {{"id": {i}}}
    
    def process(self, items):
        """Process items with algorithm {i}"""
        results = []
        for item in items:
            result = self.transform_{i}(item)
            results.append(result)
        return results
    
    def transform_{i}(self, item):
        """Apply transformation {i}"""
        return item * {i+1}
    
    def validate(self):
        """Validate module {i}"""
        return len(self.data) > 0
'''
    
    compressor = TaskOptimizedCompression()
    
    print("="*60)
    print("TESTING WHAT LLM RECEIVES")
    print("="*60)
    
    # Compress with generation task
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Compression Complete:")
    print(f"   Files: {len(result.content_blocks)}")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    print(f"   Tokens: {result.amplified_size // 4:,}")
    
    # Simulate building context like standalone_app.py does
    context = "# HydraCompress Context\n\n"
    context += "# === COMPRESSED CODE ===\n"
    
    files_extracted = 0
    total_chars = 0
    
    for block in result.content_blocks:
        block_id = block.get('id', 'unknown')
        compressed = block.get('compressed', '')
        
        if not compressed or not compressed.strip() or block_id.startswith('__'):
            continue
        
        files_extracted += 1
        total_chars += len(compressed)
        context += f"\n# ===== FILE: {block_id} =====\n"
        context += compressed
        if not compressed.endswith('\n'):
            context += "\n"
    
    print(f"\n📝 Context Built for LLM:")
    print(f"   Files extracted: {files_extracted}")
    print(f"   Context length: {len(context):,} chars")
    print(f"   Estimated tokens: {len(context) // 4:,}")
    
    # Build full prompt like generate_chat_response does
    prompt = "combine all scripts into a single monoscript"
    full_prompt = f"""You are HydraCompress AI, an assistant for the HydraCompress Python compression system.

IMPORTANT: The uploaded files are from the HydraCompress project itself - a Python-based compression system.
Do NOT suggest JavaScript/webpack/npm solutions. This is a PYTHON project.

System Context and Uploaded Files:
{context if context else "No files loaded."}

User Question: {prompt}

Provide a helpful response based on the ACTUAL uploaded Python files above.

If asked to combine files or create a monoscript:
- Use Python approaches (not JavaScript/webpack)
- Consider the actual structure of the uploaded HydraCompress files
- Suggest Python-specific solutions like creating a single module or using Python packaging

Response:"""
    
    print(f"\n📊 Full Prompt Analysis:")
    print(f"   Total prompt length: {len(full_prompt):,} chars")
    print(f"   Estimated tokens: {len(full_prompt) // 4:,}")
    
    if len(full_prompt) < 1000:
        print(f"   ❌ PROBLEM: Prompt too short! Context missing!")
    else:
        print(f"   ✅ Prompt includes content")
    
    # Check what's in the prompt
    if 'class Module' in full_prompt:
        print(f"   ✅ Actual code found in prompt")
    else:
        print(f"   ❌ No actual code in prompt!")
    
    if 'def process' in full_prompt:
        print(f"   ✅ Functions found in prompt")
    else:
        print(f"   ❌ No functions in prompt!")
    
    # Show sample
    print(f"\n📄 Sample of prompt (first 500 chars):")
    print("-"*40)
    print(full_prompt[:500])
    print("-"*40)
    
    # Save full prompt for inspection
    with open('full_llm_prompt.txt', 'w') as f:
        f.write(full_prompt)
    print(f"\n💾 Full prompt saved to full_llm_prompt.txt")
    
    return full_prompt

if __name__ == "__main__":
    asyncio.run(test_llm_prompt())