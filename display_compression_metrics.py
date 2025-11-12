#!/usr/bin/env python3
"""
Display Compression Metrics - Backend metrics logging
"""

import logging
from datetime import datetime
from typing import Dict, Any

def display_compression_metrics(result: Dict[str, Any], filename: str = "unknown"):
    """
    Display comprehensive compression metrics to backend console
    """
    
    print(f"\n{'='*60}")
    print(f"🗜️ COMPRESSION METRICS - {datetime.now().strftime('%H:%M:%S')}")
    print(f"{'='*60}")
    
    # File info
    print(f"📄 FILE: {filename}")
    
    # Character metrics
    original_chars = result.get('original_chars', result.get('original_size', 0))
    compressed_chars = result.get('compressed_chars', result.get('compressed_size', 0))
    char_ratio = result.get('char_ratio', result.get('compression_ratio', 1.0))
    
    print(f"\n📝 CHARACTER COMPRESSION:")
    print(f"   Original:    {original_chars:,} chars")
    print(f"   Compressed:  {compressed_chars:,} chars")
    print(f"   Ratio:       {char_ratio:.1f}x")
    print(f"   Reduction:   {(1 - 1/char_ratio) * 100:.1f}%")
    
    # Token metrics
    original_tokens = result.get('original_tokens', original_chars // 4)
    compressed_tokens = result.get('compressed_tokens', compressed_chars // 4)
    token_ratio = result.get('token_ratio', original_tokens / max(1, compressed_tokens))
    
    print(f"\n🪙 TOKEN COMPRESSION:")
    print(f"   Original:    {original_tokens:,} tokens")
    print(f"   Compressed:  {compressed_tokens:,} tokens")
    print(f"   Ratio:       {token_ratio:.1f}x")
    print(f"   Reduction:   {(1 - 1/token_ratio) * 100:.1f}%")
    
    # Method and patterns
    method = result.get('method', 'unknown')
    patterns_count = len(result.get('patterns', {}))
    
    print(f"\n🔧 COMPRESSION METHOD:")
    print(f"   Method:      {method}")
    print(f"   Patterns:    {patterns_count}")
    
    # Fidelity scores
    fidelity = result.get('fidelity', {})
    if fidelity:
        print(f"\n🎯 FIDELITY SCORES:")
        print(f"   Syntactic:   {fidelity.get('syntactic', 0):.1%}")
        print(f"   Semantic:    {fidelity.get('semantic', 0):.1%}")
        print(f"   Word Match:  {fidelity.get('word_match', 0):.1%}")
    
    # Special modes
    if result.get('generation_mode'):
        print(f"\n🎯 GENERATION MODE: Content preserved for LLM")
    if result.get('validated'):
        print(f"\n✅ VALIDATION: Simultaneous compression/decompression verified")
    
    # Performance indicators
    if char_ratio >= 50:
        print(f"\n🔥 PERFORMANCE: Excellent (Deduplication)")
    elif char_ratio >= 20:
        print(f"\n⚡ PERFORMANCE: Very Good (Pattern Extraction)")
    elif char_ratio >= 5:
        print(f"\n🎯 PERFORMANCE: Good (Smart Clustering)")
    elif char_ratio >= 2:
        print(f"\n📦 PERFORMANCE: Moderate (Basic Compression)")
    else:
        print(f"\n⚠️ PERFORMANCE: Minimal compression achieved")
    
    print(f"{'='*60}\n")
    
    # Also log to Python logger if available
    logger = logging.getLogger('hydracompress')
    if logger.handlers:
        logger.info(
            f"Compressed {filename}: {original_chars:,} → {compressed_chars:,} chars "
            f"({char_ratio:.1f}x compression, {patterns_count} patterns)"
        )

def display_batch_metrics(results: list):
    """
    Display metrics for a batch of files
    """
    if not results:
        return
    
    print(f"\n{'='*60}")
    print(f"📊 BATCH COMPRESSION SUMMARY")
    print(f"{'='*60}")
    
    total_original = sum(r.get('original_chars', r.get('original_size', 0)) for r in results)
    total_compressed = sum(r.get('compressed_chars', r.get('compressed_size', 0)) for r in results)
    overall_ratio = total_original / max(1, total_compressed)
    
    print(f"Files processed: {len(results)}")
    print(f"Total original:  {total_original:,} chars")
    print(f"Total compressed: {total_compressed:,} chars")
    print(f"Overall ratio:   {overall_ratio:.1f}x")
    print(f"Space saved:     {total_original - total_compressed:,} chars ({(1-1/overall_ratio)*100:.1f}%)")
    
    # Show distribution of compression ratios
    ratios = [r.get('char_ratio', r.get('compression_ratio', 1.0)) for r in results]
    
    excellent = sum(1 for r in ratios if r >= 50)
    very_good = sum(1 for r in ratios if 20 <= r < 50)
    good = sum(1 for r in ratios if 5 <= r < 20)
    moderate = sum(1 for r in ratios if 2 <= r < 5)
    minimal = sum(1 for r in ratios if r < 2)
    
    print(f"\nCompression quality distribution:")
    if excellent > 0:
        print(f"   🔥 Excellent (50x+):     {excellent} files")
    if very_good > 0:
        print(f"   ⚡ Very Good (20-50x):   {very_good} files")
    if good > 0:
        print(f"   🎯 Good (5-20x):        {good} files")
    if moderate > 0:
        print(f"   📦 Moderate (2-5x):     {moderate} files")
    if minimal > 0:
        print(f"   ⚠️ Minimal (<2x):       {minimal} files")
    
    print(f"{'='*60}\n")

def log_compression_attempt(filename: str, original_size: int, error: str = None):
    """
    Log compression attempts (successful or failed)
    """
    timestamp = datetime.now().strftime('%H:%M:%S')
    
    if error:
        print(f"\n❌ [{timestamp}] COMPRESSION FAILED")
        print(f"   File: {filename}")
        print(f"   Size: {original_size:,} chars")
        print(f"   Error: {error}")
    else:
        print(f"\n🔄 [{timestamp}] COMPRESSION STARTED")
        print(f"   File: {filename}")
        print(f"   Size: {original_size:,} chars")

if __name__ == "__main__":
    # Test the metrics display
    test_result = {
        'original_chars': 10000,
        'compressed_chars': 2000,
        'char_ratio': 5.0,
        'original_tokens': 2500,
        'compressed_tokens': 500,
        'token_ratio': 5.0,
        'method': 'pattern_extraction',
        'patterns': {'@PAT001': 'def process', '@PAT002': 'import os'},
        'fidelity': {'syntactic': 0.95, 'semantic': 0.98, 'word_match': 1.0}
    }
    
    display_compression_metrics(test_result, "test_file.py")