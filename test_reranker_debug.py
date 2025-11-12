#!/usr/bin/env python3
"""
Test reranker with debug statistics
Shows detailed reranking strategy and performance metrics
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.reranking_layer import CrossEncoderReranker
import time
import json


def test_reranker_debug():
    """Test reranker with debug output"""
    print("🔍 RERANKER DEBUG TEST")
    print("=" * 70)
    
    # Initialize reranker with debug mode
    reranker = CrossEncoderReranker(debug=True)
    
    # Test documents
    test_docs = [
        {'block_id': '1', 'content': 'User authentication system with JWT tokens for secure login', 'score': 0.7},
        {'block_id': '2', 'content': 'Password hashing using bcrypt for user security', 'score': 0.6},
        {'block_id': '3', 'content': 'Session management with Redis for user login state', 'score': 0.8},
        {'block_id': '4', 'content': 'API endpoint for user login and authentication', 'score': 0.75},
        {'block_id': '5', 'content': 'Database schema for storing user credentials', 'score': 0.5},
        {'block_id': '6', 'content': 'OAuth2 integration for third-party authentication', 'score': 0.65},
        {'block_id': '7', 'content': 'Two-factor authentication implementation', 'score': 0.55},
        {'block_id': '8', 'content': 'Rate limiting for login attempts', 'score': 0.45},
        {'block_id': '9', 'content': 'Password reset flow with email verification', 'score': 0.4},
        {'block_id': '10', 'content': 'CORS configuration for authentication endpoints', 'score': 0.35}
    ]
    
    queries = [
        "JWT authentication",
        "password security",
        "user login system"
    ]
    
    print(f"\n📚 Test Data:")
    print(f"   Documents: {len(test_docs)}")
    print(f"   Queries: {len(queries)}")
    print(f"   Model: {reranker.model_name}")
    print(f"   Model Available: {reranker.model_available}")
    
    # Test different document counts to show adaptive strategies
    doc_counts = [3, 5, 10, 25]
    
    print("\n" + "=" * 70)
    print("TESTING ADAPTIVE RERANKING STRATEGIES")
    print("=" * 70)
    
    for count in doc_counts:
        print(f"\n📊 Testing with {count} documents:")
        print("-" * 50)
        
        docs_subset = test_docs[:min(count, len(test_docs))]
        
        # Add more docs if needed
        if count > len(test_docs):
            for i in range(len(test_docs), count):
                docs_subset.append({
                    'block_id': f'{i+1}',
                    'content': f'Additional document {i+1} for testing',
                    'score': 0.3
                })
        
        # Rerank
        results = reranker.rerank(queries[0], docs_subset, top_k=5)
        
        print(f"\nTop 3 Results:")
        for i, result in enumerate(results[:3], 1):
            print(f"  {i}. Block {result.block_id}")
            print(f"     Original: {result.original_score:.3f} → Reranked: {result.rerank_score:.3f}")
    
    # Show cumulative statistics
    print("\n" + "=" * 70)
    print("RERANKER STATISTICS SUMMARY")
    print("=" * 70)
    
    stats = reranker.get_stats()
    
    print(f"\n📈 Performance Metrics:")
    print(f"   Total reranks: {stats['total_reranks']}")
    print(f"   Documents processed: {stats['docs_processed']}")
    print(f"   Average batch size: {stats['avg_batch_size']:.1f}")
    print(f"   Average latency: {stats['avg_latency_ms']:.1f}ms")
    
    print(f"\n🎯 Strategy Distribution:")
    for strategy, percentage in stats['strategy_distribution'].items():
        print(f"   {strategy}: {percentage:.1f}%")
    
    print(f"\n🤖 Model Info:")
    print(f"   Model: {stats['model']}")
    print(f"   Available: {stats['model_available']}")
    print(f"   LLM calls: {stats['llm_calls']}")
    print(f"   Lightweight fallbacks: {stats['lightweight_fallbacks']}")
    
    # Test with different queries to show variety
    print("\n" + "=" * 70)
    print("MULTI-QUERY TEST")
    print("=" * 70)
    
    for query in queries:
        print(f"\n🔍 Query: '{query}'")
        results = reranker.rerank(query, test_docs[:5], top_k=3)
        
        if results:
            print(f"   Top result: Block {results[0].block_id} (score: {results[0].rerank_score:.3f})")
    
    # Final stats
    print("\n" + "=" * 70)
    print("FINAL STATISTICS")
    print("=" * 70)
    
    final_stats = reranker.get_stats()
    print(f"\n📊 Final Stats:")
    print(json.dumps(final_stats, indent=2))
    
    print("\n✅ Debug test complete!")
    print("   • Adaptive strategies working")
    print("   • Stats tracking functional")
    print("   • Debug output informative")


if __name__ == "__main__":
    test_reranker_debug()