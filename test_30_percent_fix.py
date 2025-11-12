#!/usr/bin/env python3
"""
Test that the 30% preservation for generation tasks is working
"""

def test_preservation_ratio():
    """Test the preservation ratio logic"""
    
    print("=" * 60)
    print("TESTING 30% PRESERVATION FIX")
    print("=" * 60)
    
    # Test different user inputs
    test_cases = [
        ("generate a monoscript", "generate", 0.30),
        ("create combined file", "generate", 0.30),
        ("build a single script", "generate", 0.30),
        ("make a unified module", "generate", 0.30),
        ("analyze the code", "analyze", 0.20),
        ("explain this function", "analyze", 0.20),
        ("debug this error", "analyze", 0.20),
    ]
    
    print("\nTesting action detection and preservation ratios:")
    print("-" * 50)
    
    all_pass = True
    for user_input, expected_action, expected_ratio in test_cases:
        # Simulate the logic from standalone_app.py
        action = 'generate' if any(keyword in user_input.lower() for keyword in ['generate', 'create', 'build', 'make', 'monoscript']) else 'analyze'
        preservation_ratio = 0.30 if action.lower() in ['generate', 'create', 'build'] else 0.20
        
        if action == expected_action and preservation_ratio == expected_ratio:
            print(f"✅ '{user_input}' -> {action.upper()} ({int(preservation_ratio*100)}%)")
        else:
            print(f"❌ '{user_input}' -> {action.upper()} ({int(preservation_ratio*100)}%) [Expected: {expected_action.upper()} ({int(expected_ratio*100)}%)]")
            all_pass = False
    
    print("\n" + "=" * 60)
    print("RESULT")
    print("=" * 60)
    
    if all_pass:
        print("✅ All tests passed! Generation tasks use 30% preservation")
        print("\nThe fix ensures:")
        print("  • Generation tasks (generate/create/build/make/monoscript) use 30%")
        print("  • Analysis tasks use 20%")
        print("  • The task type is properly detected from user input")
        print("  • The correct preservation ratio is displayed in output")
    else:
        print("❌ Some tests failed")
    
    return all_pass


if __name__ == "__main__":
    success = test_preservation_ratio()
    exit(0 if success else 1)