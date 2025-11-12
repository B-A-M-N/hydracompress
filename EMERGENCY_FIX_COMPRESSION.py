#!/usr/bin/env python3
"""
EMERGENCY FIX: Disable aggressive compression that's destroying content
The system is achieving 298x compression, leaving only 0.3% of content!
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def apply_emergency_fix():
    """Apply emergency settings to prevent content destruction"""
    
    print("=" * 80)
    print("🚨 EMERGENCY FIX: DISABLING AGGRESSIVE COMPRESSION")
    print("=" * 80)
    
    # Create emergency settings file
    emergency_settings = '''
# EMERGENCY COMPRESSION SETTINGS
# Previous: 298x compression destroying 99.7% of content
# New: Max 2-5x compression preserving content

class EmergencyCompressionSettings:
    """Emergency settings to prevent content destruction"""
    
    # HARD LIMITS - DO NOT EXCEED
    MAX_TOTAL_COMPRESSION = 2.0  # Was achieving 298x!
    MAX_STAGE_COMPRESSION = 1.5  # Per stage limit
    
    # MINIMUM CONTENT RETENTION
    MIN_CONTENT_RETENTION = 0.7  # Keep 70% minimum (was 0.3%!)
    MIN_SYNTACTIC_FIDELITY = 0.75  # Abort if below
    MIN_SEMANTIC_FIDELITY = 0.85  # Abort if below
    
    # DISABLE AGGRESSIVE FEATURES
    ENABLE_MULTI_MODAL = False  # This was destroying everything
    ENABLE_PATTERN_EXTRACTION = False  # Replacing 99% with patterns
    ENABLE_META_EMBEDDINGS = False  # Not for code generation
    
    # FOR CODE GENERATION
    CODE_GENERATION_MODE = {
        'max_compression': 1.2,  # Almost no compression
        'preserve_structure': True,
        'preserve_syntax': True,
        'preserve_comments': True,
        'decompression_before_llm': True  # CRITICAL!
    }
    
    # PATTERN EXTRACTION LIMITS (if enabled)
    PATTERN_SETTINGS = {
        'enabled': False,  # OFF for now
        'max_pattern_replacement': 0.1,  # Max 10% can be patterns
        'min_pattern_length': 50,  # Don't replace small patterns
        'preserve_keywords': True,
        'preserve_structure': True
    }

EMERGENCY_SETTINGS = EmergencyCompressionSettings()
'''
    
    # Write emergency settings
    with open('emergency_compression_settings.py', 'w') as f:
        f.write(emergency_settings)
    
    print("\n✅ Created emergency_compression_settings.py")
    print("\n📊 NEW LIMITS:")
    print("  • MAX compression: 2x (was 298x)")
    print("  • MIN content retention: 70% (was 0.3%)")
    print("  • Multi-modal: DISABLED")
    print("  • Pattern extraction: DISABLED")
    print("  • Meta-embeddings: DISABLED")
    
    print("\n🔧 For code generation:")
    print("  • Max compression: 1.2x")
    print("  • Structure preserved: TRUE")
    print("  • Decompression before LLM: TRUE")
    
    print("\n" + "=" * 80)
    print("⚠️  CRITICAL CHANGES NEEDED IN hydracompress.py:")
    print("-" * 80)
    print("""
1. In compress() method, add at the top:
   from emergency_compression_settings import EMERGENCY_SETTINGS
   
   if EMERGENCY_SETTINGS.MAX_TOTAL_COMPRESSION:
       # Override all compression
       if len(content) / len(compressed) > EMERGENCY_SETTINGS.MAX_TOTAL_COMPRESSION:
           return {'compressed': content, 'compression_ratio': 1.0}

2. Disable multi-modal compression:
   if False:  # WAS: if self.integrated_features and self.integrated_features.is_feature_active('multimodal')
       # Skip multi-modal completely

3. Add content check after Stage 1:
   if len(compressed_content) < len(content) * 0.7:
       # Compression too aggressive, use original
       compressed_content = content
       patterns = {}

4. Before sending to LLM:
   # DECOMPRESS FIRST!
   if 'compressed' in data:
       data = self.decompress(data['compressed'], data['patterns'])
""")
    
    print("\n" + "=" * 80)
    print("🚨 IMMEDIATE ACTION REQUIRED:")
    print("  1. Apply these settings NOW")
    print("  2. Test with ORIGINAL content (no compression)")
    print("  3. Gradually enable compression (max 2x)")
    print("  4. NEVER exceed 5x for code generation")
    print("=" * 80)

if __name__ == "__main__":
    apply_emergency_fix()