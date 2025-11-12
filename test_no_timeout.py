#!/usr/bin/env python3
"""
Test that Ollama generation works without timeouts
for resource-constrained environments
"""

import requests
import time
import sys

def test_no_timeout_generation():
    """Test generation without timeout"""
    
    print("🧪 Testing Ollama Generation Without Timeouts")
    print("=" * 60)
    
    # Complex prompt that might take time to generate
    prompt = """
You are analyzing the HydraCompress system. Please provide a detailed explanation of:

1. How to combine all Python modules into a single monolithic application
2. The best practices for Python module organization
3. Step-by-step instructions for creating a standalone executable
4. Code examples for each step
5. Potential issues and solutions

Be thorough and provide complete code examples.
"""
    
    print("📝 Testing with complex prompt that may take time...")
    print(f"Prompt length: {len(prompt)} characters")
    
    print("\n⏳ Starting generation (NO TIMEOUT set)...")
    print("This may take several minutes on resource-constrained systems.")
    print("-" * 40)
    
    start_time = time.time()
    
    try:
        # Make request with NO timeout
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5-coder:1.5b",
                "prompt": prompt,
                "options": {
                    "num_predict": 1000,  # Generate substantial response
                    "temperature": 0.7,
                    "stream": False
                },
                "stream": False
            },
            timeout=None  # NO TIMEOUT - critical for slow systems
        )
        
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('response', 'No response')
            
            print(f"\n✅ Generation completed successfully!")
            print(f"⏱️ Time taken: {elapsed:.1f} seconds")
            print(f"📊 Response length: {len(response_text)} characters")
            print("\n📄 Response preview:")
            print("-" * 40)
            print(response_text[:500] + "...")
            
            if elapsed > 60:
                print(f"\n💡 Note: Generation took {elapsed:.1f}s - this is normal for resource-constrained systems")
                print("    The NO TIMEOUT setting allowed it to complete successfully!")
            
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            
    except requests.exceptions.ReadTimeout:
        print("❌ FAILED: Request timed out!")
        print("    This should NOT happen with timeout=None")
        print("    Check if timeouts are properly removed")
        
    except requests.exceptions.ConnectionError:
        print("❌ Ollama not running")
        print("Start with: ollama serve")
        
    except KeyboardInterrupt:
        elapsed = time.time() - start_time
        print(f"\n⚠️ Interrupted after {elapsed:.1f} seconds")
        print("Generation was still running (this is expected for long operations)")
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    
    print("\n" + "=" * 60)
    print("📋 Configuration Summary:")
    print("• Timeout: None (unlimited)")
    print("• Model: qwen2.5-coder:1.5b")
    print("• Max tokens: 1000")
    print("• Suitable for: Resource-constrained environments")
    print("\n✅ The system is configured to handle long-running generations!")

if __name__ == "__main__":
    test_no_timeout_generation()