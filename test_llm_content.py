#!/usr/bin/env python3
"""
Test that LLM receives actual compressed code, not just metadata
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_llm_content():
    # Create test files with real implementations
    test_files = {
        'main.py': '''
def main():
    """Main entry point for the application"""
    print("Starting application")
    processor = DataProcessor()
    result = processor.run()
    print(f"Result: {result}")
    return result

if __name__ == "__main__":
    main()
''',
        'processor.py': '''
class DataProcessor:
    """Processes data using various algorithms"""
    
    def __init__(self):
        self.data = []
        self.config = {"verbose": True}
    
    def run(self):
        """Execute the main processing pipeline"""
        print("Processing data...")
        if self.config.get("verbose"):
            print(f"Processing {len(self.data)} items")
        return self.process(self.data)
    
    def process(self, items):
        """Apply transformation to items"""
        results = []
        for item in items:
            result = self.transform(item)
            results.append(result)
        return results
    
    def transform(self, item):
        """Transform a single item"""
        return item * 2
''',
        'utils.py': '''
def validate_input(data):
    """Validate input data"""
    if not isinstance(data, list):
        raise ValueError("Data must be a list")
    return True

def format_output(results):
    """Format results for display"""
    return ", ".join(str(r) for r in results)
'''
    }
    
    compressor = TaskOptimizedCompression()
    
    print("="*60)
    print("TESTING LLM CONTENT EXTRACTION")
    print("="*60)
    
    # Test with a generation task
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Compression Result:")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    print(f"   Files: {len(result.content_blocks)}")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    
    # Extract the actual content that would be sent to LLM
    print(f"\n📝 Extracting Content for LLM:")
    print("-"*40)
    
    # Simulate what standalone_app.py does
    llm_content = "# HydraCompress Context\n\n"
    llm_content += "# === COMPRESSED CODE ===\n"
    
    files_with_code = 0
    has_real_implementations = False
    has_pass_statements = False
    sample_code = ""
    
    for block in result.content_blocks:
        block_id = block.get('id', 'unknown')
        compressed = block.get('compressed', '')
        
        if not compressed or not compressed.strip() or block_id.startswith('__'):
            continue
        
        files_with_code += 1
        llm_content += f"\n# ===== FILE: {block_id} =====\n"
        llm_content += compressed
        
        # Check content quality
        if 'def ' in compressed and 'return' in compressed:
            has_real_implementations = True
        if 'pass  # Standard' in compressed:
            has_pass_statements = True
        
        # Get sample for inspection
        if not sample_code and compressed:
            sample_code = compressed[:500]
    
    print(f"   Files with actual code: {files_with_code}")
    print(f"   Has real implementations: {has_real_implementations}")
    print(f"   Has 'pass' placeholders: {has_pass_statements}")
    print(f"   Total content length: {len(llm_content)} chars")
    
    print(f"\n📄 Sample of what LLM receives:")
    print("-"*40)
    print(sample_code)
    print("-"*40)
    
    # Check for patterns
    import re
    pattern_count = len(re.findall(r'@[A-Z]\d+|@[LES]\d+', llm_content))
    if pattern_count > 0:
        print(f"\n⚠️ WARNING: {pattern_count} patterns found in LLM content!")
    else:
        print(f"\n✅ No patterns in LLM content - clean!")
    
    return llm_content

if __name__ == "__main__":
    content = asyncio.run(test_llm_content())
    
    # Save to file for inspection
    with open('llm_content_sample.txt', 'w') as f:
        f.write(content)
    print(f"\n💾 Full LLM content saved to llm_content_sample.txt")