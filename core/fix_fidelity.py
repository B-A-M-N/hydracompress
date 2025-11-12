#!/usr/bin/env python3
"""
Fix the fidelity system - it's showing wrong values and not enforcing limits
The REAL fidelity should be based on content retention, not fake metrics
"""

class RealFidelityManager:
    """
    Real fidelity based on actual content preservation
    Not fake "100% syntactic" when 42% of content is gone!
    """
    
    def __init__(self):
        # REAL thresholds based on content retention
        self.MIN_SYNTACTIC_RETENTION = 0.75  # Must keep 75% of content for syntax
        self.MIN_SEMANTIC_RETENTION = 0.60   # Must keep 60% for meaning
        self.MIN_FUNCTIONAL_RETENTION = 0.50 # Must keep 50% for function
        
    def calculate_real_fidelity(self, original: str, compressed: str) -> dict:
        """
        Calculate REAL fidelity based on content retention
        
        Not some made-up numbers!
        """
        if not original or not compressed:
            return {
                'syntactic': 0.0,
                'semantic': 0.0,
                'functional': 0.0,
                'content_retention': 0.0,
                'is_valid': False
            }
        
        # REAL metric: How much content remains?
        content_retention = len(compressed) / len(original)
        
        # Syntactic fidelity = content retention (you can't preserve syntax without content!)
        syntactic = content_retention
        
        # Semantic fidelity slightly higher (meaning can survive some compression)
        semantic = min(1.0, content_retention * 1.2)
        
        # Functional fidelity (does it still work?)
        functional = 1.0 if content_retention >= 0.5 else content_retention * 2
        
        return {
            'syntactic': syntactic,
            'semantic': semantic,
            'functional': functional,
            'content_retention': content_retention,
            'is_valid': syntactic >= self.MIN_SYNTACTIC_RETENTION
        }
    
    def enforce_fidelity(self, original: str, compressed: str) -> tuple[str, dict]:
        """
        Enforce fidelity limits - if too compressed, return original
        
        Returns: (content_to_use, fidelity_scores)
        """
        fidelity = self.calculate_real_fidelity(original, compressed)
        
        # If syntactic fidelity below 75%, REJECT compression
        if fidelity['syntactic'] < self.MIN_SYNTACTIC_RETENTION:
            print(f"⚠️ FIDELITY ENFORCEMENT: Syntactic {fidelity['syntactic']:.1%} < {self.MIN_SYNTACTIC_RETENTION:.0%}")
            print(f"   Content retention only {fidelity['content_retention']:.1%}")
            print(f"   REJECTING compression, using original")
            
            # Return original with perfect fidelity
            return original, {
                'syntactic': 1.0,
                'semantic': 1.0,
                'functional': 1.0,
                'content_retention': 1.0,
                'is_valid': True,
                'action': 'reverted_to_original'
            }
        
        # Compression is acceptable
        return compressed, fidelity
    
    def check_stage_fidelity(self, original: str, stage_output: str, stage_name: str) -> bool:
        """
        Check if a compression stage maintains fidelity
        
        Returns True if acceptable, False if should abort
        """
        fidelity = self.calculate_real_fidelity(original, stage_output)
        
        print(f"📊 {stage_name} Fidelity Check:")
        print(f"   Content Retention: {fidelity['content_retention']:.1%}")
        print(f"   Syntactic: {fidelity['syntactic']:.1%} (min {self.MIN_SYNTACTIC_RETENTION:.0%})")
        
        if fidelity['syntactic'] < self.MIN_SYNTACTIC_RETENTION:
            print(f"   ❌ FAILED - Syntactic fidelity too low")
            return False
        
        print(f"   ✅ PASSED - Fidelity acceptable")
        return True


# Test the real fidelity
if __name__ == "__main__":
    manager = RealFidelityManager()
    
    # Test case from your logs
    original = "x" * 13058  # Original content
    compressed = "x" * 7610  # 58.3% remaining
    
    print("TEST CASE: 13,058 → 7,610 chars (58.3% remaining)")
    print("-" * 50)
    
    fidelity = manager.calculate_real_fidelity(original, compressed)
    print(f"\nREAL Fidelity Scores:")
    print(f"  Syntactic: {fidelity['syntactic']:.1%} (should be 58.3%, not 100%!)")
    print(f"  Semantic: {fidelity['semantic']:.1%}")
    print(f"  Functional: {fidelity['functional']:.1%}")
    print(f"  Valid: {fidelity['is_valid']}")
    
    print("\nEnforcement Test:")
    result, final_fidelity = manager.enforce_fidelity(original, compressed)
    print(f"  Result length: {len(result)} (should be {len(original)} - reverted)")
    print(f"  Final syntactic: {final_fidelity['syntactic']:.1%}")
    print(f"  Action: {final_fidelity.get('action', 'compressed')}")