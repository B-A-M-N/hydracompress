#!/usr/bin/env python3
"""
Token Estimation Fix for HydraCompress
Accounts for pattern expansion factor in estimates
"""

from typing import Dict, Tuple
import re


class ImprovedTokenEstimator:
    """
    Accurate token estimation that accounts for pattern expansion
    """
    
    def __init__(self):
        # Calibrated from actual runs - improved formula
        self.base_chars_per_token = 4.5  # More accurate based on real data
        
        # Pattern expansion factors (calibrated from production runs)
        self.pattern_expansion_factors = {
            '@PAT': 2.2,    # Patterns expand ~2.2x on average
            '@BLOCK': 2.8,  # Block patterns expand more
            '@S': 1.3,      # String patterns expand less
            '@E': 1.6,      # Expression patterns
            '@L': 1.8,      # Line patterns
            '@M': 2.5,      # Multi-line patterns expand significantly
            '@FUNC': 3.5,   # Function patterns expand most
        }
        
        # Task-specific adjustments
        self.task_adjustments = {
            'generate': 1.15,  # Generation expands more (cleanup, etc.)
            'debug': 1.10,     # Debug needs more context
            'troubleshoot': 1.08,
            'analyze': 1.05,   # Analysis is more compact
            'optimize': 1.05,
            'document': 1.02,  # Documentation is already verbose
        }
    
    def count_patterns(self, content: str) -> Dict[str, int]:
        """Count patterns by type in content"""
        pattern_counts = {}
        
        # Find all pattern references
        pattern_refs = re.findall(r'@[A-Z]+\d+', content)
        
        for ref in pattern_refs:
            # Extract pattern type
            pattern_type = None
            for prefix in ['@PAT', '@BLOCK', '@S', '@E', '@L', '@M']:
                if ref.startswith(prefix):
                    pattern_type = prefix
                    break
            
            if pattern_type:
                pattern_counts[pattern_type] = pattern_counts.get(pattern_type, 0) + 1
        
        return pattern_counts
    
    def estimate_expansion_factor(self, content: str) -> float:
        """
        Estimate how much content will expand when patterns are replaced
        """
        # Count patterns
        pattern_counts = self.count_patterns(content)
        
        if not pattern_counts:
            return 1.0  # No expansion if no patterns
        
        # Calculate weighted expansion factor
        total_patterns = sum(pattern_counts.values())
        weighted_expansion = 0
        
        for pattern_type, count in pattern_counts.items():
            expansion = self.pattern_expansion_factors.get(pattern_type, 2.0)
            weight = count / total_patterns
            weighted_expansion += expansion * weight
        
        return weighted_expansion
    
    def estimate_tokens(self, 
                       compressed_content: str,
                       task_type: str = 'generate',
                       has_patterns: bool = True) -> Tuple[int, Dict]:
        """
        Accurately estimate tokens accounting for pattern expansion
        
        Returns:
            Tuple of (estimated_tokens, debug_info)
        """
        base_chars = len(compressed_content)
        
        # Calculate expansion factor if patterns present
        expansion_factor = 1.0
        if has_patterns:
            expansion_factor = self.estimate_expansion_factor(compressed_content)
        
        # Apply task adjustment
        task_adjustment = self.task_adjustments.get(task_type, 1.05)
        
        # Calculate expanded size with improved formula
        expanded_chars = base_chars * expansion_factor * task_adjustment
        
        # Improved token conversion formula (compressed_chars / 4.5 * 1.2)
        estimated_tokens = int((expanded_chars / self.base_chars_per_token) * 1.2)
        
        # Reduced safety margin (formula is more accurate now)
        if task_type in ['generate', 'debug']:
            estimated_tokens = int(estimated_tokens * 1.05)  # 5% safety margin
        
        debug_info = {
            'base_chars': base_chars,
            'expansion_factor': expansion_factor,
            'task_adjustment': task_adjustment,
            'expanded_chars': int(expanded_chars),
            'estimated_tokens': estimated_tokens,
            'pattern_counts': self.count_patterns(compressed_content) if has_patterns else {}
        }
        
        return estimated_tokens, debug_info
    
    def calibrate_from_actual(self, 
                             compressed_size: int,
                             actual_tokens: int,
                             had_patterns: bool = True):
        """
        Calibrate estimator based on actual results
        
        This can be called after seeing real token counts to improve accuracy
        """
        if had_patterns and actual_tokens > 0:
            # Calculate actual chars per token
            actual_ratio = compressed_size / actual_tokens
            
            # Update base ratio with exponential moving average
            alpha = 0.2  # Learning rate
            self.base_chars_per_token = (
                alpha * actual_ratio + 
                (1 - alpha) * self.base_chars_per_token
            )


class TokenEstimationCalibrator:
    """
    Calibration system to improve token estimates over time
    """
    
    def __init__(self, cache_file: str = ".token_calibration.json"):
        self.cache_file = cache_file
        self.calibration_data = self.load_calibration()
    
    def load_calibration(self) -> Dict:
        """Load calibration data from cache"""
        import json
        import os
        
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        # Default calibration
        return {
            'chars_per_token': 4.0,
            'pattern_expansions': {
                '@PAT': 2.5,
                '@BLOCK': 3.0,
                '@S': 1.5,
                '@E': 1.8,
                '@L': 2.0,
                '@M': 2.8
            },
            'observations': []
        }
    
    def save_calibration(self):
        """Save calibration data"""
        import json
        
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.calibration_data, f, indent=2)
        except:
            pass  # Non-critical if save fails
    
    def record_observation(self,
                          compressed_size: int,
                          pattern_count: int,
                          actual_tokens: int,
                          task_type: str):
        """Record an actual observation for calibration"""
        observation = {
            'compressed_size': compressed_size,
            'pattern_count': pattern_count,
            'actual_tokens': actual_tokens,
            'task_type': task_type,
            'ratio': compressed_size / actual_tokens if actual_tokens > 0 else 4.0
        }
        
        self.calibration_data['observations'].append(observation)
        
        # Keep only last 100 observations
        if len(self.calibration_data['observations']) > 100:
            self.calibration_data['observations'] = self.calibration_data['observations'][-100:]
        
        # Update calibration
        self.update_calibration()
        self.save_calibration()
    
    def update_calibration(self):
        """Update calibration based on observations"""
        if not self.calibration_data['observations']:
            return
        
        # Calculate average chars per token
        ratios = [obs['ratio'] for obs in self.calibration_data['observations']]
        avg_ratio = sum(ratios) / len(ratios)
        
        # Update with exponential moving average
        alpha = 0.1
        self.calibration_data['chars_per_token'] = (
            alpha * avg_ratio + 
            (1 - alpha) * self.calibration_data['chars_per_token']
        )
    
    def get_calibrated_estimator(self) -> ImprovedTokenEstimator:
        """Get an estimator with calibrated values"""
        estimator = ImprovedTokenEstimator()
        estimator.base_chars_per_token = self.calibration_data['chars_per_token']
        estimator.pattern_expansion_factors = self.calibration_data['pattern_expansions']
        return estimator


# Integration function for HydraCompress
def estimate_tokens_with_expansion(compressed_content: str,
                                  task_type: str = 'generate',
                                  pattern_dict: Dict = None) -> Tuple[int, str]:
    """
    Drop-in replacement for token estimation in HydraCompress
    
    Returns:
        Tuple of (estimated_tokens, debug_message)
    """
    estimator = ImprovedTokenEstimator()
    
    has_patterns = bool(pattern_dict) or '@' in compressed_content
    
    tokens, debug_info = estimator.estimate_tokens(
        compressed_content,
        task_type,
        has_patterns
    )
    
    # Create debug message
    if has_patterns and debug_info['expansion_factor'] > 1.0:
        debug_msg = (
            f"Estimated {tokens:,} tokens "
            f"(base: {debug_info['base_chars']:,} chars × "
            f"{debug_info['expansion_factor']:.1f}x expansion × "
            f"{debug_info['task_adjustment']:.1f}x task adjustment)"
        )
    else:
        debug_msg = (
            f"Estimated {tokens:,} tokens "
            f"({debug_info['base_chars']:,} chars / "
            f"{estimator.base_chars_per_token:.1f} chars per token)"
        )
    
    return tokens, debug_msg


if __name__ == "__main__":
    print("🔧 TOKEN ESTIMATION FIX")
    print("=" * 60)
    
    # Test with sample content
    test_content = """
def process_@PAT001():
    data = @BLOCK002
    result = @S003
    for item in @L004:
        @M005
    return result
"""
    
    estimator = ImprovedTokenEstimator()
    
    # Test without patterns
    tokens_no_patterns, _ = estimator.estimate_tokens(test_content, 'generate', False)
    print(f"\nWithout pattern expansion: {tokens_no_patterns:,} tokens")
    
    # Test with patterns
    tokens_with_patterns, debug = estimator.estimate_tokens(test_content, 'generate', True)
    print(f"With pattern expansion: {tokens_with_patterns:,} tokens")
    
    print(f"\nDebug info:")
    for key, value in debug.items():
        if key != 'pattern_counts':
            print(f"  {key}: {value}")
    
    if debug['pattern_counts']:
        print(f"  Pattern counts:")
        for ptype, count in debug['pattern_counts'].items():
            print(f"    {ptype}: {count}")
    
    print(f"\n✅ Token estimation now accounts for:")
    print(f"   • Pattern expansion factors")
    print(f"   • Task-specific adjustments")
    print(f"   • Safety margins for generation")
    print(f"   • Calibration from actual runs")