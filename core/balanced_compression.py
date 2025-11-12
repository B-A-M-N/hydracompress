#!/usr/bin/env python3
"""
Balanced compression - find patterns while preserving 75% content
The goal: Get reasonable compression (1.3-1.5x) while maintaining code structure
"""

class BalancedCompressionStrategy:
    """
    Balance between compression and fidelity
    Current problem: Either 1.7x (too aggressive) or 1.0x (no compression)
    Solution: Target 1.3x compression with 75% retention
    """
    
    def __init__(self):
        # Balanced targets
        self.TARGET_COMPRESSION = 1.33  # 75% retention = 1.33x compression
        self.MIN_RETENTION = 0.75  # 75% minimum for code
        self.MAX_COMPRESSION = 1.5  # Don't exceed 1.5x for safety
        
    def calculate_safe_compression(self, original_size: int) -> dict:
        """Calculate safe compression targets"""
        
        # For 75% retention, max compression is 1.33x
        safe_compressed_size = int(original_size * self.MIN_RETENTION)
        safe_ratio = original_size / safe_compressed_size
        
        return {
            'original_size': original_size,
            'target_compressed_size': safe_compressed_size,
            'target_ratio': safe_ratio,
            'min_retention': self.MIN_RETENTION,
            'max_compression': self.MAX_COMPRESSION
        }
    
    def extract_safe_patterns(self, content: str) -> tuple[str, dict, float]:
        """
        Extract patterns while maintaining 75% content
        
        Strategy:
        1. Find truly repetitive patterns (appearing 3+ times)
        2. Replace only the most frequent patterns
        3. Stop when approaching 75% retention limit
        """
        
        original_size = len(content)
        target_size = int(original_size * self.MIN_RETENTION)
        
        # Find patterns (simple approach for demonstration)
        patterns = {}
        pattern_savings = []
        
        # Look for repeated lines
        lines = content.split('\n')
        line_counts = {}
        for line in lines:
            if len(line) > 10:  # Only consider substantial lines
                line_counts[line] = line_counts.get(line, 0) + 1
        
        # Find patterns that appear 3+ times
        pattern_id = 0
        for line, count in line_counts.items():
            if count >= 3:
                pattern_id += 1
                pattern_key = f"P{pattern_id}"
                patterns[pattern_key] = line
                # Calculate savings: (original length - pattern key length) * (occurrences - 1)
                savings = (len(line) - len(pattern_key)) * (count - 1)
                pattern_savings.append((pattern_key, line, count, savings))
        
        # Sort by savings
        pattern_savings.sort(key=lambda x: x[3], reverse=True)
        
        # Apply patterns carefully to maintain 75% retention
        compressed = content
        current_size = original_size
        applied_patterns = {}
        
        for pattern_key, pattern_text, count, savings in pattern_savings:
            # Check if applying this pattern keeps us above 75% retention
            new_size = current_size - savings
            retention = new_size / original_size
            
            if retention >= self.MIN_RETENTION:
                # Safe to apply this pattern
                compressed = compressed.replace(pattern_text, pattern_key)
                applied_patterns[pattern_key] = pattern_text
                current_size = new_size
            else:
                # Would compress too much, stop
                break
        
        actual_retention = len(compressed) / original_size
        
        return compressed, applied_patterns, actual_retention
    
    def get_recommendation(self, content: str) -> dict:
        """Get compression recommendation"""
        
        # Analyze content
        lines = content.split('\n')
        unique_lines = len(set(lines))
        total_lines = len(lines)
        repetition_ratio = 1 - (unique_lines / total_lines) if total_lines > 0 else 0
        
        return {
            'repetition_ratio': repetition_ratio,
            'recommended_compression': min(1.5, 1 + repetition_ratio * 0.5),
            'can_compress_safely': repetition_ratio > 0.2,
            'strategy': 'balanced_patterns' if repetition_ratio > 0.2 else 'minimal'
        }


# Test the balanced approach
if __name__ == "__main__":
    strategy = BalancedCompressionStrategy()
    
    # Test with repetitive code
    test_code = """
def process_item(item):
    result = validate(item)
    result = transform(result)
    result = save(result)
    return result

def process_item(item):
    result = validate(item)
    result = transform(result)
    result = save(result)
    return result

def analyze_item(item):
    data = load(item)
    data = clean(data)
    data = analyze(data)
    return data
"""
    
    print("BALANCED COMPRESSION TEST")
    print("=" * 50)
    print(f"Original size: {len(test_code)} chars")
    
    # Get safe targets
    targets = strategy.calculate_safe_compression(len(test_code))
    print(f"\nSafe targets:")
    print(f"  Target size: {targets['target_compressed_size']} chars")
    print(f"  Target ratio: {targets['target_ratio']:.2f}x")
    print(f"  Min retention: {targets['min_retention']:.0%}")
    
    # Extract patterns safely
    compressed, patterns, retention = strategy.extract_safe_patterns(test_code)
    
    print(f"\nResults:")
    print(f"  Compressed size: {len(compressed)} chars")
    print(f"  Actual retention: {retention:.1%}")
    print(f"  Compression ratio: {len(test_code)/len(compressed):.2f}x")
    print(f"  Patterns found: {len(patterns)}")
    
    if retention >= 0.75:
        print("  ✅ Meets fidelity requirement (75% retention)")
    else:
        print("  ❌ Below fidelity requirement")
    
    # Get recommendation
    rec = strategy.get_recommendation(test_code)
    print(f"\nRecommendation:")
    print(f"  Repetition: {rec['repetition_ratio']:.1%}")
    print(f"  Recommended compression: {rec['recommended_compression']:.2f}x")
    print(f"  Strategy: {rec['strategy']}")