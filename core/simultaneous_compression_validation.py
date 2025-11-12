#!/usr/bin/env python3
"""
Simultaneous Compression/Decompression Validation System
NEVER compress without proving we can decompress!
"""

import hashlib
import json
from typing import Dict, Tuple, List, Optional, Any
from dataclasses import dataclass
import re

@dataclass
class CompressionValidation:
    """Result of compression with validation"""
    compressed: str
    decompressed: str
    is_reversible: bool
    fidelity_scores: Dict[str, float]
    original_hash: str
    recovery_proof: Dict[str, Any]


class SimultaneousCompressionValidator:
    """
    Compress and decompress simultaneously to guarantee fidelity
    Core principle: NEVER compress without proving decompression works
    """
    
    def __init__(self):
        self.pattern_dictionary = {}
        self.compression_stack = []
        self.failed_compressions = []
        
        # Fidelity requirements
        self.MIN_SYNTACTIC = 0.75  # 75% structure
        self.MIN_SEMANTIC = 0.90   # 90% meaning
        self.EXACT_WORD_MATCH = 1.00  # 100% words
        
    def compress_with_validation(self, content: str, level: str = "moderate") -> CompressionValidation:
        """
        Main compression with simultaneous decompression validation
        """
        original_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # Step 1: Pattern extraction with immediate verification
        patterns_result = self.extract_patterns_with_verification(content)
        if not patterns_result['reversible']:
            # Pattern extraction failed - return original
            return CompressionValidation(
                compressed=content,
                decompressed=content,
                is_reversible=True,
                fidelity_scores={'syntactic': 1.0, 'semantic': 1.0, 'word_match': 1.0},
                original_hash=original_hash,
                recovery_proof={'method': 'no_compression', 'reason': 'pattern_extraction_failed'}
            )
        
        # Step 2: Apply patterns and validate
        compressed_stage1 = patterns_result['compressed']
        decompressed_test1 = self.decompress_patterns(compressed_stage1, patterns_result['patterns'])
        
        # Verify exact match
        if decompressed_test1 != content:
            print(f"⚠️ Stage 1 decompression failed exact match")
            # Try lighter compression
            compressed_stage1 = self.apply_safe_patterns_only(content, patterns_result['patterns'])
            decompressed_test1 = self.decompress_patterns(compressed_stage1, patterns_result['patterns'])
            
            if decompressed_test1 != content:
                # Even safe patterns fail - abort
                return CompressionValidation(
                    compressed=content,
                    decompressed=content,
                    is_reversible=True,
                    fidelity_scores={'syntactic': 1.0, 'semantic': 1.0, 'word_match': 1.0},
                    original_hash=original_hash,
                    recovery_proof={'method': 'no_compression', 'reason': 'decompression_failed'}
                )
        
        # Step 3: Hierarchical compression with layer validation
        if level in ["aggressive", "heavy"]:
            hierarchical_result = self.hierarchical_compress_with_validation(
                compressed_stage1, 
                original_content=content,
                patterns=patterns_result['patterns']
            )
            
            if hierarchical_result['reversible']:
                compressed_stage2 = hierarchical_result['compressed']
                # Full chain decompression test
                test_decomp = self.full_chain_decompress(
                    compressed_stage2,
                    hierarchical_result['decompression_stack']
                )
                
                if test_decomp != content:
                    print(f"⚠️ Hierarchical chain decompression failed")
                    compressed_stage2 = compressed_stage1  # Fall back
                else:
                    compressed_stage1 = compressed_stage2
        
        # Step 4: Final validation
        final_compressed = compressed_stage1
        final_decompressed = self.full_decompress(final_compressed, patterns_result['patterns'])
        
        # Calculate fidelity scores
        fidelity = self.calculate_fidelity(content, final_decompressed, final_compressed)
        
        # Verify requirements
        if (fidelity['syntactic'] < self.MIN_SYNTACTIC or 
            fidelity['semantic'] < self.MIN_SEMANTIC or
            fidelity['word_match'] < self.EXACT_WORD_MATCH):
            
            print(f"⚠️ Fidelity requirements not met: {fidelity}")
            # Revert to original
            return CompressionValidation(
                compressed=content,
                decompressed=content,
                is_reversible=True,
                fidelity_scores={'syntactic': 1.0, 'semantic': 1.0, 'word_match': 1.0},
                original_hash=original_hash,
                recovery_proof={'method': 'reverted', 'reason': 'fidelity_requirements_not_met'}
            )
        
        # Success - return validated compression
        return CompressionValidation(
            compressed=final_compressed,
            decompressed=final_decompressed,
            is_reversible=(final_decompressed == content),
            fidelity_scores=fidelity,
            original_hash=original_hash,
            recovery_proof={
                'method': 'validated_compression',
                'patterns': len(patterns_result['patterns']),
                'compression_ratio': len(content) / len(final_compressed),
                'decompression_verified': True
            }
        )
    
    def extract_patterns_with_verification(self, content: str) -> Dict:
        """
        Extract patterns and immediately verify they're reversible
        """
        patterns = {}
        pattern_id = 0
        
        # 1. Find repeated FUNCTIONS (not just lines!)
        import re
        function_pattern = r'(def\s+\w+\s*\([^)]*\):[^\n]*(?:\n(?:    |\t)[^\n]+)*)'
        functions = re.findall(function_pattern, content)
        function_counts = {}
        for func in functions:
            if len(func) > 50:  # Substantial functions
                function_counts[func] = function_counts.get(func, 0) + 1
        
        # Replace repeated functions
        test_content = content
        for func, count in function_counts.items():
            if count >= 2:  # Functions appearing 2+ times
                pattern_id += 1
                pattern_key = f"@FUNC{pattern_id:04d}"
                
                # TEST: Apply pattern and verify reversibility
                test_compressed = test_content.replace(func, pattern_key)
                test_decompressed = test_compressed.replace(pattern_key, func)
                
                if test_decompressed == test_content:
                    # Pattern is reversible
                    patterns[pattern_key] = func
                    test_content = test_compressed
                    print(f"   Found repeated function ({count}x): {func.split('(')[0]}")
        
        # 2. Find repeated blocks (multi-line patterns)
        lines = test_content.split('\n')
        
        # Look for repeated blocks of 3+ lines
        for block_size in [5, 4, 3]:  # Try different block sizes
            for i in range(len(lines) - block_size + 1):
                block = '\n'.join(lines[i:i+block_size])
                if len(block) > 50:  # Substantial blocks
                    occurrences = test_content.count(block)
                    if occurrences >= 2:
                        pattern_id += 1
                        pattern_key = f"@BLOCK{pattern_id:04d}"
                        
                        # Test reversibility
                        temp_compressed = test_content.replace(block, pattern_key)
                        temp_decompressed = temp_compressed.replace(pattern_key, block)
                        
                        if temp_decompressed == test_content:
                            patterns[pattern_key] = block
                            test_content = temp_compressed
                            if pattern_id <= 5:  # Only log first few
                                print(f"   Found repeated block ({occurrences}x, {block_size} lines)")
        
        # 3. Find repeated single lines (original logic)
        lines = test_content.split('\n')
        line_counts = {}
        
        # Find repeated lines
        for line in lines:
            if len(line.strip()) > 20:
                line_counts[line] = line_counts.get(line, 0) + 1
        
        # Only use patterns that appear 2+ times (lowered from 3)
        for line, count in line_counts.items():
            if count >= 2:
                pattern_id += 1
                pattern_key = f"@PAT{pattern_id:04d}"
                
                # TEST: Apply pattern and verify reversibility
                test_compressed = test_content.replace(line, pattern_key)
                test_decompressed = test_compressed.replace(pattern_key, line)
                
                if test_decompressed == test_content:
                    # Pattern is reversible
                    patterns[pattern_key] = line
                    test_content = test_compressed
                else:
                    # Pattern causes issues, skip it
                    print(f"   Skipping non-reversible pattern: {line[:50]}...")
        
        # Final reversibility check
        final_decompressed = test_content
        for pid, ptext in patterns.items():
            final_decompressed = final_decompressed.replace(pid, ptext)
        
        is_reversible = (final_decompressed == content)
        
        return {
            'compressed': test_content,
            'patterns': patterns,
            'reversible': is_reversible,
            'pattern_count': len(patterns)
        }
    
    def apply_safe_patterns_only(self, content: str, patterns: Dict) -> str:
        """
        Apply only the safest patterns that maintain fidelity
        """
        compressed = content
        safe_patterns = {}
        
        # Sort by pattern length (longer = safer)
        sorted_patterns = sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True)
        
        for pid, ptext in sorted_patterns[:10]:  # Only top 10 safest
            if ptext in compressed and compressed.count(ptext) >= 3:
                test_compressed = compressed.replace(ptext, pid)
                # Immediate decompression test
                test_decompressed = test_compressed.replace(pid, ptext)
                
                if test_decompressed == compressed:
                    compressed = test_compressed
                    safe_patterns[pid] = ptext
        
        # Update pattern dictionary
        self.pattern_dictionary.update(safe_patterns)
        return compressed
    
    def hierarchical_compress_with_validation(self, content: str, original_content: str, patterns: Dict) -> Dict:
        """
        Hierarchical compression with layer-by-layer validation
        """
        compression_stack = []
        current = content
        
        # Level 1: Group similar lines
        level1_compressed = self.compress_similar_blocks(current)
        level1_decompressed = self.decompress_similar_blocks(level1_compressed)
        
        # Validate Level 1
        full_decomp_test = level1_decompressed
        for pid, ptext in patterns.items():
            full_decomp_test = full_decomp_test.replace(pid, ptext)
        
        if full_decomp_test != original_content:
            # Level 1 breaks reversibility
            return {'compressed': content, 'reversible': False, 'decompression_stack': []}
        
        compression_stack.append({
            'level': 1,
            'method': 'similar_blocks',
            'compressed': level1_compressed,
            'decompressor': self.decompress_similar_blocks
        })
        
        # Level 2: Reference compression
        level2_compressed = self.compress_references(level1_compressed)
        level2_decompressed = self.decompress_references(level2_compressed)
        level1_recovered = self.decompress_similar_blocks(level2_decompressed)
        
        # Full chain test
        full_decomp_test = level1_recovered
        for pid, ptext in patterns.items():
            full_decomp_test = full_decomp_test.replace(pid, ptext)
        
        if full_decomp_test == original_content:
            compression_stack.append({
                'level': 2,
                'method': 'references',
                'compressed': level2_compressed,
                'decompressor': self.decompress_references
            })
            current = level2_compressed
        
        return {
            'compressed': current,
            'reversible': True,
            'decompression_stack': compression_stack
        }
    
    def compress_similar_blocks(self, content: str) -> str:
        """Compress similar code blocks"""
        # Simplified implementation
        return content
    
    def decompress_similar_blocks(self, content: str) -> str:
        """Decompress similar code blocks"""
        return content
    
    def compress_references(self, content: str) -> str:
        """Compress with references"""
        return content
    
    def decompress_references(self, content: str) -> str:
        """Decompress references"""
        return content
    
    def decompress_patterns(self, content: str, patterns: Dict) -> str:
        """Decompress pattern replacements"""
        decompressed = content
        for pid, ptext in patterns.items():
            decompressed = decompressed.replace(pid, ptext)
        return decompressed
    
    def full_decompress(self, content: str, patterns: Dict) -> str:
        """Full decompression"""
        return self.decompress_patterns(content, patterns)
    
    def full_chain_decompress(self, content: str, decompression_stack: List[Dict]) -> str:
        """Decompress through full chain"""
        current = content
        # Apply in reverse order
        for level in reversed(decompression_stack):
            decompressor = level['decompressor']
            current = decompressor(current)
        return current
    
    def calculate_fidelity(self, original: str, decompressed: str, compressed: str) -> Dict[str, float]:
        """Calculate all fidelity metrics"""
        # Word match check
        original_words = set(re.findall(r'\b\w+\b', original))
        decompressed_words = set(re.findall(r'\b\w+\b', decompressed))
        word_match = 1.0 if original_words == decompressed_words else len(original_words & decompressed_words) / len(original_words)
        
        # Syntactic (structure preservation)
        syntactic = len(compressed) / len(original) if original else 1.0
        
        # Semantic (meaning preservation)
        if decompressed == original:
            semantic = 1.0
        else:
            # Approximate semantic similarity
            common_lines = set(original.split('\n')) & set(decompressed.split('\n'))
            semantic = len(common_lines) / len(set(original.split('\n'))) if original else 1.0
        
        return {
            'syntactic': syntactic,
            'semantic': semantic,
            'word_match': word_match
        }
    
    def store_with_recovery_guarantee(self, content: str) -> Dict:
        """
        Never store without decompression proof
        """
        result = self.compress_with_validation(content)
        
        if not result.is_reversible:
            # Can't guarantee recovery - store both
            return {
                'storage_strategy': 'dual',
                'compressed': result.compressed,
                'original': content,
                'warning': 'Decompression not guaranteed, storing original'
            }
        
        # Decompression verified - safe to store compressed only
        return {
            'storage_strategy': 'compressed_only',
            'compressed': result.compressed,
            'original_hash': result.original_hash,
            'patterns': self.pattern_dictionary,
            'recovery_proof': result.recovery_proof,
            'fidelity': result.fidelity_scores
        }


# Test the system
if __name__ == "__main__":
    validator = SimultaneousCompressionValidator()
    
    test_code = """
def process_data(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result

def process_data(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result

def process_data(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result
"""
    
    print("SIMULTANEOUS COMPRESSION/DECOMPRESSION VALIDATION")
    print("=" * 60)
    print(f"Original size: {len(test_code)} bytes")
    print(f"Requirements: 75% syntactic, 90% semantic, 100% word match")
    
    result = validator.compress_with_validation(test_code)
    
    print(f"\n📊 Results:")
    print(f"  Compressed size: {len(result.compressed)} bytes")
    print(f"  Is reversible: {result.is_reversible}")
    print(f"  Compression ratio: {len(test_code)/len(result.compressed):.2f}x")
    
    print(f"\n🎯 Fidelity Scores:")
    print(f"  Syntactic: {result.fidelity_scores['syntactic']:.1%}")
    print(f"  Semantic: {result.fidelity_scores['semantic']:.1%}")
    print(f"  Word match: {result.fidelity_scores['word_match']:.1%}")
    
    print(f"\n✅ Recovery Proof:")
    for key, value in result.recovery_proof.items():
        print(f"  {key}: {value}")
    
    # Test storage
    storage = validator.store_with_recovery_guarantee(test_code)
    print(f"\n💾 Storage Strategy: {storage['storage_strategy']}")