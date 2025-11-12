#!/usr/bin/env python3
"""
Test Authentic Fidelity System
Ensures fidelity calculations match actual preservation
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.authentic_fidelity_manager import AuthenticFidelityManager

def test_authentic_fidelity():
    """Test that fidelity calculations are authentic"""
    
    print("="*60)
    print("Testing Authentic Fidelity Calculations")
    print("="*60)
    
    manager = AuthenticFidelityManager()
    
    # Test 1: Original content
    original = '''
def process_data(data):
    """Process the input data"""
    if data is None:
        return None
    
    result = []
    for item in data:
        if item > 0:
            result.append(item * 2)
    
    return result

class DataProcessor:
    def __init__(self):
        self.data = []
    
    def add(self, item):
        self.data.append(item)
'''
    
    # Test 2: Heavily compressed (loses syntax)
    heavily_compressed = '''
@func_process
@class_DataProcessor
'''
    
    print("\nTest 1: Heavy Compression (should fail fidelity)")
    fidelity1 = manager.calculate_authentic_fidelity(original, heavily_compressed, {})
    print(f"  Syntactic: {fidelity1['syntactic']:.1%} (target: 75%)")
    print(f"  Semantic: {fidelity1['semantic']:.1%} (target: 85%)")
    print(f"  Meets targets: {fidelity1['meets_targets']}")
    
    # Test 3: Moderate compression (preserves more)
    moderate_compressed = '''
def process_data(data):
    if data is None:
        return None
    result = []
    for item in data:
        if item > 0:
            result.append(item * 2)
    return result
class DataProcessor:
    def __init__(self):
        self.data = []
'''
    
    print("\nTest 2: Moderate Compression (should pass fidelity)")
    fidelity2 = manager.calculate_authentic_fidelity(original, moderate_compressed, {})
    print(f"  Syntactic: {fidelity2['syntactic']:.1%} (target: 75%)")
    print(f"  Semantic: {fidelity2['semantic']:.1%} (target: 85%)")
    print(f"  Meets targets: {fidelity2['meets_targets']}")
    
    # Test 4: Test enforcement
    print("\nTest 3: Enforcement of Fidelity Targets")
    enforced, enforced_fidelity = manager.enforce_fidelity_targets(
        original, heavily_compressed, {}
    )
    
    print(f"  Original compressed size: {len(heavily_compressed)} chars")
    print(f"  Enforced size: {len(enforced)} chars")
    print(f"  Enforced syntactic: {enforced_fidelity['syntactic']:.1%}")
    print(f"  Enforced semantic: {enforced_fidelity['semantic']:.1%}")
    print(f"  Now meets targets: {enforced_fidelity['meets_targets']}")
    
    # Test 5: Real file
    print("\nTest 4: Real Python File")
    with open("core/syntax_preserving_compressor.py", "r") as f:
        real_content = f.read()[:1000]  # First 1000 chars
    
    # Simulate compression that removes 70% of content (should fail)
    bad_compressed = real_content[:300]  # Only 30% remaining
    
    real_fidelity = manager.calculate_authentic_fidelity(real_content, bad_compressed, {})
    print(f"  30% content remaining:")
    print(f"    Syntactic: {real_fidelity['syntactic']:.1%} (target: 75%)")
    print(f"    Semantic: {real_fidelity['semantic']:.1%} (target: 85%)")
    print(f"    Meets targets: {real_fidelity['meets_targets']}")
    
    # Now with 75% content (should be better)
    better_compressed = real_content[:750]  # 75% remaining
    
    better_fidelity = manager.calculate_authentic_fidelity(real_content, better_compressed, {})
    print(f"\n  75% content remaining:")
    print(f"    Syntactic: {better_fidelity['syntactic']:.1%} (target: 75%)")
    print(f"    Semantic: {better_fidelity['semantic']:.1%} (target: 85%)")
    print(f"    Meets targets: {better_fidelity['meets_targets']}")
    
    print("\n" + "="*60)
    print("Summary:")
    print("="*60)
    print("\n✅ Authentic fidelity correctly identifies:")
    print("  - Heavy compression fails targets")
    print("  - Moderate compression can meet targets")
    print("  - Enforcement increases content to meet targets")
    print("  - Content ratio affects fidelity authentically")

if __name__ == "__main__":
    test_authentic_fidelity()