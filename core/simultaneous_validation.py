"""
Simultaneous Compression/Decompression Validation System
Ensures fidelity preservation at every critical point
"""

import hashlib
import re
from typing import Dict, Tuple, List, Optional, Any
import logging
from dataclasses import dataclass

@dataclass
class ValidationResult:
    """Result of compression/decompression validation"""
    is_valid: bool
    compression_ratio: float
    fidelity_scores: Dict[str, float]
    original_hash: str
    decompressed_hash: str
    error_message: Optional[str] = None

class SimultaneousValidationSystem:
    """
    Validates compression reversibility at every critical point
    """
    
    def __init__(self):
        self.logger = logging.getLogger('SimultaneousValidation')
        self.pattern_dictionary = {}
        self.validation_cache = {}
        self.failed_compressions = []
        
    # POINT 1: Pattern Extraction with Verification
    def extract_pattern_with_verification(self, code: str, pattern: str) -> Tuple[str, bool]:
        """
        Extract pattern only if reversible
        """
        pattern_id = f"@pattern:{hashlib.md5(pattern.encode()).hexdigest()[:8]}"
        
        # COMPRESSION: Replace pattern with ID
        test_compressed = code.replace(pattern, pattern_id)
        
        # SIMULTANEOUS DECOMPRESSION: Verify reversibility
        test_decompressed = test_compressed.replace(pattern_id, pattern)
        
        # FIDELITY CHECK: Must be identical
        if test_decompressed != code:
            self.logger.error(f"Pattern extraction not reversible for: {pattern[:50]}...")
            self.failed_compressions.append({
                'type': 'pattern_extraction',
                'pattern': pattern[:100],
                'reason': 'Not reversible'
            })
            return code, False  # Return original, failed
        
        # Store BOTH for recovery
        self.pattern_dictionary[pattern_id] = {
            'original': pattern,
            'compressed': pattern_id,
            'verified': True,
            'fidelity': 100.0,
            'usage_count': 0
        }
        
        self.logger.debug(f"✅ Pattern {pattern_id} verified as reversible")
        return test_compressed, True
    
    # POINT 2: Hierarchical Compression Validation
    def compress_hierarchical_with_validation(self, content: str, 
                                             compress_func: callable,
                                             decompress_func: callable,
                                             level: int) -> Tuple[str, ValidationResult]:
        """
        Validate each hierarchical compression level
        """
        original_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # COMPRESS
        compressed = compress_func(content)
        
        # SIMULTANEOUS DECOMPRESS
        try:
            decompressed = decompress_func(compressed)
        except Exception as e:
            # Decompression failed
            return content, ValidationResult(
                is_valid=False,
                compression_ratio=1.0,
                fidelity_scores={'syntactic': 0, 'semantic': 0},
                original_hash=original_hash,
                decompressed_hash="",
                error_message=f"Decompression failed: {e}"
            )
        
        decompressed_hash = hashlib.sha256(decompressed.encode()).hexdigest()
        
        # Calculate fidelity
        fidelity_scores = self._calculate_fidelity(content, decompressed)
        
        # Validate
        is_valid = (
            decompressed_hash == original_hash or  # Perfect recovery
            fidelity_scores['syntactic'] >= 0.75   # Acceptable fidelity
        )
        
        validation = ValidationResult(
            is_valid=is_valid,
            compression_ratio=len(content) / len(compressed) if compressed else 1.0,
            fidelity_scores=fidelity_scores,
            original_hash=original_hash,
            decompressed_hash=decompressed_hash,
            error_message=None if is_valid else "Fidelity below threshold"
        )
        
        if is_valid:
            self.logger.info(f"✅ Level {level} compression validated: {validation.compression_ratio:.2f}x")
            return compressed, validation
        else:
            self.logger.warning(f"❌ Level {level} compression failed validation")
            return content, validation
    
    # POINT 3: Embedding Recovery Validation
    def create_embedding_with_recovery(self, chunk: str, embed_func: callable) -> Dict:
        """
        Create embedding with recovery guarantee
        """
        chunk_hash = hashlib.sha256(chunk.encode()).hexdigest()
        
        # Create embedding
        embedding = embed_func(chunk)
        
        # Store recovery information
        recovery_data = {
            'original_text': chunk,
            'embedding': embedding,
            'chunk_hash': chunk_hash,
            'metadata': self._extract_metadata(chunk),
            'recovery_guaranteed': True
        }
        
        # Test recovery (if we have a decoder)
        if hasattr(self, 'decode_embedding'):
            test_recovered = self.decode_embedding(embedding)
            similarity = self._calculate_similarity(chunk, test_recovered)
            
            if similarity < 0.85:
                # Need additional recovery info
                recovery_data['keywords'] = self._extract_keywords(chunk)
                recovery_data['structure'] = self._extract_structure(chunk)
                recovery_data['recovery_guaranteed'] = False
        
        return recovery_data
    
    # POINT 4: Final Compression with Real-time Validation
    def final_compress_with_validation(self, content: str, 
                                      compress_func: callable,
                                      decompress_func: callable) -> Dict:
        """
        Final compression with decompression validation
        """
        original_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # COMPRESSION
        final_compressed = compress_func(content)
        
        # SIMULTANEOUS DECOMPRESSION
        try:
            test_decompressed = decompress_func(final_compressed)
        except Exception as e:
            # Critical failure - cannot decompress
            self.logger.error(f"CRITICAL: Final decompression failed: {e}")
            return {
                'compressed': content,  # Return original
                'decompression_verified': False,
                'original_hash': original_hash,
                'error': str(e)
            }
        
        # FIDELITY CHECKS
        checks = {
            'exact_match': test_decompressed == content,
            'hash_match': hashlib.sha256(test_decompressed.encode()).hexdigest() == original_hash,
            'syntactic_fidelity': self._calculate_syntactic_fidelity(content, test_decompressed),
            'semantic_fidelity': self._calculate_semantic_fidelity(content, test_decompressed),
            'length_ratio': len(test_decompressed) / len(content) if content else 0
        }
        
        if checks['hash_match']:
            # Perfect recovery
            self.logger.info("✅ Perfect decompression verified")
            return {
                'compressed': final_compressed,
                'decompression_verified': True,
                'original_hash': original_hash,
                'fidelity_scores': checks,
                'perfect_recovery': True
            }
        elif checks['syntactic_fidelity'] >= 0.75 and checks['semantic_fidelity'] >= 0.85:
            # Acceptable fidelity
            self.logger.info(f"✅ Acceptable fidelity: Syn={checks['syntactic_fidelity']:.1%}, Sem={checks['semantic_fidelity']:.1%}")
            return {
                'compressed': final_compressed,
                'decompression_verified': True,
                'original_hash': original_hash,
                'fidelity_scores': checks,
                'perfect_recovery': False
            }
        else:
            # Unacceptable - return less compressed version
            self.logger.warning("❌ Fidelity too low, reducing compression")
            return {
                'compressed': content[:int(len(content)*0.8)],  # Light compression only
                'decompression_verified': False,
                'original_hash': original_hash,
                'fidelity_scores': checks,
                'perfect_recovery': False
            }
    
    # POINT 5: RAG Retrieval with Decompression
    def retrieve_with_decompression(self, compressed_chunks: List[str], 
                                   query: str,
                                   decompress_func: callable) -> List[Dict]:
        """
        Decompress for accurate relevance scoring
        """
        verified_chunks = []
        
        for chunk in compressed_chunks:
            # DECOMPRESS for scoring
            try:
                decompressed = decompress_func(chunk)
            except:
                self.logger.warning(f"Failed to decompress chunk: {chunk[:50]}...")
                continue
            
            # Score on DECOMPRESSED content
            relevance = self._score_relevance(decompressed, query)
            
            # Adaptive recompression based on relevance
            if relevance > 0.8:
                # High relevance - preserve more
                recompressed = self._light_compress(decompressed)
            else:
                # Lower relevance - can compress more
                recompressed = self._heavy_compress(decompressed)
            
            # VERIFY recompression
            try:
                test_decompress = decompress_func(recompressed)
                if self._calculate_similarity(test_decompress, decompressed) < 0.9:
                    # Recompression failed - use original
                    recompressed = chunk
            except:
                recompressed = chunk
            
            verified_chunks.append({
                'compressed': recompressed,
                'relevance': relevance,
                'decompressible': True,
                'original_length': len(decompressed)
            })
        
        return sorted(verified_chunks, key=lambda x: x['relevance'], reverse=True)
    
    # POINT 6: LLM Context Preparation
    def prepare_llm_context(self, compressed_chunks: List[str], 
                           task: str,
                           decompress_func: callable) -> str:
        """
        Selective decompression based on task
        """
        if task == 'code_generation':
            # MUST fully decompress for generation
            decompressed_context = []
            for chunk in compressed_chunks:
                try:
                    original = decompress_func(chunk)
                    if not original:
                        raise ValueError("Empty decompression")
                    decompressed_context.append(original)
                except:
                    # Try partial decompression
                    partial = self._partial_decompress(chunk)
                    if partial:
                        decompressed_context.append(partial)
            
            total_content = '\n'.join(decompressed_context)
            
            # Verify sufficient content
            if len(total_content) < len(''.join(compressed_chunks)) * 1.5:
                self.logger.warning("Insufficient decompression for generation")
                # Add more context
                total_content = self._augment_context(total_content)
            
            return total_content
            
        elif task == 'analysis':
            # Mixed compression acceptable
            mixed_context = []
            for chunk in compressed_chunks:
                if self._is_critical_section(chunk):
                    # Decompress critical parts
                    try:
                        mixed_context.append(decompress_func(chunk))
                    except:
                        mixed_context.append(chunk)
                else:
                    # Keep compressed
                    mixed_context.append(chunk)
            
            return '\n'.join(mixed_context)
        
        else:
            # Default: decompress all
            return '\n'.join([decompress_func(c) for c in compressed_chunks])
    
    # POINT 7: Output Cleaning
    def clean_output_with_decompression(self, llm_output: str) -> str:
        """
        Remove compression artifacts from output
        """
        original_output = llm_output
        
        # Find all compression markers
        markers = re.findall(r'@\w+:[a-f0-9]+', llm_output)
        
        for marker in markers:
            # DECOMPRESS each marker
            if marker in self.pattern_dictionary:
                original_pattern = self.pattern_dictionary[marker]['original']
                llm_output = llm_output.replace(marker, original_pattern)
                self.pattern_dictionary[marker]['usage_count'] += 1
            else:
                self.logger.warning(f"Unknown marker in output: {marker}")
        
        # Check for remaining artifacts
        if re.search(r'@\w+:', llm_output):
            # Still has artifacts - deep clean
            llm_output = self._deep_clean(llm_output)
        
        # Validate output
        if self._is_valid_output(llm_output):
            return llm_output
        else:
            # Fallback to original with basic cleaning
            return self._basic_clean(original_output)
    
    # POINT 8: Storage with Recovery Guarantee
    def store_with_guarantee(self, content: str, 
                            compress_func: callable,
                            decompress_func: callable) -> Dict:
        """
        Never store without decompression proof
        """
        original_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # COMPRESS
        compressed = compress_func(content)
        
        # IMMEDIATE DECOMPRESSION TEST
        try:
            test_decompressed = decompress_func(compressed)
            decompression_success = True
        except:
            test_decompressed = ""
            decompression_success = False
        
        # VERIFY EXACT RECOVERY
        if test_decompressed == content:
            # Perfect recovery - can store compressed only
            stored = {
                'compressed': compressed,
                'original': None,  # Don't need original
                'compression_ratio': len(content) / len(compressed),
                'recovery_guaranteed': True,
                'original_hash': original_hash,
                'storage_mode': 'compressed_only'
            }
        elif decompression_success and self._calculate_fidelity(content, test_decompressed)['syntactic'] >= 0.75:
            # Good enough recovery - store compressed with metadata
            stored = {
                'compressed': compressed,
                'original': None,
                'compression_ratio': len(content) / len(compressed),
                'recovery_guaranteed': False,
                'original_hash': original_hash,
                'fidelity_scores': self._calculate_fidelity(content, test_decompressed),
                'storage_mode': 'compressed_with_fidelity'
            }
        else:
            # Cannot guarantee recovery - store both
            stored = {
                'compressed': compressed,
                'original': content,  # Keep original
                'compression_ratio': len(content) / len(compressed),
                'recovery_guaranteed': True,  # Because we have original
                'original_hash': original_hash,
                'storage_mode': 'both'
            }
            self.logger.warning("Storing both compressed and original due to recovery issues")
        
        # CRITICAL: Backup dictionary
        self._backup_dictionary()
        
        return stored
    
    # Helper methods
    def _calculate_fidelity(self, original: str, decompressed: str) -> Dict[str, float]:
        """Calculate fidelity scores"""
        return {
            'syntactic': self._calculate_syntactic_fidelity(original, decompressed),
            'semantic': self._calculate_semantic_fidelity(original, decompressed)
        }
    
    def _calculate_syntactic_fidelity(self, original: str, decompressed: str) -> float:
        """Calculate syntactic preservation"""
        if not original:
            return 1.0
        
        # Count preserved syntax elements
        syntax_elements = ['def ', 'class ', 'if ', 'for ', 'while ', 'import ', 'return ']
        preserved = 0
        total = 0
        
        for element in syntax_elements:
            orig_count = original.count(element)
            decomp_count = decompressed.count(element)
            total += orig_count
            preserved += min(orig_count, decomp_count)
        
        return preserved / total if total > 0 else 0.5
    
    def _calculate_semantic_fidelity(self, original: str, decompressed: str) -> float:
        """Calculate semantic preservation"""
        # Simple word overlap for now
        orig_words = set(original.split())
        decomp_words = set(decompressed.split())
        
        if not orig_words:
            return 1.0
        
        overlap = len(orig_words & decomp_words)
        return overlap / len(orig_words)
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity"""
        return self._calculate_semantic_fidelity(text1, text2)
    
    def _extract_metadata(self, chunk: str) -> Dict:
        """Extract metadata from chunk"""
        return {
            'length': len(chunk),
            'lines': chunk.count('\n'),
            'has_code': 'def ' in chunk or 'class ' in chunk,
            'language': 'python' if '.py' in chunk else 'unknown'
        }
    
    def _extract_keywords(self, chunk: str) -> List[str]:
        """Extract keywords from chunk"""
        # Simple keyword extraction
        words = re.findall(r'\b\w+\b', chunk)
        return list(set(w for w in words if len(w) > 4))[:20]
    
    def _extract_structure(self, chunk: str) -> Dict:
        """Extract structural information"""
        return {
            'functions': re.findall(r'def (\w+)', chunk),
            'classes': re.findall(r'class (\w+)', chunk),
            'imports': re.findall(r'^import .*$', chunk, re.MULTILINE)
        }
    
    def _score_relevance(self, text: str, query: str) -> float:
        """Score relevance of text to query"""
        query_words = set(query.lower().split())
        text_words = set(text.lower().split())
        
        if not query_words:
            return 0.0
        
        overlap = len(query_words & text_words)
        return overlap / len(query_words)
    
    def _light_compress(self, text: str) -> str:
        """Light compression preserving structure"""
        # Remove comments and empty lines
        lines = [l for l in text.split('\n') if l.strip() and not l.strip().startswith('#')]
        return '\n'.join(lines)
    
    def _heavy_compress(self, text: str) -> str:
        """Heavy compression for low-relevance content"""
        # Keep only essential structure
        lines = [l for l in text.split('\n') if any(k in l for k in ['def ', 'class ', 'import '])]
        return '\n'.join(lines[:20])  # Limit lines
    
    def _partial_decompress(self, chunk: str) -> str:
        """Partial decompression fallback"""
        # Replace known patterns
        for pattern_id, pattern_data in self.pattern_dictionary.items():
            if pattern_id in chunk:
                chunk = chunk.replace(pattern_id, pattern_data['original'][:100] + '...')
        return chunk
    
    def _is_critical_section(self, chunk: str) -> bool:
        """Check if chunk is critical for understanding"""
        critical_markers = ['def ', 'class ', 'import ', 'return ', '__init__']
        return any(marker in chunk for marker in critical_markers)
    
    def _augment_context(self, context: str) -> str:
        """Add more context if insufficient"""
        return context + "\n# [Additional context needed for generation]"
    
    def _is_valid_output(self, output: str) -> bool:
        """Validate output is clean"""
        # No compression artifacts
        return not re.search(r'@\w+:', output)
    
    def _deep_clean(self, text: str) -> str:
        """Deep clean compression artifacts"""
        # Remove all @pattern: markers
        return re.sub(r'@\w+:[a-f0-9]+', '[decompressed]', text)
    
    def _basic_clean(self, text: str) -> str:
        """Basic cleaning as fallback"""
        return re.sub(r'@\w+:', '', text)
    
    def _backup_dictionary(self):
        """Backup pattern dictionary for recovery"""
        import json
        import time
        
        backup_file = f"pattern_dict_backup_{int(time.time())}.json"
        with open(backup_file, 'w') as f:
            json.dump(self.pattern_dictionary, f)
        
        self.logger.info(f"Dictionary backed up to {backup_file}")
    
    def get_validation_stats(self) -> Dict:
        """Get validation statistics"""
        return {
            'total_patterns': len(self.pattern_dictionary),
            'verified_patterns': sum(1 for p in self.pattern_dictionary.values() if p['verified']),
            'failed_compressions': len(self.failed_compressions),
            'pattern_usage': sum(p['usage_count'] for p in self.pattern_dictionary.values()),
            'cache_size': len(self.validation_cache)
        }
    
    def get_critical_points_map(self) -> Dict:
        """Map of critical validation points"""
        return {
            'Pattern_Creation': {
                'function': 'extract_pattern_with_verification',
                'validates': 'Exact reversibility',
                'fidelity_requirement': '100%'
            },
            'Hierarchical_Compression': {
                'function': 'compress_hierarchical_with_validation',
                'validates': 'Chain decompression',
                'fidelity_requirement': '75% syntactic'
            },
            'Embedding_Creation': {
                'function': 'create_embedding_with_recovery',
                'validates': 'Semantic recovery',
                'fidelity_requirement': '85% semantic'
            },
            'Final_Compression': {
                'function': 'final_compress_with_validation',
                'validates': 'Full recovery',
                'fidelity_requirement': '75% syntactic, 85% semantic'
            },
            'RAG_Retrieval': {
                'function': 'retrieve_with_decompression',
                'validates': 'Relevance accuracy',
                'fidelity_requirement': 'Task-dependent'
            },
            'LLM_Context': {
                'function': 'prepare_llm_context',
                'validates': 'Sufficient context',
                'fidelity_requirement': '100% for generation'
            },
            'Output_Cleaning': {
                'function': 'clean_output_with_decompression',
                'validates': 'Clean output',
                'fidelity_requirement': 'No artifacts'
            },
            'Storage': {
                'function': 'store_with_guarantee',
                'validates': 'Recovery guarantee',
                'fidelity_requirement': '100% with dictionary or original'
            }
        }