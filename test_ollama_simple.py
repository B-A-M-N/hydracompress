#!/usr/bin/env python3
"""Simple test of Ollama integration"""

import requests
import json

def test_ollama():
    """Test basic Ollama generation"""
    
    print("Testing Ollama generation...")
    
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5-coder:1.5b",
            "prompt": "Write a Python function to add two numbers",
            "options": {
                "num_predict": 100,
                "temperature": 0.7,
                "stream": False
            },
            "stream": False
        },
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Ollama response:")
        print(result.get('response', 'No response'))
    else:
        print(f"❌ Error: {response.status_code}")

if __name__ == "__main__":
    test_ollama()