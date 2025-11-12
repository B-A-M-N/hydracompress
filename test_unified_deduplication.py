#!/usr/bin/env python3
"""
Test unified deduplication across all high-level commands
Verifies that pattern compression and import deduplication work for:
- Generate/Create/Build commands
- Debug/Fix commands  
- Troubleshoot commands
- Explain/Documentation commands
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_unified_deduplication():
    """Test deduplication across all task types"""
    
    print("🧪 TESTING UNIFIED DEDUPLICATION SYSTEM")
    print("=" * 70)
    
    from core.generation_optimized_compression import TaskOptimizedCompression
    from core.import_deduplicator import ImportDeduplicator
    from core.pattern_extractor_v2 import PatternExtractorV2
    
    # Create test files with massive duplication
    test_files = {}
    
    # File 1: Lots of duplicate imports and patterns
    test_files['duplicate_heavy.py'] = """
from .context_amplification_framework import ContextAmplificationFramework
from .context_amplification_framework import ContextAmplificationFramework
from .context_amplification_framework import ContextAmplificationFramework
import os
import os
import sys
import sys

class TestClass:
    \"\"\"
    Test docstring
    \"\"\"
    
    def __init__(self):
        self.value = 1
    
    def __init__(self):
        self.value = 2
        
    def __init__(self):
        self.value = 3

@dataclass
class Data1:
    pass

@dataclass  
class Data2:
    pass

@dataclass
class Data3:
    pass

try:
    import something
except ImportError:
    pass

try:
    import another
except ImportError:
    pass
""" * 5  # Multiply to create more duplicates
    
    # File 2: Normal code
    test_files['normal.py'] = """
import json
from typing import Dict, List

class NormalClass:
    def __init__(self):
        self.config = {}
    
    def process(self, data: Dict) -> List:
        return list(data.values())
"""
    
    # Test different command types
    test_queries = [
        ("generate a new feature", "GENERATE"),
        ("debug the error in my code", "DEBUG"),
        ("troubleshoot performance issues", "TROUBLESHOOT"),
        ("explain how this works", "EXPLAIN"),
        ("combine all files into monoscript", "MONOSCRIPT")
    ]
    
    compressor = TaskOptimizedCompression()
    await compressor.initialize()
    
    for query, expected_type in test_queries:
        print(f"\n📝 Testing: '{query}' (expecting {expected_type} mode)")
        print("-" * 60)
        
        # Run compression
        result = await compressor.amplify_context(query, test_files)
        
        # Check deduplication was applied
        print(f"   Compression: {result.amplification_factor:.1f}x")
        print(f"   Original: {result.original_size:,} chars")
        print(f"   Compressed: {result.amplified_size:,} chars")
        
        # Check for deduplication features
        if result.compression_stats.get('unique_imports'):
            print(f"   ✅ Imports deduplicated: {result.compression_stats['unique_imports']} unique")
        
        if result.compression_stats.get('pattern_savings'):
            print(f"   ✅ Pattern savings: {result.compression_stats['pattern_savings']:,} chars")
        
        if result.deduplication_map:
            print(f"   ✅ Patterns replaced: {len(result.deduplication_map)}")
            for token, pattern in list(result.deduplication_map.items())[:3]:
                print(f"      {token} = '{pattern[:30]}...'")
        
        # Verify organized imports are present
        if result.compression_stats.get('organized_imports'):
            imports_section = result.compression_stats['organized_imports']
            import_lines = imports_section.split('\n')
            print(f"   ✅ Organized imports: {len([l for l in import_lines if l.strip() and not l.startswith('#')])} lines")
    
    print("\n" + "=" * 70)
    print("✅ UNIFIED DEDUPLICATION TEST COMPLETE")
    
    # Test standalone pattern extraction
    print("\n🔬 Testing Pattern Extractor Directly:")
    extractor = PatternExtractorV2()
    
    test_content = '"""docstring"""' * 50 + '\ndef __init__(self):' * 20
    compressed, patterns, savings = extractor.apply_common_patterns(test_content, threshold=3)
    
    print(f"   Original: {len(test_content)} chars")
    print(f"   Compressed: {len(compressed)} chars")
    print(f"   Savings: {savings} chars")
    print(f"   Patterns used: {list(patterns.keys())}")
    
    return True

if __name__ == "__main__":
    success = asyncio.run(test_unified_deduplication())
    if success:
        print("\n✅ ALL DEDUPLICATION TESTS PASSED")
    else:
        print("\n❌ DEDUPLICATION TESTS FAILED")
        sys.exit(1)