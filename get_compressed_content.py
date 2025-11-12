#!/usr/bin/env python3
"""
Helper to extract compressed content for LLM
"""

def get_compressed_content_for_llm(amplified_result):
    """
    Extract the actual compressed code from AmplifiedContext result
    
    Args:
        amplified_result: The result from TaskOptimizedCompression.amplify_context()
        
    Returns:
        str: The actual compressed code ready to send to LLM
    """
    if not amplified_result or not amplified_result.content_blocks:
        return ""
    
    # Build the complete content
    combined_content = []
    
    for block in amplified_result.content_blocks:
        block_id = block.get('id', 'unknown')
        compressed = block.get('compressed', '')
        
        # Skip empty blocks (like __imports__ which might be empty)
        if not compressed or not compressed.strip():
            continue
            
        # Add file separator and content
        combined_content.append(f"# {'=' * 5} {block_id} {'=' * 5}")
        combined_content.append(compressed)
        combined_content.append("")  # Empty line between files
    
    return '\n'.join(combined_content)


def create_llm_prompt(amplified_result, task="generate monoscript"):
    """
    Create a complete prompt for the LLM including the actual code
    
    Args:
        amplified_result: The result from TaskOptimizedCompression.amplify_context()
        task: The task description
        
    Returns:
        str: Complete prompt ready for LLM
    """
    # Get the actual compressed content
    compressed_content = get_compressed_content_for_llm(amplified_result)
    
    if not compressed_content:
        return f"Error: No compressed content available for task: {task}"
    
    # Build the complete prompt
    prompt = f"""Task: {task}

Below are {len(amplified_result.content_blocks)} files compressed from {amplified_result.original_size:,} to {amplified_result.amplified_size:,} chars ({amplified_result.amplification_factor:.1f}x compression).

ACTUAL CODE TO COMBINE:

{compressed_content}

Please combine all the above code into a single monoscript application, preserving all classes, functions, and logic.
"""
    
    return prompt


# Example usage
if __name__ == "__main__":
    import asyncio
    from core.generation_optimized_compression import TaskOptimizedCompression
    
    async def demo():
        # Example files
        test_files = {
            'main.py': '''
def main():
    print("Starting application")
    processor = DataProcessor()
    processor.run()
''',
            'processor.py': '''
class DataProcessor:
    def __init__(self):
        self.data = []
    
    def run(self):
        print("Processing data...")
        return self.process(self.data)
    
    def process(self, items):
        return [x * 2 for x in items]
'''
        }
        
        # Compress the files
        compressor = TaskOptimizedCompression()
        result = await compressor.amplify_context('generate monoscript', test_files)
        
        # Create the LLM prompt with actual code
        prompt = create_llm_prompt(result)
        
        print("=" * 60)
        print("PROMPT TO SEND TO LLM:")
        print("=" * 60)
        print(prompt)
        print("=" * 60)
        print(f"Prompt length: {len(prompt)} chars")
        
        # Now you would send 'prompt' to your LLM
        # llm_response = call_llm(prompt)
    
    asyncio.run(demo())