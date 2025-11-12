#!/usr/bin/env python3
"""
Test that file context is properly passed to Ollama
"""

import requests
import json

def test_context_with_files():
    """Test Ollama with proper Python file context"""
    
    print("🧪 Testing Context Fix for Ollama\n")
    print("=" * 60)
    
    # Simulate uploaded Python files context
    context = """
UPLOADED FILES:

=== hydracompress.py ===
import numpy as np
from typing import Dict, List, Tuple
from core.pattern_extractor import PatternExtractorV2
from core.hierarchical_compressor import HierarchicalCompressor

class HydraCompress:
    def __init__(self):
        self.pattern_extractor = PatternExtractorV2()
        self.hierarchical = HierarchicalCompressor()
    
    def compress(self, content: str) -> Dict:
        # Compression logic here
        return {'compressed': content[:100], 'ratio': 10.5}

=== pattern_extractor.py ===
class PatternExtractorV2:
    def extract_patterns(self, content: str) -> Tuple[str, Dict]:
        # Find repetitive patterns
        patterns = {}
        compressed = content
        return compressed, patterns

PROJECT SUMMARY:
- Total files: 5
- Project type: Python
- This is the HydraCompress compression system written in Python
"""
    
    # Test prompt that previously returned JavaScript/webpack answer
    test_prompt = f"""You are HydraCompress AI, an assistant for the HydraCompress Python compression system.

IMPORTANT: The uploaded files are from the HydraCompress project itself - a Python-based compression system.
Do NOT suggest JavaScript/webpack/npm solutions. This is a PYTHON project.

System Context and Uploaded Files:
{context}

User Question: How can I combine all these Python files into a single monoscript application?

Provide a helpful response based on the ACTUAL uploaded Python files above.

If asked to combine files or create a monoscript:
- Use Python approaches (not JavaScript/webpack)
- Consider the actual structure of the uploaded HydraCompress files
- Suggest Python-specific solutions like creating a single module or using Python packaging

Response:"""
    
    print("📝 Test Prompt:")
    print("-" * 40)
    print("How can I combine all these Python files into a single monoscript application?")
    print("\n📊 Context includes:")
    print("- Actual Python file content")
    print("- Project type: Python") 
    print("- Clear instruction: NOT JavaScript/webpack")
    
    print("\n🤖 Calling Ollama with fixed context...")
    print("-" * 40)
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5-coder:1.5b",
                "prompt": test_prompt,
                "options": {
                    "num_predict": 500,
                    "temperature": 0.7,
                    "stream": False
                },
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get('response', 'No response')
            
            print("✅ Ollama Response:")
            print(answer[:800])
            
            # Check if response is appropriate
            print("\n" + "=" * 60)
            print("🔍 Response Analysis:")
            
            if 'webpack' in answer.lower() or 'npm' in answer.lower() or 'javascript' in answer.lower():
                print("❌ FAIL: Response mentions JavaScript/webpack/npm")
                print("   The model is not using the provided Python context!")
            elif 'python' in answer.lower() or '.py' in answer.lower() or 'import' in answer.lower():
                print("✅ PASS: Response is Python-focused")
                print("   The model is correctly using the provided context!")
            else:
                print("⚠️ UNCLEAR: Response doesn't clearly indicate language")
            
            # Check for specific Python suggestions
            python_keywords = ['__init__.py', 'setup.py', 'pyinstaller', 'cx_freeze', 
                             'single file', 'module', 'package', 'class', 'import']
            found_keywords = [kw for kw in python_keywords if kw in answer.lower()]
            
            if found_keywords:
                print(f"\n✅ Found Python-specific suggestions: {', '.join(found_keywords)}")
            
        else:
            print(f"❌ Error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Ollama not running. Start with: ollama serve")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("\n📋 Expected Correct Response Should Include:")
    print("• Python-based solution (not JavaScript/webpack)")
    print("• Suggestions like creating a single Python module")
    print("• Using __init__.py to combine modules")
    print("• Tools like PyInstaller or cx_Freeze for standalone apps")
    print("• Python packaging approaches")

if __name__ == "__main__":
    test_context_with_files()