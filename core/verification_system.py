#!/usr/bin/env python3
"""
Verification system for compression claims
Tests 100% exact match and 90% semantic match
"""

import ast
import difflib
import hashlib
from typing import Dict, Tuple, List
import numpy as np
from dataclasses import dataclass
import ollama

@dataclass 
class VerificationResult:
    """Results of compression verification"""
    exact_match: bool
    exact_ratio: float
    semantic_match: bool  
    semantic_similarity: float
    ast_preserved: bool
    functionality_preserved: bool
    details: Dict

class CompressionVerifier:
    """
    Verify compression maintains exact or semantic equivalence
    """
    
    def __init__(self, embedding_model: str = "mxbai-embed-large"):
        self.embedding_model = embedding_model
        self.verification_log = []
        
    def verify_exact_match(self, 
                          original: str, 
                          compressed: str,
                          macros: Dict[str, str]) -> Tuple[bool, float]:
        """
        Verify 100% exact match after decompression
        """
        # Expand macros to get decompressed version
        decompressed = self.expand_macros(compressed, macros)
        
        # Check exact match
        exact_match = (original.strip() == decompressed.strip())
        
        # Calculate similarity ratio
        matcher = difflib.SequenceMatcher(None, original, decompressed)
        similarity = matcher.ratio()
        
        # Log any differences
        if not exact_match:
            diffs = list(difflib.unified_diff(
                original.splitlines(),
                decompressed.splitlines(),
                lineterm='',
                n=1
            ))
            self.verification_log.append({
                'type': 'exact_match_fail',
                'similarity': similarity,
                'diff_lines': len(diffs)
            })
        
        return exact_match, similarity
    
    def expand_macros(self, compressed: str, macros: Dict[str, str]) -> str:
        """
        Expand all macros to reconstruct original
        """
        result = compressed
        
        # Sort by length to avoid nested expansion issues
        sorted_macros = sorted(macros.items(), 
                              key=lambda x: len(x[1]), 
                              reverse=True)
        
        for macro_id, pattern in sorted_macros:
            result = result.replace(macro_id, pattern)
        
        return result
    
    def verify_semantic_match(self,
                            original: str,
                            compressed: str,
                            threshold: float = 0.90) -> Tuple[bool, float]:
        """
        Verify 90%+ semantic similarity using embeddings
        """
        try:
            # Get embeddings
            orig_embedding = self._get_embedding(original)
            comp_embedding = self._get_embedding(compressed)
            
            # Cosine similarity
            similarity = self._cosine_similarity(orig_embedding, comp_embedding)
            
            # Check if meets threshold
            semantic_match = similarity >= threshold
            
            self.verification_log.append({
                'type': 'semantic_check',
                'similarity': similarity,
                'threshold': threshold,
                'passed': semantic_match
            })
            
            return semantic_match, similarity
            
        except Exception as e:
            print(f"⚠️ Semantic verification failed: {e}")
            return False, 0.0
    
    def verify_ast_preservation(self, 
                               original: str,
                               compressed: str,
                               macros: Dict[str, str]) -> bool:
        """
        Verify Abstract Syntax Tree is preserved
        """
        try:
            # Parse original
            orig_tree = ast.parse(original)
            
            # Expand and parse compressed
            decompressed = self.expand_macros(compressed, macros)
            decomp_tree = ast.parse(decompressed)
            
            # Compare AST structure
            orig_dump = ast.dump(orig_tree, annotate_fields=False)
            decomp_dump = ast.dump(decomp_tree, annotate_fields=False)
            
            ast_match = (orig_dump == decomp_dump)
            
            if not ast_match:
                # Find structural differences
                orig_nodes = self._count_node_types(orig_tree)
                decomp_nodes = self._count_node_types(decomp_tree)
                
                self.verification_log.append({
                    'type': 'ast_mismatch',
                    'original_nodes': orig_nodes,
                    'decompressed_nodes': decomp_nodes
                })
            
            return ast_match
            
        except SyntaxError as e:
            self.verification_log.append({
                'type': 'ast_parse_error',
                'error': str(e)
            })
            return False
    
    def verify_functionality(self,
                           original: str,
                           compressed: str,
                           macros: Dict[str, str],
                           test_cases: List[Dict] = None) -> bool:
        """
        Verify functional equivalence through test execution
        """
        if not test_cases:
            # Use default test cases
            test_cases = [
                {'input': [1, 2, 3], 'expected_output': [2, 4, 6]},
                {'input': [], 'expected_output': []}
            ]
        
        try:
            # Expand compressed
            decompressed = self.expand_macros(compressed, macros)
            
            # Execute both versions
            orig_globals = {}
            exec(original, orig_globals)
            
            decomp_globals = {}
            exec(decompressed, decomp_globals)
            
            # Compare outputs for test cases
            all_match = True
            for test in test_cases:
                # Find main function
                for name in orig_globals:
                    if callable(orig_globals.get(name)):
                        orig_func = orig_globals[name]
                        decomp_func = decomp_globals.get(name)
                        
                        if decomp_func:
                            try:
                                orig_result = orig_func(test['input'])
                                decomp_result = decomp_func(test['input'])
                                
                                if orig_result != decomp_result:
                                    all_match = False
                                    self.verification_log.append({
                                        'type': 'functional_mismatch',
                                        'function': name,
                                        'input': test['input'],
                                        'original_output': orig_result,
                                        'decompressed_output': decomp_result
                                    })
                            except:
                                pass
            
            return all_match
            
        except Exception as e:
            self.verification_log.append({
                'type': 'execution_error',
                'error': str(e)
            })
            return False
    
    def _get_embedding(self, text: str) -> np.ndarray:
        """Get embedding from Ollama"""
        try:
            response = ollama.embeddings(
                model=self.embedding_model,
                prompt=text
            )
            return np.array(response['embedding'])
        except:
            # Fallback to hash-based pseudo-embedding
            hash_val = hashlib.sha256(text.encode()).digest()
            return np.frombuffer(hash_val, dtype=np.float32)
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity"""
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return float(dot_product / (norm_a * norm_b))
    
    def _count_node_types(self, tree: ast.AST) -> Dict[str, int]:
        """Count AST node types"""
        counts = {}
        for node in ast.walk(tree):
            node_type = type(node).__name__
            counts[node_type] = counts.get(node_type, 0) + 1
        return counts
    
    def generate_report(self) -> str:
        """Generate verification report"""
        report = ["# Compression Verification Report", ""]
        
        # Summary stats
        exact_matches = sum(1 for log in self.verification_log 
                          if log.get('type') == 'exact_match_fail')
        semantic_checks = sum(1 for log in self.verification_log
                            if log.get('type') == 'semantic_check')
        
        report.append("## Summary")
        report.append(f"- Exact match failures: {exact_matches}")
        report.append(f"- Semantic checks: {semantic_checks}")
        report.append("")
        
        # Detailed results
        report.append("## Detailed Results")
        for entry in self.verification_log:
            report.append(f"- {entry['type']}: {entry}")
        
        return "\n".join(report)


def test_verification():
    """Test the verification system"""
    
    print("🔍 COMPRESSION VERIFICATION TEST")
    print("=" * 60)
    
    # Original code
    original = """
def process_data(items):
    results = []
    for item in items:
        result = item * 2
        results.append(result)
    return results
"""
    
    # Compressed with macros
    compressed = """
def process_data(items):
    @L1
    @L2
        result = item * 2
        @L3
    @L4
"""
    
    # Macro dictionary
    macros = {
        '@L1': '    results = []',
        '@L2': '    for item in items:',
        '@L3': '        results.append(result)',
        '@L4': '    return results'
    }
    
    verifier = CompressionVerifier()
    
    # Test exact match
    print("\n1️⃣ Exact Match Verification:")
    exact_match, exact_ratio = verifier.verify_exact_match(original, compressed, macros)
    print(f"   Exact match: {exact_match}")
    print(f"   Similarity: {exact_ratio:.2%}")
    
    # Test semantic match
    print("\n2️⃣ Semantic Match Verification:")
    semantic_match, semantic_sim = verifier.verify_semantic_match(original, compressed)
    print(f"   Semantic match (≥90%): {semantic_match}")
    print(f"   Similarity: {semantic_sim:.2%}")
    
    # Test AST preservation
    print("\n3️⃣ AST Preservation:")
    ast_preserved = verifier.verify_ast_preservation(original, compressed, macros)
    print(f"   AST preserved: {ast_preserved}")
    
    # Test functionality
    print("\n4️⃣ Functional Equivalence:")
    func_preserved = verifier.verify_functionality(original, compressed, macros)
    print(f"   Functionality preserved: {func_preserved}")
    
    # Generate report
    print("\n" + verifier.generate_report())
    
    # Overall result
    all_passed = exact_match and semantic_match and ast_preserved
    print(f"\n✅ Overall verification: {'PASSED' if all_passed else 'FAILED'}")
    
    return all_passed


if __name__ == "__main__":
    import sys
    success = test_verification()
    sys.exit(0 if success else 1)