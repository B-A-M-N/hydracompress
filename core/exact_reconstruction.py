#!/usr/bin/env python3
"""
Exact reconstruction system for 100% word-perfect match
Ensures compression is fully reversible
"""

import hashlib
import json
from typing import Dict, Tuple, Optional
from dataclasses import dataclass, asdict

@dataclass
class CompressionBlock:
    """A compressed block with exact reconstruction info"""
    block_id: str
    original_hash: str  # SHA256 of original
    compressed: str     # Compressed with macros
    macros: Dict[str, str]  # Macro definitions for this block
    metadata: Dict      # Line counts, char counts, etc

class ExactReconstructor:
    """
    Guarantees 100% exact word-perfect reconstruction
    """
    
    def __init__(self):
        self.compression_map = {}
        self.verification_enabled = True
        
    def compress_with_verification(self, 
                                  content: str,
                                  block_id: str) -> CompressionBlock:
        """
        Compress content and store exact reconstruction info
        """
        # Calculate original hash
        original_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # Extract macros (simple example)
        macros = {}
        compressed = content
        
        # Find repeated lines
        lines = content.split('\n')
        line_counts = {}
        for line in lines:
            if line not in line_counts:
                line_counts[line] = 0
            line_counts[line] += 1
        
        # Create macros for repeated lines
        macro_counter = 0
        for line, count in line_counts.items():
            if count > 1 and len(line) > 10:
                macro_id = f"@L{macro_counter}"
                macros[macro_id] = line
                compressed = compressed.replace(line, macro_id)
                macro_counter += 1
        
        # Store metadata for verification
        metadata = {
            'original_lines': len(lines),
            'original_chars': len(content),
            'compressed_chars': len(compressed),
            'macro_count': len(macros),
            'newlines': content.count('\n'),
            'spaces': content.count(' '),
            'tabs': content.count('\t')
        }
        
        # Create compression block
        block = CompressionBlock(
            block_id=block_id,
            original_hash=original_hash,
            compressed=compressed,
            macros=macros,
            metadata=metadata
        )
        
        # Verify reconstruction immediately
        if self.verification_enabled:
            reconstructed = self.reconstruct(block)
            if reconstructed != content:
                raise ValueError(f"Reconstruction failed for {block_id}!")
            
            # Verify hash
            reconstructed_hash = hashlib.sha256(reconstructed.encode()).hexdigest()
            if reconstructed_hash != original_hash:
                raise ValueError(f"Hash mismatch for {block_id}!")
        
        # Store for later retrieval
        self.compression_map[block_id] = block
        
        return block
    
    def reconstruct(self, block: CompressionBlock) -> str:
        """
        Reconstruct original content with 100% accuracy
        """
        # Start with compressed content
        result = block.compressed
        
        # Apply macros in reverse order of length (longest first)
        # This prevents nested replacement issues
        sorted_macros = sorted(block.macros.items(), 
                              key=lambda x: len(x[1]), 
                              reverse=True)
        
        for macro_id, original_text in sorted_macros:
            result = result.replace(macro_id, original_text)
        
        return result
    
    def verify_exact_match(self, 
                          original: str,
                          block: CompressionBlock) -> Tuple[bool, Dict]:
        """
        Verify 100% exact match including whitespace
        """
        # Reconstruct
        reconstructed = self.reconstruct(block)
        
        # Check exact match
        exact_match = (original == reconstructed)
        
        # Calculate hash
        original_hash = hashlib.sha256(original.encode()).hexdigest()
        reconstructed_hash = hashlib.sha256(reconstructed.encode()).hexdigest()
        hash_match = (original_hash == reconstructed_hash)
        
        # Character-by-character comparison
        char_diffs = []
        if not exact_match:
            for i, (c1, c2) in enumerate(zip(original, reconstructed)):
                if c1 != c2:
                    char_diffs.append({
                        'position': i,
                        'original': repr(c1),
                        'reconstructed': repr(c2)
                    })
        
        # Whitespace verification
        whitespace_match = (
            original.count('\n') == reconstructed.count('\n') and
            original.count(' ') == reconstructed.count(' ') and
            original.count('\t') == reconstructed.count('\t')
        )
        
        return exact_match, {
            'exact_match': exact_match,
            'hash_match': hash_match,
            'original_hash': original_hash,
            'reconstructed_hash': reconstructed_hash,
            'char_differences': len(char_diffs),
            'first_diffs': char_diffs[:5],  # First 5 differences
            'whitespace_match': whitespace_match,
            'original_length': len(original),
            'reconstructed_length': len(reconstructed),
            'length_match': len(original) == len(reconstructed)
        }
    
    def save_compression_proof(self, 
                              block: CompressionBlock,
                              filepath: str):
        """
        Save compression with proof of exact reconstruction
        """
        # Convert to dict for JSON
        proof = {
            'block_id': block.block_id,
            'original_hash': block.original_hash,
            'compressed': block.compressed,
            'macros': block.macros,
            'metadata': block.metadata,
            'verification': {
                'algorithm': 'SHA256',
                'guarantee': '100% exact match',
                'whitespace_preserved': True,
                'encoding': 'UTF-8'
            }
        }
        
        with open(filepath, 'w') as f:
            json.dump(proof, f, indent=2)
    
    def load_and_verify(self, filepath: str) -> Tuple[str, bool]:
        """
        Load compression and verify reconstruction
        """
        with open(filepath, 'r') as f:
            proof = json.load(f)
        
        # Recreate block
        block = CompressionBlock(
            block_id=proof['block_id'],
            original_hash=proof['original_hash'],
            compressed=proof['compressed'],
            macros=proof['macros'],
            metadata=proof['metadata']
        )
        
        # Reconstruct
        reconstructed = self.reconstruct(block)
        
        # Verify hash
        reconstructed_hash = hashlib.sha256(reconstructed.encode()).hexdigest()
        hash_valid = (reconstructed_hash == block.original_hash)
        
        return reconstructed, hash_valid


def test_exact_reconstruction():
    """Test 100% exact reconstruction"""
    
    print("🔍 EXACT RECONSTRUCTION TEST")
    print("=" * 60)
    
    # Test content with various whitespace
    original = """def process_data(items):
    # Process each item
    results = []
    for item in items:
        result = item * 2
        results.append(result)
    return results

def validate_data(items):
    # Validate input
    if not items:
        return False
    return True

# Main entry point
if __name__ == "__main__":
    data = [1, 2, 3]
    process_data(data)
"""
    
    reconstructor = ExactReconstructor()
    
    # Compress with verification
    print("\n1️⃣ Compressing with verification...")
    block = reconstructor.compress_with_verification(original, "test.py")
    
    print(f"   Original: {len(original)} chars")
    print(f"   Compressed: {len(block.compressed)} chars")
    print(f"   Macros: {len(block.macros)}")
    print(f"   Hash: {block.original_hash[:16]}...")
    
    # Verify exact match
    print("\n2️⃣ Verifying exact match...")
    exact_match, details = reconstructor.verify_exact_match(original, block)
    
    print(f"   Exact match: {details['exact_match']}")
    print(f"   Hash match: {details['hash_match']}")
    print(f"   Length match: {details['length_match']}")
    print(f"   Whitespace match: {details['whitespace_match']}")
    
    if not exact_match:
        print(f"   ❌ Differences found: {details['char_differences']}")
        for diff in details['first_diffs']:
            print(f"      Position {diff['position']}: "
                  f"{diff['original']} → {diff['reconstructed']}")
    else:
        print(f"   ✅ 100% EXACT MATCH VERIFIED")
    
    # Test save/load
    print("\n3️⃣ Testing save/load with verification...")
    reconstructor.save_compression_proof(block, "/tmp/test_compression.json")
    
    reconstructed, hash_valid = reconstructor.load_and_verify("/tmp/test_compression.json")
    
    print(f"   Loaded and reconstructed")
    print(f"   Hash valid: {hash_valid}")
    print(f"   Matches original: {reconstructed == original}")
    
    # Character-by-character verification
    print("\n4️⃣ Character-by-character verification...")
    all_match = True
    for i, (c1, c2) in enumerate(zip(original, reconstructed)):
        if c1 != c2:
            print(f"   ❌ Mismatch at position {i}: {repr(c1)} vs {repr(c2)}")
            all_match = False
            break
    
    if all_match:
        print(f"   ✅ All {len(original)} characters match exactly")
    
    # Final verdict
    print("\n" + "=" * 60)
    success = exact_match and hash_valid and (reconstructed == original)
    print(f"🏆 100% EXACT MATCH: {'✅ VERIFIED' if success else '❌ FAILED'}")
    
    return success


if __name__ == "__main__":
    import sys
    success = test_exact_reconstruction()
    sys.exit(0 if success else 1)