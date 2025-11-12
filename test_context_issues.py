#!/usr/bin/env python3
"""
Test and demonstrate context management issues and fixes
"""

import sys
import os

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from core.context_debugger import ContextDebugger, ContextFailureMode
from core.context_preservation import ContextPreservationSystem

def demonstrate_context_failures():
    """
    Demonstrate common context failures
    """
    print("=" * 70)
    print("DEMONSTRATING CONTEXT FAILURES IN HYDRACOMPRESS")
    print("=" * 70)
    
    debugger = ContextDebugger()
    
    # Failure 1: No conversation history
    print("\n1. NO CONVERSATION HISTORY")
    print("-" * 40)
    
    bad_prompt = "Generate the next function"
    good_prompt = "Continuing our HydraCompress discussion from earlier, generate the next function"
    
    print(f"❌ Bad prompt: '{bad_prompt}'")
    print(f"   Problem: No reference to previous context")
    
    print(f"\n✅ Good prompt: '{good_prompt}'")
    print(f"   Solution: Explicitly references previous discussion")
    
    # Failure 2: Over-compression destroying context
    print("\n2. OVER-COMPRESSION DESTROYING CONTEXT")
    print("-" * 40)
    
    original = """
    We've been implementing HydraCompress with the following features:
    - Pattern extraction for 20x compression
    - Semantic deduplication for finding equivalent code
    - Hierarchical context trees for structure
    
    Now, please generate the complete implementation of the embedding space 
    compression with all the methods we discussed including clustering, 
    quantization, and dimensionality reduction.
    """
    
    bad_compressed = "@discussion:hc4a2f @features:list3 @request:gen_embed"
    good_compressed = """
    @context:hydracompress_implementation
    Previous features: pattern extraction (20x), semantic dedup, hierarchical trees
    
    REQUEST: Generate complete embedding space compression implementation
    INCLUDE: clustering, quantization, dimensionality reduction
    """
    
    print(f"Original ({len(original)} chars):")
    print(original[:200] + "...")
    
    print(f"\n❌ Bad compression ({len(bad_compressed)} chars):")
    print(bad_compressed)
    print("   Problem: Lost all meaningful context and instructions")
    
    print(f"\n✅ Good compression ({len(good_compressed)} chars):")
    print(good_compressed)
    print("   Solution: Preserved key instructions and context")
    
    # Failure 3: Missing pattern dictionary
    print("\n3. PATTERN DICTIONARY NOT AVAILABLE")
    print("-" * 40)
    
    compressed_with_patterns = "@func:process_data @class:Handler @import:numpy"
    
    print(f"Compressed content: {compressed_with_patterns}")
    print("\n❌ Without dictionary:")
    print("   Model sees: '@func:process_data' - meaningless")
    print("   Result: Generic or confused response")
    
    print("\n✅ With dictionary:")
    pattern_dict = {
        "@func:process_data": "def process_data(input): return transformed",
        "@class:Handler": "class Handler: def handle(self, request): ...",
        "@import:numpy": "import numpy as np"
    }
    print("   Pattern dictionary provided:")
    for pattern, expansion in pattern_dict.items():
        print(f"     {pattern} -> {expansion}")
    print("   Result: Model understands the actual code")
    
    # Failure 4: State management problem
    print("\n4. STATE MANAGEMENT FAILURE")
    print("-" * 40)
    
    print("❌ What often happens:")
    print("   Turn 1: User asks about HydraCompress")
    print("   Turn 2: User says 'continue' -> Model has no context")
    print("   Turn 3: User says 'fix the error' -> Model doesn't know what error")
    
    print("\n✅ What should happen:")
    conversation_state = [
        "Turn 1: Discussed HydraCompress architecture",
        "Turn 2: Implemented pattern extraction",
        "Turn 3: Working on embedding compression"
    ]
    print("   Maintained state:")
    for state in conversation_state:
        print(f"     {state}")
    print("   Each turn includes previous context")

def test_context_preservation():
    """
    Test the context preservation system
    """
    print("\n" + "=" * 70)
    print("TESTING CONTEXT PRESERVATION SYSTEM")
    print("=" * 70)
    
    preservation = ContextPreservationSystem(max_context_size=1000)
    
    # Test case: Mixed importance content
    test_context = """
    === CRITICAL INSTRUCTIONS ===
    You MUST generate the complete implementation with all functions.
    Do not forget to include error handling and logging.
    
    === PREVIOUS DISCUSSION ===
    We discussed HydraCompress and its compression patterns.
    The system achieves 126x compression through multiple techniques.
    
    === CODE CONTEXT ===
    def example_function():
        # This is just an example
        pass
    
    class SampleClass:
        def __init__(self):
            self.data = []
    
    === BOILERPLATE ===
    import os
    import sys
    import json
    # ... 50 more imports ...
    
    === CURRENT REQUEST ===
    Continue implementing the context-aware compression system.
    """
    
    # Test preservation
    preserved, info = preservation.preserve_context(test_context, target_size=500)
    
    print("\nOriginal context length:", len(test_context))
    print("Preserved context length:", len(preserved))
    print(f"Compression ratio: {info['compression_ratio']:.1f}x")
    
    print("\nPreserved context preview:")
    print("-" * 40)
    print(preserved[:400] + "...")
    
    # Check what was preserved
    print("\n✅ Critical elements check:")
    critical_phrases = [
        "MUST generate",
        "complete implementation",
        "Do not forget",
        "Continue implementing"
    ]
    
    for phrase in critical_phrases:
        if phrase in test_context:
            status = "✅ Preserved" if phrase in preserved else "❌ Lost"
            print(f"  '{phrase}': {status}")
    
    # Create preservation report
    report = preservation.create_preservation_report(test_context, preserved, info.get('compression_map', {}))
    print("\n" + report)

def test_context_debugging():
    """
    Test the context debugging system
    """
    print("\n" + "=" * 70)
    print("TESTING CONTEXT DEBUGGING")
    print("=" * 70)
    
    debugger = ContextDebugger()
    
    # Simulate a failed interaction
    prompt = "@compressed:hc4a2f @request:continue"
    response = "I don't have enough context to continue. Could you provide more information?"
    expected = "Implementation of embedding space compression with clustering"
    
    # Diagnose the failure
    diagnostics = debugger.diagnose_context_failure(prompt, response, expected)
    
    # Create diagnostic report
    report = debugger.create_diagnostic_report(diagnostics)
    print(report)
    
    # Test the fix
    print("\n" + "=" * 70)
    print("APPLYING FIXES")
    print("=" * 70)
    
    conversation_history = [
        "User: Let's implement HydraCompress",
        "Assistant: Starting with pattern extraction...",
        "User: Now add embedding compression"
    ]
    
    original_prompt = "Continue with the implementation"
    
    # Apply fixes
    fixed_prompt, fixes = debugger.fix_context_chain(
        original_prompt,
        conversation_history,
        compression_enabled=True
    )
    
    print("Original prompt:", original_prompt)
    print("\nFixes applied:", fixes)
    print("\nFixed prompt:")
    print("-" * 40)
    print(fixed_prompt)

def main():
    """Run all tests"""
    
    # First show the problems
    demonstrate_context_failures()
    
    # Then show the solutions
    test_context_preservation()
    
    # Finally show debugging
    test_context_debugging()
    
    print("\n" + "=" * 70)
    print("KEY TAKEAWAYS")
    print("=" * 70)
    print("""
1. Always include conversation history in prompts
2. Protect critical instructions from compression
3. Include pattern dictionary with compressed content
4. Maintain conversation state across turns
5. Use moderate compression for instructions
6. Test without compression first to isolate issues
7. Add explicit context markers for clarity
    """)

if __name__ == "__main__":
    main()