#!/usr/bin/env python3
"""
Test pattern expansion with full 85 HydraCompress files
"""

import asyncio
import os
from pathlib import Path
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_full_expansion():
    # Load ALL HydraCompress files
    hydra_dir = Path('/home/joker/hydracompress')
    test_files = {}
    
    # Collect all Python files
    for root, dirs, files in os.walk(hydra_dir):
        # Skip hidden and cache directories
        if '/.git' in root or '__pycache__' in root or '/.venv' in root:
            continue
        
        for file in files:
            if file.endswith('.py'):
                file_path = Path(root) / file
                rel_path = file_path.relative_to(hydra_dir)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if content.strip():  # Only include non-empty files
                            test_files[str(rel_path)] = content
                except Exception as e:
                    print(f"   Skipping {rel_path}: {e}")
    
    print("="*60)
    print("TESTING FULL PATTERN EXPANSION")
    print("="*60)
    print(f"\n📊 Loaded {len(test_files)} Python files")
    print(f"   Total size: {sum(len(c) for c in test_files.values()):,} chars")
    
    compressor = TaskOptimizedCompression()
    
    # Test with generation task (most critical for pattern expansion)
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Compression Complete:")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    print(f"   Files: {len(result.content_blocks)}")
    
    # Check for unexpanded patterns in the output
    import re
    pattern_types = {
        '@PAT': r'@PAT\d+',
        '@BLOCK': r'@BLOCK\d+',
        '@L': r'@L\d+',
        '@M': r'@M\d+',
        '@S': r'@S\d+',
        '[PATTERN_': r'\[PATTERN_[^]]+_EXPANDED\]',
        '@P': r'@P\d+',
        '@E': r'@E\d+'
    }
    
    print(f"\n🔍 Checking for unexpanded patterns:")
    total_patterns = 0
    
    for block in result.content_blocks:
        content = block.get('compressed', '')
        if not content:
            continue
        
        for pattern_name, pattern_regex in pattern_types.items():
            found = re.findall(pattern_regex, content)
            if found:
                print(f"   ❌ Found {len(found)} {pattern_name} patterns in {block['id']}")
                print(f"      Examples: {found[:3]}")
                total_patterns += len(found)
    
    if total_patterns == 0:
        print(f"   ✅ SUCCESS: No unexpanded patterns in output!")
    else:
        print(f"   ❌ FAILURE: {total_patterns} patterns still unexpanded!")
    
    # Sample the actual content
    print(f"\n📄 Sample output (first file):")
    print("-"*40)
    if result.content_blocks:
        first_block = result.content_blocks[0]
        sample = first_block.get('compressed', '')[:500]
        print(sample)
    print("-"*40)
    
    return total_patterns == 0  # Return True if successful

if __name__ == "__main__":
    success = asyncio.run(test_full_expansion())
    
    if success:
        print("\n✅ PATTERN EXPANSION TEST PASSED!")
    else:
        print("\n❌ PATTERN EXPANSION TEST FAILED!")