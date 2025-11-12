"""
Compression Safety Limits for HydraCompress
Prevents over-aggressive compression that destroys content
"""

from typing import Dict, Tuple, Optional
import logging

class CompressionSafetyManager:
    """
    Ensures compression doesn't destroy content
    CRITICAL: Fixes the 94% content destruction issue
    """
    
    def __init__(self):
        self.logger = logging.getLogger('CompressionSafety')
        
        # SAFETY LIMITS - Based on authentic fidelity requirements
        self.limits = {
            # Compression ratio limits (more conservative for fidelity)
            'max_total_compression': 2.5,        # Max 2.5x to maintain fidelity
            'max_stage_compression': 1.8,        # Max 1.8x per stage
            'max_final_compression': 1.3,        # Final stage max 1.3x
            
            # Content preservation (MUST keep more for fidelity)
            'min_remaining_content': 0.6,        # Keep at least 60% for syntactic fidelity
            'max_pattern_replacement': 0.3,      # Max 30% as patterns
            'min_readable_content': 0.7,         # 70% must be readable
            
            # Fidelity thresholds
            'min_syntactic_fidelity': 0.75,     # 75% minimum
            'min_semantic_fidelity': 0.85,      # 85% minimum
            'min_functional_fidelity': 0.80,    # 80% minimum
            
            # Pattern extraction
            'min_pattern_length': 50,           # Don't pattern tiny snippets
            'min_pattern_occurrences': 3,       # Need 3+ copies
            'max_patterns_per_file': 100,       # Limit pattern explosion
        }
        
        # Track compression health
        self.compression_stats = {
            'total_files': 0,
            'over_compressed': 0,
            'fidelity_failures': 0,
            'safety_interventions': 0
        }
    
    def check_compression_safety(self, 
                                original_size: int,
                                compressed_size: int,
                                stage_name: str = "unknown") -> Tuple[bool, str]:
        """
        Check if compression is safe
        
        Returns:
            (is_safe, reason)
        """
        
        if compressed_size == 0:
            return False, "Compressed to zero bytes!"
        
        compression_ratio = original_size / compressed_size
        remaining_ratio = compressed_size / original_size
        
        # Check ratio limits
        if compression_ratio > self.limits['max_total_compression']:
            self.compression_stats['over_compressed'] += 1
            return False, f"Compression ratio {compression_ratio:.1f}x exceeds max {self.limits['max_total_compression']}x"
        
        # Check content preservation
        if remaining_ratio < self.limits['min_remaining_content']:
            self.compression_stats['over_compressed'] += 1
            return False, f"Only {remaining_ratio:.1%} content remaining, need min {self.limits['min_remaining_content']:.1%}"
        
        # Stage-specific checks
        if stage_name == "final" and compression_ratio > self.limits['max_final_compression']:
            return False, f"Final stage compression {compression_ratio:.1f}x exceeds max {self.limits['max_final_compression']}x"
        
        if compression_ratio > self.limits['max_stage_compression']:
            return False, f"Stage compression {compression_ratio:.1f}x exceeds max {self.limits['max_stage_compression']}x"
        
        return True, "Compression within safe limits"
    
    def check_fidelity_safety(self, fidelity_scores: Dict[str, float]) -> Tuple[bool, str]:
        """
        Check if fidelity is acceptable
        
        Args:
            fidelity_scores: Dict with 'syntactic', 'semantic', 'functional' scores
        
        Returns:
            (is_safe, reason)
        """
        
        syntactic = fidelity_scores.get('syntactic', 0)
        semantic = fidelity_scores.get('semantic', 0)
        functional = fidelity_scores.get('functional', 0)
        
        if syntactic < self.limits['min_syntactic_fidelity']:
            self.compression_stats['fidelity_failures'] += 1
            return False, f"Syntactic fidelity {syntactic:.1%} below min {self.limits['min_syntactic_fidelity']:.1%}"
        
        if semantic < self.limits['min_semantic_fidelity']:
            self.compression_stats['fidelity_failures'] += 1
            return False, f"Semantic fidelity {semantic:.1%} below min {self.limits['min_semantic_fidelity']:.1%}"
        
        if functional < self.limits['min_functional_fidelity']:
            self.compression_stats['fidelity_failures'] += 1
            return False, f"Functional fidelity {functional:.1%} below min {self.limits['min_functional_fidelity']:.1%}"
        
        return True, "Fidelity within acceptable range"
    
    def apply_safety_limit(self, 
                          compressed_content: str,
                          original_content: str,
                          stage_name: str = "unknown") -> str:
        """
        Apply safety limits to compressed content
        
        If compression is too aggressive, return a safer version
        """
        
        is_safe, reason = self.check_compression_safety(
            len(original_content),
            len(compressed_content),
            stage_name
        )
        
        if not is_safe:
            self.logger.warning(f"Safety intervention: {reason}")
            self.compression_stats['safety_interventions'] += 1
            
            # Calculate safe size
            if stage_name == "final":
                max_ratio = self.limits['max_final_compression']
            else:
                max_ratio = self.limits['max_stage_compression']
            
            safe_size = int(len(original_content) / max_ratio)
            
            # Return truncated original if compressed is too small
            if len(compressed_content) < safe_size:
                self.logger.info(f"Returning truncated original ({safe_size} chars)")
                return original_content[:safe_size]
            
            # Return compressed as-is if it's within limits now
            return compressed_content
        
        return compressed_content
    
    def validate_pattern_extraction(self, 
                                   patterns: Dict,
                                   original_size: int) -> Tuple[bool, str]:
        """
        Validate that pattern extraction isn't too aggressive
        """
        
        if not patterns:
            return True, "No patterns to validate"
        
        # Check pattern count
        if len(patterns) > self.limits['max_patterns_per_file']:
            return False, f"Too many patterns: {len(patterns)} > {self.limits['max_patterns_per_file']}"
        
        # Check total replacement size
        total_pattern_chars = sum(
            p.get('saved_chars', 0) for p in patterns.values()
        )
        
        replacement_ratio = total_pattern_chars / original_size if original_size > 0 else 0
        
        if replacement_ratio > self.limits['max_pattern_replacement']:
            return False, f"Pattern replacement {replacement_ratio:.1%} exceeds max {self.limits['max_pattern_replacement']:.1%}"
        
        # Check individual pattern sizes
        for pattern_id, pattern_info in patterns.items():
            pattern_text = pattern_info.get('pattern', '')
            if len(pattern_text) < self.limits['min_pattern_length']:
                return False, f"Pattern '{pattern_id}' too short: {len(pattern_text)} chars"
        
        return True, "Pattern extraction within limits"
    
    def get_safe_compression_target(self, 
                                   original_size: int,
                                   current_ratio: float,
                                   stage_name: str = "unknown") -> int:
        """
        Calculate safe target size for compression
        """
        
        # Determine max ratio for this stage
        if stage_name == "final":
            max_ratio = self.limits['max_final_compression']
        elif stage_name == "pattern":
            max_ratio = 3.0  # Patterns should achieve 3x
        else:
            max_ratio = self.limits['max_stage_compression']
        
        # Ensure we keep minimum content
        min_size = int(original_size * self.limits['min_remaining_content'])
        max_compressed_size = int(original_size / max_ratio)
        
        # Return the larger (safer) of the two
        return max(min_size, max_compressed_size)
    
    def generate_safety_report(self) -> str:
        """
        Generate report on compression safety
        """
        
        report = []
        report.append("=== COMPRESSION SAFETY REPORT ===")
        report.append(f"Total files processed: {self.compression_stats['total_files']}")
        report.append(f"Over-compressed files: {self.compression_stats['over_compressed']}")
        report.append(f"Fidelity failures: {self.compression_stats['fidelity_failures']}")
        report.append(f"Safety interventions: {self.compression_stats['safety_interventions']}")
        
        if self.compression_stats['total_files'] > 0:
            safety_rate = 1 - (self.compression_stats['over_compressed'] / self.compression_stats['total_files'])
            report.append(f"Safety rate: {safety_rate:.1%}")
        
        report.append("\nCurrent Limits:")
        for limit_name, limit_value in self.limits.items():
            report.append(f"  {limit_name}: {limit_value}")
        
        return "\n".join(report)
    
    def reset_stats(self):
        """Reset compression statistics"""
        self.compression_stats = {
            'total_files': 0,
            'over_compressed': 0,
            'fidelity_failures': 0,
            'safety_interventions': 0
        }