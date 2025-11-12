#!/usr/bin/env python3
"""
Test compression targets: 20x for deduplication, 3x for prose
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.aggressive_compressor import AggressiveCompressor
from core.enhanced_dynamic_system import EnhancedDynamicSystem
import tiktoken

def generate_repetitive_code():
    """Generate highly repetitive code for testing 20x compression"""
    template = """
def process_{name}(data):
    '''Process {name} data'''
    if not data:
        raise ValueError("{name} data is empty")
    
    result = []
    for item in data:
        if validate_{name}(item):
            processed = transform_{name}(item)
            result.append(processed)
        else:
            log_error("{name} validation failed for item: " + str(item))
    
    return result

def validate_{name}(item):
    '''Validate {name} item'''
    if not item:
        return False
    if not hasattr(item, '{name}_id'):
        return False
    return True

def transform_{name}(item):
    '''Transform {name} item'''
    return {{
        'id': item.{name}_id,
        'processed': True,
        'timestamp': time.time()
    }}
"""
    
    # Generate 10 similar functions with different names
    code = ""
    names = ['user', 'order', 'product', 'customer', 'invoice', 
             'payment', 'shipping', 'inventory', 'report', 'analytics']
    
    for name in names:
        code += template.format(name=name)
        # Add some duplicate blocks
        code += template.format(name=name)  # Intentional duplicate
    
    return code

def generate_mixed_prose():
    """Generate mixed prose for testing 3x compression"""
    prose = """
The system architecture consists of multiple layers that work together to provide 
comprehensive functionality. The data layer handles all database operations and ensures 
data integrity through validation and constraints. The business logic layer implements 
the core application rules and workflows. The presentation layer manages user interfaces 
and API endpoints.

The data layer uses PostgreSQL for relational data and Redis for caching. The data layer 
ensures consistency through transactions and implements optimistic locking where appropriate. 
The data layer also provides connection pooling and query optimization.

The business logic layer processes requests from the presentation layer and applies 
business rules before interacting with the data layer. The business logic layer includes 
validation, authorization, and workflow management. The business logic layer ensures that 
all operations comply with business requirements.

The presentation layer includes both REST APIs and GraphQL endpoints. The presentation layer 
handles authentication, request validation, and response formatting. The presentation layer 
also manages WebSocket connections for real-time updates.

Performance optimization is achieved through multiple strategies. Caching reduces database 
load by storing frequently accessed data. Query optimization ensures efficient data retrieval. 
Connection pooling manages database connections effectively. Lazy loading defers data loading 
until needed.

Security measures include authentication, authorization, and encryption. Authentication verifies 
user identity through various methods. Authorization controls access to resources based on roles 
and permissions. Encryption protects sensitive data both in transit and at rest.

The system uses microservices architecture for scalability. Each service handles specific 
business capabilities. Services communicate through message queues and REST APIs. Service 
discovery enables dynamic routing. Load balancing distributes traffic across instances.

Monitoring and logging provide visibility into system behavior. Metrics track performance 
and resource usage. Logs capture detailed information about operations. Alerts notify 
administrators of issues. Dashboards visualize system health.
"""
    return prose

def test_deduplication_compression():
    """Test 20x compression target for repetitive code"""
    print("\n" + "="*60)
    print("TESTING 20x COMPRESSION FOR DEDUPLICATION")
    print("="*60)
    
    # Generate repetitive code
    code = generate_repetitive_code()
    
    # Initialize compressor
    compressor = AggressiveCompressor()
    
    # Compress
    compressed, patterns, metrics = compressor.aggressive_dedup(code)
    
    # Display results
    print(f"\n📊 DEDUPLICATION TEST RESULTS:")
    print(f"   Original size: {len(code):,} chars")
    print(f"   Original tokens: {metrics['original_tokens']:,}")
    print(f"   Compressed size: {len(compressed):,} chars")
    print(f"   Compressed tokens: {metrics['compressed_tokens']:,}")
    print(f"   Dictionary size: {metrics['dict_chars']:,} chars")
    print(f"   Total size: {metrics['total_chars']:,} chars")
    print(f"\n🎯 COMPRESSION RATIOS:")
    print(f"   Character ratio: {metrics['char_ratio']:.1f}x")
    print(f"   Token ratio: {metrics['token_ratio']:.1f}x")
    print(f"   Patterns found: {metrics['patterns_found']}")
    
    # Verify decompression
    decompressed = compressor.decompress(compressed, patterns)
    if decompressed == code:
        print(f"\n✅ Decompression successful - data integrity preserved")
    else:
        print(f"\n❌ Decompression failed - data corrupted")
    
    # Check if we met the target
    if metrics['char_ratio'] >= 20:
        print(f"\n🎉 TARGET MET: Achieved {metrics['char_ratio']:.1f}x compression (target: 20x)")
    else:
        print(f"\n⚠️  TARGET MISSED: Only {metrics['char_ratio']:.1f}x compression (target: 20x)")
    
    return metrics

def test_prose_compression():
    """Test 3x compression target for mixed prose"""
    print("\n" + "="*60)
    print("TESTING 3x COMPRESSION FOR PROSE")
    print("="*60)
    
    # Generate prose
    prose = generate_mixed_prose()
    
    # Initialize compressor
    compressor = AggressiveCompressor()
    
    # Compress
    compressed, patterns, metrics = compressor.compress_prose(prose)
    
    # Display results
    print(f"\n📊 PROSE COMPRESSION TEST RESULTS:")
    print(f"   Original size: {len(prose):,} chars")
    print(f"   Original tokens: {metrics['original_tokens']:,}")
    print(f"   Compressed size: {len(compressed):,} chars")
    print(f"   Compressed tokens: {metrics['compressed_tokens']:,}")
    print(f"   Dictionary size: {metrics['dict_chars']:,} chars")
    print(f"   Total size: {metrics['total_chars']:,} chars")
    print(f"\n🎯 COMPRESSION RATIOS:")
    print(f"   Character ratio: {metrics['char_ratio']:.1f}x")
    print(f"   Token ratio: {metrics['token_ratio']:.1f}x")
    print(f"   Patterns found: {metrics['patterns_found']}")
    
    # Verify decompression
    decompressed = compressor.decompress(compressed, patterns)
    if decompressed == prose:
        print(f"\n✅ Decompression successful - data integrity preserved")
    else:
        print(f"\n❌ Decompression failed - data corrupted")
    
    # Check if we met the target
    if metrics['char_ratio'] >= 3:
        print(f"\n🎉 TARGET MET: Achieved {metrics['char_ratio']:.1f}x compression (target: 3x)")
    else:
        print(f"\n⚠️  TARGET MISSED: Only {metrics['char_ratio']:.1f}x compression (target: 3x)")
    
    return metrics

def test_dynamic_system():
    """Test the complete dynamic compression system"""
    print("\n" + "="*60)
    print("TESTING DYNAMIC COMPRESSION SYSTEM")
    print("="*60)
    
    # Initialize dynamic system
    system = EnhancedDynamicSystem()
    
    # Test with different content types
    test_cases = [
        ("Repetitive code", generate_repetitive_code()),
        ("Mixed prose", generate_mixed_prose()),
    ]
    
    for name, content in test_cases:
        print(f"\n📝 Testing: {name}")
        
        # Analyze and compress
        result = system.analyze_and_compress(content)
        
        print(f"   Content type: {result['analysis']['content_type']}")
        print(f"   Strategy used: {result['strategy']}")
        print(f"   Compression ratio: {result['ratio']:.1f}x")
        print(f"   Repetition score: {result['analysis']['repetition_score']:.2f}")
        print(f"   Pattern density: {result['analysis']['pattern_density']:.2f}")
    
    # Test query-driven compression
    print("\n" + "="*60)
    print("TESTING QUERY-DRIVEN COMPRESSION")
    print("="*60)
    
    queries = [
        "Debug authentication error in user login",
        "Show system architecture overview",
        "Find validate_user function implementation"
    ]
    
    for query in queries:
        print(f"\n🔍 Query: '{query}'")
        result = system.complete_dynamic_pipeline(query)
        print(f"   Query type: {result['query_type']}")
        print(f"   Files retrieved: {result['files_retrieved']}")
        print(f"   Files included: {result['files_included']}")
        print(f"   Original size: {result['original_size']}")
        print(f"   Compressed size: {result['compressed_size']}")
        print(f"   Effective ratio: {result['effective_ratio']:.1f}x")
        print(f"   Coverage: {result['coverage']}")

def main():
    print("\n🚀 HYDRACOMPRESS COMPRESSION TARGET TESTS")
    print("Testing 20x minimum for deduplication and 3x for prose\n")
    
    # Test individual targets
    dedup_metrics = test_deduplication_compression()
    prose_metrics = test_prose_compression()
    
    # Test dynamic system
    test_dynamic_system()
    
    # Summary
    print("\n" + "="*60)
    print("FINAL SUMMARY")
    print("="*60)
    
    dedup_success = dedup_metrics['char_ratio'] >= 20
    prose_success = prose_metrics['char_ratio'] >= 3
    
    print(f"\n📊 Deduplication: {'✅ PASS' if dedup_success else '❌ FAIL'} ({dedup_metrics['char_ratio']:.1f}x / 20x target)")
    print(f"📊 Prose: {'✅ PASS' if prose_success else '❌ FAIL'} ({prose_metrics['char_ratio']:.1f}x / 3x target)")
    
    if dedup_success and prose_success:
        print("\n🎉 ALL COMPRESSION TARGETS MET!")
    else:
        print("\n⚠️  Some targets not met. Further optimization needed.")

if __name__ == "__main__":
    main()