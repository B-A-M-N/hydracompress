#!/usr/bin/env python3
"""
CRITICAL: Decompress before sending to LLM
The LLM needs actual code, not compression markers!
"""

import re
from typing import Dict, List, Optional, Tuple
import json
from pathlib import Path

class DecompressForGeneration:
    """
    Always decompress content before sending to LLM
    Otherwise LLM gets @pattern markers and outputs garbage
    """
    
    def __init__(self):
        self.GENERATION_MODE_MAX_COMPRESSION = 2.0  # Max 2x for generation
        self.MIN_CONTENT_FOR_GENERATION = 0.5  # Keep 50% minimum
        self.MAX_PATTERN_MARKERS = 0.1  # Max 10% can be markers
        
    def decompress_for_llm(self, compressed_content: str, pattern_dict: Dict[str, str]) -> Tuple[str, Dict]:
        """
        ALWAYS decompress before sending to LLM
        """
        print("\n🔄 DECOMPRESSING FOR LLM GENERATION")
        print("=" * 60)
        
        # Count pattern markers
        pattern_markers = re.findall(r'@[A-Z]+\d+', compressed_content)
        marker_ratio = len(pattern_markers) / max(1, len(compressed_content.split()))
        
        print(f"📊 Pattern markers found: {len(pattern_markers)}")
        print(f"📊 Marker ratio: {marker_ratio:.1%}")
        
        if marker_ratio > self.MAX_PATTERN_MARKERS:
            print(f"⚠️ Too many markers ({marker_ratio:.1%} > {self.MAX_PATTERN_MARKERS:.1%})")
            print(f"   LLM would receive compression artifacts!")
        
        # Decompress ALL patterns
        decompressed = compressed_content
        patterns_expanded = 0
        
        for pattern_id, pattern_text in pattern_dict.items():
            if pattern_id in decompressed:
                decompressed = decompressed.replace(pattern_id, pattern_text)
                patterns_expanded += 1
        
        print(f"✅ Expanded {patterns_expanded} patterns")
        print(f"📏 Decompressed size: {len(decompressed)} chars")
        
        # Verify no markers remain
        remaining_markers = re.findall(r'@[A-Z]+\d+', decompressed)
        if remaining_markers:
            print(f"⚠️ WARNING: {len(remaining_markers)} markers still present!")
            print(f"   Missing patterns: {remaining_markers[:5]}")
        else:
            print(f"✅ All patterns successfully decompressed")
        
        return decompressed, {
            'original_compressed_size': len(compressed_content),
            'decompressed_size': len(decompressed),
            'patterns_expanded': patterns_expanded,
            'remaining_markers': len(remaining_markers),
            'safe_for_llm': len(remaining_markers) == 0
        }
    
    def check_generation_safety(self, content: str) -> Dict:
        """
        Check if content is safe for LLM generation
        """
        # Look for compression artifacts
        artifacts = {
            'pattern_markers': re.findall(r'@[A-Z]+\d+', content),
            'doc_markers': re.findall(r'@doc_\d+', content),
            'compression_refs': re.findall(r'@(pattern|class|func|imp|com)[:_]\w+', content)
        }
        
        total_artifacts = sum(len(v) for v in artifacts.values())
        
        # Check content quality
        lines = content.split('\n')
        code_lines = [l for l in lines if l.strip() and not l.strip().startswith('#')]
        
        return {
            'total_artifacts': total_artifacts,
            'artifact_types': {k: len(v) for k, v in artifacts.items()},
            'code_lines': len(code_lines),
            'safe_for_generation': total_artifacts < 5,
            'recommendation': 'decompress' if total_artifacts > 5 else 'ok'
        }
    
    def prepare_for_generation(self, files: List[Dict], task_type: str = "code_generation") -> List[Dict]:
        """
        Prepare files for LLM generation task
        """
        print(f"\n🎯 PREPARING {len(files)} FILES FOR {task_type.upper()}")
        print("=" * 60)
        
        prepared_files = []
        
        for file_data in files:
            content = file_data.get('content', '')
            pattern_dict = file_data.get('patterns', {})
            
            # Check if content needs decompression
            safety_check = self.check_generation_safety(content)
            
            if not safety_check['safe_for_generation']:
                print(f"\n📄 {file_data.get('name', 'unknown')}:")
                print(f"   ⚠️ Found {safety_check['total_artifacts']} compression artifacts")
                print(f"   🔄 Decompressing for LLM...")
                
                # Decompress
                decompressed, stats = self.decompress_for_llm(content, pattern_dict)
                
                prepared_files.append({
                    'name': file_data.get('name'),
                    'content': decompressed,
                    'was_decompressed': True,
                    'decompression_stats': stats
                })
            else:
                # Content is safe as-is
                prepared_files.append({
                    'name': file_data.get('name'),
                    'content': content,
                    'was_decompressed': False
                })
        
        # Summary
        decompressed_count = sum(1 for f in prepared_files if f.get('was_decompressed'))
        print(f"\n📊 PREPARATION SUMMARY:")
        print(f"   Files decompressed: {decompressed_count}/{len(files)}")
        print(f"   Ready for LLM: ✅")
        
        return prepared_files
    
    def validate_no_compression_artifacts(self, generated_output: str) -> Dict:
        """
        Check if LLM output contains compression artifacts
        """
        artifacts_found = {
            '@pattern': re.findall(r'@pattern[:\s]\w+', generated_output),
            '@doc_': re.findall(r'@doc_\d+', generated_output),
            '@P/FUNC/CLS': re.findall(r'@(P|FUNC|CLS|IMP|COM)\d+', generated_output),
            'compression_refs': re.findall(r'@\w+:\w+', generated_output)
        }
        
        total = sum(len(v) for v in artifacts_found.values())
        
        if total > 0:
            print(f"\n❌ LLM OUTPUT CONTAINS COMPRESSION ARTIFACTS!")
            print(f"   This means LLM received compressed input")
            for artifact_type, instances in artifacts_found.items():
                if instances:
                    print(f"   {artifact_type}: {len(instances)} found")
                    print(f"      Examples: {instances[:3]}")
        
        return {
            'clean': total == 0,
            'artifacts_found': total,
            'artifact_details': artifacts_found,
            'diagnosis': 'LLM received compressed input' if total > 0 else 'Output is clean'
        }


class GenerationModeCompressor:
    """
    Special compression mode for code generation tasks
    Light compression only - preserve structure for LLM
    """
    
    def __init__(self):
        self.MAX_COMPRESSION = 2.0  # Never exceed 2x for generation
        self.MIN_RETENTION = 0.5    # Keep at least 50% of content
        
    def compress_for_generation(self, content: str) -> Tuple[str, Dict]:
        """
        Light compression for generation tasks
        """
        original_size = len(content)
        
        # Only extract the most obvious patterns
        patterns = {}
        compressed = content
        
        # Find only exact duplicate functions (appearing 3+ times)
        functions = re.findall(r'(def \w+\([^)]*\):.*?)(?=\ndef |\nclass |\Z)', content, re.DOTALL)
        func_counts = {}
        for func in functions:
            if len(func) > 100:  # Only substantial functions
                func_counts[func] = func_counts.get(func, 0) + 1
        
        # Replace only functions appearing 3+ times
        pattern_id = 0
        for func, count in func_counts.items():
            if count >= 3:
                pattern_id += 1
                pattern_key = f"@GENFUNC{pattern_id}"
                patterns[pattern_key] = func
                compressed = compressed.replace(func, pattern_key)
                
                # Check compression ratio
                current_ratio = original_size / len(compressed)
                if current_ratio >= self.MAX_COMPRESSION:
                    break
        
        # Final safety check
        final_ratio = original_size / len(compressed) if compressed else 1.0
        retention = len(compressed) / original_size
        
        if final_ratio > self.MAX_COMPRESSION or retention < self.MIN_RETENTION:
            # Too much compression, return original
            return content, {}
        
        return compressed, patterns


# Test the decompression system
if __name__ == "__main__":
    decompressor = DecompressForGeneration()
    
    # Simulate compressed content with artifacts
    compressed = """
@doc_9
def compress(self, content):
    @pattern:import_block_1
    @class:CompressionEngine
    pass

@doc_36
@FUNC0001
"""
    
    patterns = {
        '@FUNC0001': 'def decompress(self, data):\n    return self.expand_patterns(data)',
        '@pattern:import_block_1': 'import os\nimport sys\nfrom typing import Dict'
    }
    
    print("DECOMPRESS FOR GENERATION TEST")
    print("=" * 60)
    print("Compressed content (what LLM would receive):")
    print(compressed)
    print("\n" + "-" * 60)
    
    # Check safety
    safety = decompressor.check_generation_safety(compressed)
    print(f"\nSafety check: {safety}")
    
    # Decompress
    decompressed, stats = decompressor.decompress_for_llm(compressed, patterns)
    print(f"\nDecompressed content (what LLM should receive):")
    print(decompressed)
    
    # Validate output
    test_output = "@doc_9 implementation with @pattern:compress"
    validation = decompressor.validate_no_compression_artifacts(test_output)
    print(f"\nOutput validation: {validation}")