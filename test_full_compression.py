#!/usr/bin/env python3
"""
Test full compression with ALL core files
This should load 70+ files and achieve 5-10x compression
"""

import asyncio
from pathlib import Path
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_full_compression():
    """Load ALL core files and compress them properly"""
    
    # Load all Python files from core directory
    core_dir = Path(__file__).parent / 'core'
    
    print(f"\n{'='*60}")
    print("🚀 FULL COMPRESSION TEST - ALL CORE FILES")
    print(f"{'='*60}\n")
    
    # Get all Python files
    python_files = list(core_dir.glob('*.py'))
    print(f"📂 Found {len(python_files)} Python files in core/")
    
    if len(python_files) < 50:
        print(f"⚠️ WARNING: Expected 50+ files, only found {len(python_files)}")
        print("Searching recursively...")
        python_files = list(core_dir.rglob('*.py'))
        print(f"📂 Found {len(python_files)} Python files (recursive)")
    
    # Load file contents
    files_dict = {}
    total_size = 0
    
    for filepath in python_files:
        try:
            content = filepath.read_text(encoding='utf-8')
            rel_path = filepath.relative_to(core_dir.parent)
            files_dict[str(rel_path)] = content
            total_size += len(content)
            print(f"  ✓ {rel_path.name}: {len(content):,} chars")
        except Exception as e:
            print(f"  ✗ Failed to load {filepath.name}: {e}")
    
    print(f"\n📊 LOADED FILES:")
    print(f"   Total files: {len(files_dict)}")
    print(f"   Total size: {total_size:,} chars")
    print(f"   Average size: {total_size // len(files_dict):,} chars/file")
    
    if len(files_dict) < 50:
        print("\n❌ CRITICAL: Not enough files loaded!")
        print("Loading ALL Python files from project...")
        
        # Load from entire project
        project_dir = Path(__file__).parent
        all_python_files = list(project_dir.glob('**/*.py'))
        
        # Filter out test files and __pycache__
        all_python_files = [
            f for f in all_python_files 
            if '__pycache__' not in str(f) and 'test_' not in f.name
        ][:100]  # Limit to 100 files
        
        files_dict = {}
        total_size = 0
        
        for filepath in all_python_files:
            try:
                content = filepath.read_text(encoding='utf-8')
                rel_path = filepath.relative_to(project_dir)
                files_dict[str(rel_path)] = content
                total_size += len(content)
            except:
                pass
        
        print(f"\n📊 EXPANDED LOAD:")
        print(f"   Total files: {len(files_dict)}")
        print(f"   Total size: {total_size:,} chars")
    
    # Now compress with proper settings
    print(f"\n{'='*60}")
    print("🗜️ COMPRESSING WITH GENERATION OPTIMIZATION")
    print(f"{'='*60}\n")
    
    compressor = TaskOptimizedCompression()
    
    # Force proper compression settings
    compressor.config.token_budget = 30000  # Use full budget
    compressor.config.compression_ratios['generate'] = 10.0  # Target 10x
    
    # Run compression
    result = await compressor.amplify_context('generate a new feature', files_dict)
    
    print(f"\n{'='*60}")
    print("📊 COMPRESSION RESULTS")
    print(f"{'='*60}")
    
    # Calculate actual compression
    if hasattr(result, 'content_blocks'):
        compressed_size = sum(
            len(block.get('compressed', '')) 
            for block in result.content_blocks
        )
        compression_ratio = total_size / compressed_size if compressed_size > 0 else 1.0
        
        print(f"\n✅ COMPRESSION SUCCESSFUL:")
        print(f"   Files processed: {len(files_dict)}")
        print(f"   Original size: {total_size:,} chars")
        print(f"   Compressed size: {compressed_size:,} chars")
        print(f"   Compression ratio: {compression_ratio:.1f}x")
        if hasattr(result, 'estimated_tokens'):
            print(f"   Token usage: {result.estimated_tokens:,} / 30,000")
        else:
            print(f"   Token usage: Not available")
        
        # Check compression distribution
        light = len([b for b in result.content_blocks if b.get('compression_level') == 'light'])
        moderate = len([b for b in result.content_blocks if b.get('compression_level') == 'moderate'])
        heavy = len([b for b in result.content_blocks if b.get('compression_level') == 'heavy'])
        meta = len([b for b in result.content_blocks if 'meta' in str(b.get('compression_level', ''))])
        
        print(f"\n📊 COMPRESSION DISTRIBUTION:")
        print(f"   Light (full code): {light} files")
        print(f"   Moderate (logic preserved): {moderate} files")
        print(f"   Heavy (structure only): {heavy} files")
        print(f"   Meta-sampled: {meta} files")
        
        if compression_ratio < 5.0:
            print(f"\n⚠️ WARNING: Compression ratio {compression_ratio:.1f}x is below target (5-10x)")
            print("   Possible issues:")
            print("   - Compression settings too conservative")
            print("   - Pattern extraction not working")
            print("   - Meta-sampling disabled")
        else:
            print(f"\n✅ TARGET COMPRESSION ACHIEVED: {compression_ratio:.1f}x")
    else:
        print("\n❌ ERROR: No content blocks in result")
        print(f"Result type: {type(result)}")
        print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(test_full_compression())