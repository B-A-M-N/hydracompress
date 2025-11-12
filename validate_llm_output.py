#!/usr/bin/env python3
"""
Validate that LLM output doesn't contain compression artifacts
"""

from core.decompress_for_generation import DecompressForGeneration

def check_output(output: str):
    """Check if output contains compression artifacts"""
    decompressor = DecompressForGeneration()
    validation = decompressor.validate_no_compression_artifacts(output)
    
    if validation['clean']:
        print("✅ Output is clean - no compression artifacts detected")
    else:
        print(f"❌ Output contains {validation['artifacts_found']} compression artifacts!")
        print(f"Diagnosis: {validation['diagnosis']}")
        for artifact_type, instances in validation['artifact_details'].items():
            if instances:
                print(f"  {artifact_type}: {instances[:3]}")
    
    return validation['clean']

# Test cases
test_outputs = [
    # Bad output with compression artifacts
    """
    @doc_9
    def compress(self, content):
        @pattern:import_block_1
        @class:CompressionEngine
        pass
    
    @doc_36
    @FUNC0001
    """,
    
    # Good clean output
    """
    def compress(self, content):
        import os
        import sys
        from typing import Dict
        
        class CompressionEngine:
            def __init__(self):
                self.patterns = {}
        
        return self.decompress(content)
    """
]

print("VALIDATING LLM OUTPUTS")
print("=" * 60)

for i, output in enumerate(test_outputs, 1):
    print(f"\n📄 Output {i}:")
    check_output(output)
    print("-" * 40)