#!/usr/bin/env python3
"""
Test the intelligent workflow integration
"""

import asyncio
import sys
import os

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from core.intelligent_workflow import IntelligentWorkflow

async def test_workflow():
    """Test various intents with the intelligent workflow"""
    
    print("🧪 Testing Intelligent Workflow Integration\n")
    
    # Initialize workflow
    workflow = IntelligentWorkflow()
    
    # Test cases covering different intents
    test_cases = [
        {
            "prompt": "Write a function to calculate fibonacci numbers",
            "expected_intent": "generate",
            "workspace_files": {}
        },
        {
            "prompt": "Why is this code throwing a TypeError?",
            "expected_intent": "debug",
            "workspace_files": {
                "test.py": "def add(a, b):\n    return a + b\n\nresult = add('5', 3)"
            }
        },
        {
            "prompt": "Explain how this compression algorithm works",
            "expected_intent": "explain",
            "workspace_files": {
                "compress.py": "def compress(data):\n    patterns = {}\n    # Find patterns\n    return compressed"
            }
        },
        {
            "prompt": "Refactor this code to be more efficient",
            "expected_intent": "refactor",
            "workspace_files": {
                "slow.py": "result = []\nfor i in range(100):\n    result.append(i * 2)"
            }
        },
        {
            "prompt": "Add error handling to this function",
            "expected_intent": "add_feature",
            "workspace_files": {
                "api.py": "def fetch_data(url):\n    response = requests.get(url)\n    return response.json()"
            }
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}: {test['prompt'][:50]}...")
        print(f"Expected Intent: {test['expected_intent']}")
        
        try:
            # Process with intelligent workflow
            response = await workflow.process(
                prompt=test['prompt'],
                workspace_files=test['workspace_files']
            )
            
            # Show response preview
            print(f"✅ Response generated ({len(response)} chars)")
            print(f"Preview: {response[:200]}...")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print(f"\n{'='*60}")
    print("✅ All tests completed!")

async def test_compression_integration():
    """Test compression with context retrieval"""
    
    print("\n🔮 Testing Compression Integration\n")
    
    workflow = IntelligentWorkflow()
    
    # Large repetitive code file
    large_code = """
def process_user_data(user_id):
    # Validate user_id
    if not user_id:
        raise ValueError("user_id is required")
    if not isinstance(user_id, int):
        raise TypeError("user_id must be an integer")
    
    # Fetch user data
    user = db.get_user(user_id)
    if not user:
        raise ValueError("User not found")
    
    return user

def process_order_data(order_id):
    # Validate order_id
    if not order_id:
        raise ValueError("order_id is required")
    if not isinstance(order_id, int):
        raise TypeError("order_id must be an integer")
    
    # Fetch order data
    order = db.get_order(order_id)
    if not order:
        raise ValueError("Order not found")
    
    return order

def process_product_data(product_id):
    # Validate product_id
    if not product_id:
        raise ValueError("product_id is required")
    if not isinstance(product_id, int):
        raise TypeError("product_id must be an integer")
    
    # Fetch product data
    product = db.get_product(product_id)
    if not product:
        raise ValueError("Product not found")
    
    return product
""" * 10  # Repeat for compression testing
    
    workspace = {
        "data_processor.py": large_code,
        "utils.py": "def validate_id(id_value, id_name):\n    pass",
        "db.py": "def get_user(id): pass\ndef get_order(id): pass"
    }
    
    # Test with prompt that should trigger compression
    prompt = "Refactor these repetitive validation functions to use a common pattern"
    
    print(f"📊 Original workspace size: {sum(len(v) for v in workspace.values()):,} chars")
    
    response = await workflow.process(prompt, workspace)
    
    print(f"✅ Generated response: {len(response)} chars")
    print(f"Response preview:\n{response[:300]}...")

async def main():
    """Run all tests"""
    
    # Check if Ollama is available
    try:
        import requests
        resp = requests.get("http://localhost:11434/api/tags", timeout=2)
        print("✅ Ollama is running\n")
    except:
        print("⚠️ Warning: Ollama not running - some tests may fail")
        print("Start with: ollama serve")
        print("Pull model: ollama pull qwen2.5-coder:1.5b\n")
    
    # Run tests
    await test_workflow()
    await test_compression_integration()

if __name__ == "__main__":
    asyncio.run(main())