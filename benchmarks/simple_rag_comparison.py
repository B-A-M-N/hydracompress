#!/usr/bin/env python3
"""
Simplified RAG vs HydraCompress comparison
Direct testing without complex async flows
"""

import time
import json
import numpy as np
from typing import Dict, List, Tuple

# Add path for imports
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def create_test_codebase() -> Dict[str, str]:
    """Create a simple test codebase"""
    return {
        'auth.py': """
def authenticate(username, password):
    user = get_user(username)
    if verify_password(password, user.password_hash):
        return create_token(user)
    return None

def verify_password(password, hash):
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest() == hash

def create_token(user):
    return f"token_{user.id}_{time.time()}"
""",
        'database.py': """
class UserDB:
    def get_user(self, username):
        return self.users.get(username)
    
    def create_user(self, username, password):
        self.users[username] = hash_password(password)

class TransactionDB:
    def log_transaction(self, user_id, amount):
        self.transactions.append({'user': user_id, 'amount': amount})
""",
        'payment.py': """
def process_payment(user, amount, card):
    if not validate_card(card):
        return False
    if not check_funds(card, amount):
        return False
    log_transaction(user.id, amount)
    return True

def validate_card(card):
    return len(card) == 16

def check_funds(card, amount):
    # Mock check
    return True
"""
    }


def test_standard_rag(codebase: Dict[str, str], queries: List[str]):
    """Test standard RAG approach"""
    print("\n📊 STANDARD RAG RESULTS:")
    print("-" * 50)
    
    # Chunk all files (simple: one chunk per file for this test)
    chunks = []
    for filename, content in codebase.items():
        # Split into smaller chunks (every 200 chars)
        for i in range(0, len(content), 200):
            chunks.append({
                'file': filename,
                'content': content[i:i+200],
                'start': i
            })
    
    print(f"Created {len(chunks)} chunks")
    
    results = []
    for query in queries:
        # Simple keyword search
        query_words = query.lower().split()
        scored_chunks = []
        
        for chunk in chunks:
            score = sum(1 for word in query_words 
                       if word in chunk['content'].lower())
            if score > 0:
                scored_chunks.append((chunk, score))
        
        # Get top 3 chunks
        scored_chunks.sort(key=lambda x: x[1], reverse=True)
        top_chunks = scored_chunks[:3]
        
        # Check coverage
        retrieved_files = set(c[0]['file'] for c in top_chunks)
        total_context = sum(len(c[0]['content']) for c in top_chunks)
        
        results.append({
            'query': query,
            'chunks_retrieved': len(top_chunks),
            'files_covered': len(retrieved_files),
            'context_size': total_context,
            'top_score': top_chunks[0][1] if top_chunks else 0
        })
        
        print(f"\nQuery: '{query[:40]}...'")
        print(f"  Retrieved: {len(top_chunks)} chunks from {len(retrieved_files)} files")
        print(f"  Context: {total_context} chars")
        print(f"  Best match score: {top_chunks[0][1] if top_chunks else 0}")
    
    return results


def test_hydracompress(codebase: Dict[str, str], queries: List[str]):
    """Test HydraCompress approach"""
    print("\n📊 HYDRACOMPRESS RESULTS:")
    print("-" * 50)
    
    try:
        from hydra_compress import HydraCompress
        
        # Initialize compressor
        hydra = HydraCompress()
        
        # Compress entire codebase
        combined = "\n\n".join(f"# {f}\n{c}" for f, c in codebase.items())
        
        start = time.time()
        compressed = hydra.compress(combined)
        compression_time = time.time() - start
        
        compression_ratio = len(combined) / len(compressed['compressed']) if 'compressed' in compressed else 1.0
        
        print(f"Compressed {len(codebase)} files in {compression_time:.2f}s")
        print(f"Compression ratio: {compression_ratio:.1f}x")
        print(f"Context size: {len(compressed['compressed'])} chars")
        
        results = []
        for query in queries:
            # Check what's preserved in compression
            query_words = query.lower().split()
            
            # Count how many query terms appear in compressed output
            compressed_text = compressed['compressed'].lower()
            found_words = sum(1 for word in query_words if word in compressed_text)
            
            # Check which files are referenced
            files_mentioned = sum(1 for f in codebase.keys() 
                                if f.replace('.py', '') in compressed_text)
            
            results.append({
                'query': query,
                'compression_ratio': compression_ratio,
                'context_size': len(compressed['compressed']),
                'query_terms_found': found_words,
                'files_preserved': files_mentioned,
                'coverage': found_words / len(query_words) if query_words else 0
            })
            
            print(f"\nQuery: '{query[:40]}...'")
            print(f"  Query terms found: {found_words}/{len(query_words)}")
            print(f"  Files preserved: {files_mentioned}/{len(codebase)}")
            print(f"  Coverage: {found_words / len(query_words) * 100:.0f}%")
        
        return results, compressed
        
    except Exception as e:
        print(f"Error testing HydraCompress: {e}")
        return [], None


def compare_approaches():
    """Compare RAG vs HydraCompress"""
    print("="*60)
    print("RAG vs HYDRACOMPRESS COMPARISON")
    print("="*60)
    
    # Create test data
    codebase = create_test_codebase()
    queries = [
        "how does authentication work",
        "verify password user token",
        "process payment validate card",
        "database transaction log",
        "what databases are used"
    ]
    
    print(f"\n📚 Test setup:")
    print(f"  Files: {len(codebase)}")
    print(f"  Total size: {sum(len(c) for c in codebase.values())} chars")
    print(f"  Queries: {len(queries)}")
    
    # Test standard RAG
    rag_results = test_standard_rag(codebase, queries)
    
    # Test HydraCompress
    hydra_results, compressed = test_hydracompress(codebase, queries)
    
    # Compare results
    print("\n" + "="*60)
    print("COMPARISON SUMMARY")
    print("="*60)
    
    # Initialize variables
    avg_rag_context = 0
    avg_hydra_context = 0
    avg_rag_chunks = 0
    avg_hydra_coverage = 0
    
    if rag_results and hydra_results:
        # Average metrics
        avg_rag_context = np.mean([r['context_size'] for r in rag_results])
        avg_hydra_context = hydra_results[0]['context_size'] if hydra_results else 0
        
        avg_rag_chunks = np.mean([r['chunks_retrieved'] for r in rag_results])
        avg_hydra_coverage = np.mean([r['coverage'] for r in hydra_results])
        
        print(f"\n📊 Context Efficiency:")
        print(f"  Standard RAG: {avg_rag_context:.0f} chars per query")
        print(f"  HydraCompress: {avg_hydra_context:.0f} chars (all queries)")
        print(f"  Winner: {'HydraCompress ✅' if avg_hydra_context < avg_rag_context * len(queries) else 'Standard RAG ✅'}")
        
        print(f"\n📊 Query Coverage:")
        print(f"  Standard RAG: {avg_rag_chunks:.1f} chunks per query")
        print(f"  HydraCompress: {avg_hydra_coverage:.1%} term coverage")
        
        print(f"\n📊 Key Advantages:")
        print(f"  Standard RAG:")
        print(f"    • Precise chunk retrieval")
        print(f"    • Lower memory usage per query")
        print(f"    • Established patterns")
        
        print(f"\n  HydraCompress:")
        print(f"    • Full codebase context")
        print(f"    • Better cross-file understanding")
        print(f"    • Single compression for all queries")
        
        # Determine winner
        print(f"\n🏆 VERDICT:")
        if compressed and avg_hydra_coverage > 0.7:
            print(f"  HydraCompress shows promise!")
            print(f"  • Provides full context in compressed form")
            print(f"  • Better for tasks requiring whole codebase understanding")
            print(f"  • Needs embedding-based retrieval for better precision")
        else:
            print(f"  Standard RAG currently more reliable")
            print(f"  • Better precision for specific queries")
            print(f"  • HydraCompress needs better query preservation")
    else:
        print("Could not complete comparison")
    
    # Save results
    results = {
        'rag': rag_results,
        'hydracompress': hydra_results,
        'comparison': {
            'rag_avg_context': avg_rag_context if rag_results else 0,
            'hydra_total_context': avg_hydra_context if hydra_results else 0,
            'queries_tested': len(queries)
        }
    }
    
    with open('simple_comparison_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📁 Results saved to simple_comparison_results.json")


if __name__ == "__main__":
    compare_approaches()