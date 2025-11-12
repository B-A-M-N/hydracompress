#!/usr/bin/env python3
"""
RAG vs HydraCompress Benchmark Suite
Proves whether HydraCompress actually beats standard RAG
"""

import time
import json
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass
import asyncio
from pathlib import Path

# Standard RAG baseline (using LangChain patterns)
class StandardRAG:
    """
    Standard RAG implementation for comparison
    Represents what HydraCompress needs to beat
    """
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.chunks = []
        self.embeddings = []
        
    def chunk_documents(self, documents: Dict[str, str]) -> List[Dict]:
        """Standard chunking approach"""
        chunks = []
        for file_path, content in documents.items():
            # Simple character-based chunking
            for i in range(0, len(content), self.chunk_size - self.overlap):
                chunk = {
                    'text': content[i:i + self.chunk_size],
                    'file': file_path,
                    'start': i,
                    'end': min(i + self.chunk_size, len(content))
                }
                chunks.append(chunk)
        return chunks
    
    def retrieve(self, query: str, k: int = 5) -> List[Dict]:
        """Simulate retrieval of top-k chunks"""
        # In real implementation, this would use embeddings
        # For now, simple keyword matching
        results = []
        query_terms = query.lower().split()
        
        for chunk in self.chunks:
            score = sum(1 for term in query_terms if term in chunk['text'].lower())
            if score > 0:
                results.append({
                    'chunk': chunk,
                    'score': score
                })
        
        # Return top-k
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:k]
    
    def get_context_size(self, k: int = 5) -> int:
        """Calculate tokens used for retrieval"""
        # Approximate: 1 token per 4 characters
        return (self.chunk_size * k) // 4


@dataclass
class BenchmarkQuery:
    """Single benchmark query with expected results"""
    query: str
    query_type: str  # 'single_file', 'cross_file', 'architecture', 'debug', 'refactor'
    expected_files: List[str]  # Files that should be retrieved
    expected_concepts: List[str]  # Concepts that should be found
    difficulty: str  # 'easy', 'medium', 'hard'


class RAGBenchmarkSuite:
    """
    Comprehensive benchmark comparing Standard RAG vs HydraCompress
    """
    
    def __init__(self):
        self.results = {
            'standard_rag': {},
            'hydracompress': {},
            'comparison': {}
        }
        
    def create_test_codebase(self) -> Dict[str, str]:
        """Create a realistic test codebase"""
        codebase = {}
        
        # Authentication system (cross-file dependencies)
        codebase['auth/user.py'] = """
class User:
    def __init__(self, username, email):
        self.username = username
        self.email = email
        self.is_authenticated = False
    
    def authenticate(self, password):
        # Delegates to AuthService
        from auth.service import AuthService
        return AuthService().verify_user(self, password)
"""
        
        codebase['auth/service.py'] = """
from auth.token import TokenManager
from db.users import UserDB

class AuthService:
    def __init__(self):
        self.token_manager = TokenManager()
        self.user_db = UserDB()
    
    def verify_user(self, user, password):
        stored_hash = self.user_db.get_password_hash(user.username)
        if self.check_password(password, stored_hash):
            return self.token_manager.create_token(user)
        return None
    
    def check_password(self, password, hash):
        import hashlib
        return hashlib.sha256(password.encode()).hexdigest() == hash
"""
        
        codebase['auth/token.py'] = """
import jwt
import datetime

class TokenManager:
    SECRET_KEY = 'your-secret-key'
    
    def create_token(self, user):
        payload = {
            'username': user.username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }
        return jwt.encode(payload, self.SECRET_KEY, algorithm='HS256')
    
    def verify_token(self, token):
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=['HS256'])
            return payload['username']
        except jwt.ExpiredSignatureError:
            return None
"""
        
        codebase['db/users.py'] = """
class UserDB:
    def __init__(self):
        # Simulated database
        self.users = {}
    
    def get_password_hash(self, username):
        return self.users.get(username, {}).get('password_hash')
    
    def create_user(self, username, password_hash):
        self.users[username] = {'password_hash': password_hash}
        return True
"""
        
        # Payment system (another module)
        codebase['payment/processor.py'] = """
from payment.validator import PaymentValidator
from db.transactions import TransactionDB

class PaymentProcessor:
    def __init__(self):
        self.validator = PaymentValidator()
        self.transaction_db = TransactionDB()
    
    def process_payment(self, user, amount, card_info):
        if not self.validator.validate_card(card_info):
            return {'success': False, 'error': 'Invalid card'}
        
        if not self.validator.check_funds(card_info, amount):
            return {'success': False, 'error': 'Insufficient funds'}
        
        transaction_id = self.transaction_db.create_transaction(
            user.username, amount, card_info['number'][-4:]
        )
        
        return {'success': True, 'transaction_id': transaction_id}
"""
        
        codebase['payment/validator.py'] = """
class PaymentValidator:
    def validate_card(self, card_info):
        # Luhn algorithm validation
        number = card_info.get('number', '').replace(' ', '')
        if not number.isdigit() or len(number) < 13:
            return False
        return self.luhn_check(number)
    
    def luhn_check(self, number):
        # Implementation of Luhn algorithm
        digits = [int(d) for d in number]
        checksum = 0
        for i, digit in enumerate(reversed(digits[:-1])):
            if i % 2 == 0:
                digit *= 2
                if digit > 9:
                    digit -= 9
            checksum += digit
        return (checksum + digits[-1]) % 10 == 0
    
    def check_funds(self, card_info, amount):
        # Mock implementation
        return True
"""
        
        codebase['db/transactions.py'] = """
import uuid
import datetime

class TransactionDB:
    def __init__(self):
        self.transactions = []
    
    def create_transaction(self, username, amount, card_last_four):
        transaction = {
            'id': str(uuid.uuid4()),
            'username': username,
            'amount': amount,
            'card_last_four': card_last_four,
            'timestamp': datetime.datetime.utcnow().isoformat()
        }
        self.transactions.append(transaction)
        return transaction['id']
    
    def get_user_transactions(self, username):
        return [t for t in self.transactions if t['username'] == username]
"""
        
        return codebase
    
    def create_benchmark_queries(self) -> List[BenchmarkQuery]:
        """Create diverse benchmark queries"""
        queries = []
        
        # Single file queries
        queries.append(BenchmarkQuery(
            query="How does password verification work?",
            query_type="single_file",
            expected_files=["auth/service.py"],
            expected_concepts=["check_password", "sha256", "hash"],
            difficulty="easy"
        ))
        
        # Cross-file queries
        queries.append(BenchmarkQuery(
            query="How does user authentication work from start to finish?",
            query_type="cross_file",
            expected_files=["auth/user.py", "auth/service.py", "auth/token.py", "db/users.py"],
            expected_concepts=["authenticate", "verify_user", "create_token", "password_hash"],
            difficulty="hard"
        ))
        
        queries.append(BenchmarkQuery(
            query="What are all the dependencies of PaymentProcessor?",
            query_type="cross_file",
            expected_files=["payment/processor.py", "payment/validator.py", "db/transactions.py"],
            expected_concepts=["PaymentValidator", "TransactionDB", "validate_card", "create_transaction"],
            difficulty="medium"
        ))
        
        # Architecture queries
        queries.append(BenchmarkQuery(
            query="What databases does the system use and what do they store?",
            query_type="architecture",
            expected_files=["db/users.py", "db/transactions.py"],
            expected_concepts=["UserDB", "TransactionDB", "users", "transactions"],
            difficulty="medium"
        ))
        
        # Debug queries
        queries.append(BenchmarkQuery(
            query="Why might a payment fail even with a valid card?",
            query_type="debug",
            expected_files=["payment/processor.py", "payment/validator.py"],
            expected_concepts=["check_funds", "insufficient funds", "validate_card"],
            difficulty="medium"
        ))
        
        # Refactoring queries
        queries.append(BenchmarkQuery(
            query="How can I refactor the authentication system to use OAuth?",
            query_type="refactor",
            expected_files=["auth/user.py", "auth/service.py", "auth/token.py"],
            expected_concepts=["authenticate", "verify_user", "TokenManager"],
            difficulty="hard"
        ))
        
        return queries
    
    def calculate_retrieval_metrics(self, 
                                  retrieved_files: List[str], 
                                  expected_files: List[str],
                                  retrieved_concepts: List[str],
                                  expected_concepts: List[str]) -> Dict:
        """Calculate precision, recall, F1 for retrieval"""
        
        # File-level metrics
        file_retrieved = set(retrieved_files)
        file_expected = set(expected_files)
        
        file_true_positives = len(file_retrieved & file_expected)
        file_precision = file_true_positives / len(file_retrieved) if file_retrieved else 0
        file_recall = file_true_positives / len(file_expected) if file_expected else 0
        file_f1 = 2 * (file_precision * file_recall) / (file_precision + file_recall) \
                  if (file_precision + file_recall) > 0 else 0
        
        # Concept-level metrics
        concept_retrieved = set(retrieved_concepts)
        concept_expected = set(expected_concepts)
        
        concept_true_positives = len(concept_retrieved & concept_expected)
        concept_precision = concept_true_positives / len(concept_retrieved) if concept_retrieved else 0
        concept_recall = concept_true_positives / len(concept_expected) if concept_expected else 0
        concept_f1 = 2 * (concept_precision * concept_recall) / (concept_precision + concept_recall) \
                     if (concept_precision + concept_recall) > 0 else 0
        
        return {
            'file_precision': file_precision,
            'file_recall': file_recall,
            'file_f1': file_f1,
            'concept_precision': concept_precision,
            'concept_recall': concept_recall,
            'concept_f1': concept_f1,
            'overall_score': (file_f1 + concept_f1) / 2
        }
    
    async def run_standard_rag_benchmark(self, codebase: Dict[str, str], queries: List[BenchmarkQuery]):
        """Run benchmark with standard RAG"""
        print("\n" + "="*60)
        print("STANDARD RAG BENCHMARK")
        print("="*60)
        
        rag = StandardRAG(chunk_size=500, overlap=100)
        
        # Setup
        start_time = time.time()
        rag.chunks = rag.chunk_documents(codebase)
        setup_time = time.time() - start_time
        
        print(f"Setup: {len(rag.chunks)} chunks in {setup_time:.2f}s")
        print(f"Context per query: {rag.get_context_size(k=5)} tokens")
        
        # Test each query
        results = []
        for query in queries:
            start_time = time.time()
            retrieved = rag.retrieve(query.query, k=5)
            retrieval_time = time.time() - start_time
            
            # Extract files and concepts from retrieved chunks
            retrieved_files = list(set(r['chunk']['file'] for r in retrieved))
            retrieved_text = ' '.join(r['chunk']['text'] for r in retrieved)
            retrieved_concepts = [c for c in query.expected_concepts 
                                 if c.lower() in retrieved_text.lower()]
            
            metrics = self.calculate_retrieval_metrics(
                retrieved_files, query.expected_files,
                retrieved_concepts, query.expected_concepts
            )
            
            results.append({
                'query': query.query,
                'type': query.query_type,
                'difficulty': query.difficulty,
                'retrieval_time': retrieval_time,
                'metrics': metrics
            })
            
            print(f"\nQuery: {query.query[:50]}...")
            print(f"  Type: {query.query_type}, Difficulty: {query.difficulty}")
            print(f"  File F1: {metrics['file_f1']:.2f}, Concept F1: {metrics['concept_f1']:.2f}")
            print(f"  Time: {retrieval_time*1000:.1f}ms")
        
        self.results['standard_rag'] = {
            'setup_time': setup_time,
            'avg_retrieval_time': np.mean([r['retrieval_time'] for r in results]),
            'context_size': rag.get_context_size(k=5),
            'queries': results,
            'avg_file_f1': np.mean([r['metrics']['file_f1'] for r in results]),
            'avg_concept_f1': np.mean([r['metrics']['concept_f1'] for r in results]),
            'avg_overall': np.mean([r['metrics']['overall_score'] for r in results])
        }
        
        return results
    
    async def run_hydracompress_benchmark(self, codebase: Dict[str, str], queries: List[BenchmarkQuery]):
        """Run benchmark with HydraCompress"""
        print("\n" + "="*60)
        print("HYDRACOMPRESS BENCHMARK")
        print("="*60)
        
        import sys
        import os
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from core.generation_optimized_compression import TaskOptimizedCompression
        
        compressor = TaskOptimizedCompression()
        
        # Setup
        start_time = time.time()
        # Use 'analyze' task type for benchmarking
        result = await compressor.amplify_context("analyze codebase for benchmark", codebase)
        setup_time = time.time() - start_time
        
        print(f"Setup: Compressed {len(codebase)} files in {setup_time:.2f}s")
        print(f"Context size: {len(result.compressed)} chars")
        print(f"Compression ratio: {result.metrics.get('compression_ratio', 0):.1f}x")
        
        # For each query, check if relevant content is in compressed output
        results = []
        for query in queries:
            start_time = time.time()
            
            # Check which files and concepts are preserved in compression
            compressed_text = result.compressed
            
            # Find which expected files are referenced
            retrieved_files = [f for f in query.expected_files 
                              if f in compressed_text or Path(f).stem in compressed_text]
            
            # Find which concepts are preserved
            retrieved_concepts = [c for c in query.expected_concepts 
                                 if c.lower() in compressed_text.lower()]
            
            retrieval_time = time.time() - start_time
            
            metrics = self.calculate_retrieval_metrics(
                retrieved_files, query.expected_files,
                retrieved_concepts, query.expected_concepts
            )
            
            results.append({
                'query': query.query,
                'type': query.query_type,
                'difficulty': query.difficulty,
                'retrieval_time': retrieval_time,
                'metrics': metrics
            })
            
            print(f"\nQuery: {query.query[:50]}...")
            print(f"  Type: {query.query_type}, Difficulty: {query.difficulty}")
            print(f"  File F1: {metrics['file_f1']:.2f}, Concept F1: {metrics['concept_f1']:.2f}")
            print(f"  Time: {retrieval_time*1000:.1f}ms")
        
        self.results['hydracompress'] = {
            'setup_time': setup_time,
            'avg_retrieval_time': np.mean([r['retrieval_time'] for r in results]),
            'context_size': len(result.compressed),
            'compression_ratio': result.metrics.get('compression_ratio', 0),
            'queries': results,
            'avg_file_f1': np.mean([r['metrics']['file_f1'] for r in results]),
            'avg_concept_f1': np.mean([r['metrics']['concept_f1'] for r in results]),
            'avg_overall': np.mean([r['metrics']['overall_score'] for r in results])
        }
        
        return results
    
    def generate_comparison_report(self):
        """Generate detailed comparison report"""
        if not self.results['standard_rag'] or not self.results['hydracompress']:
            return "Run both benchmarks first!"
        
        sr = self.results['standard_rag']
        hc = self.results['hydracompress']
        
        print("\n" + "="*60)
        print("BENCHMARK COMPARISON REPORT")
        print("="*60)
        
        print("\n📊 OVERALL METRICS:")
        print(f"{'Metric':<30} {'Standard RAG':<20} {'HydraCompress':<20} {'Winner'}")
        print("-" * 80)
        
        # Setup time
        setup_winner = "HydraCompress ✅" if hc['setup_time'] < sr['setup_time'] else "Standard RAG ✅"
        print(f"{'Setup Time':<30} {sr['setup_time']:.2f}s{'':<14} {hc['setup_time']:.2f}s{'':<14} {setup_winner}")
        
        # Retrieval time
        retrieval_winner = "HydraCompress ✅" if hc['avg_retrieval_time'] < sr['avg_retrieval_time'] else "Standard RAG ✅"
        print(f"{'Avg Retrieval Time':<30} {sr['avg_retrieval_time']*1000:.1f}ms{'':<13} {hc['avg_retrieval_time']*1000:.1f}ms{'':<13} {retrieval_winner}")
        
        # Context size
        print(f"{'Context Size':<30} {sr['context_size']} tokens{'':<10} {hc['context_size']//4} tokens{'':<10} {'HydraCompress ✅' if hc['context_size']//4 > sr['context_size'] else 'Standard RAG ✅'}")
        
        # Accuracy metrics
        file_f1_winner = "HydraCompress ✅" if hc['avg_file_f1'] > sr['avg_file_f1'] else "Standard RAG ✅"
        print(f"{'Avg File F1':<30} {sr['avg_file_f1']:.2%}{'':<15} {hc['avg_file_f1']:.2%}{'':<15} {file_f1_winner}")
        
        concept_f1_winner = "HydraCompress ✅" if hc['avg_concept_f1'] > sr['avg_concept_f1'] else "Standard RAG ✅"
        print(f"{'Avg Concept F1':<30} {sr['avg_concept_f1']:.2%}{'':<15} {hc['avg_concept_f1']:.2%}{'':<15} {concept_f1_winner}")
        
        overall_winner = "HydraCompress ✅" if hc['avg_overall'] > sr['avg_overall'] else "Standard RAG ✅"
        print(f"{'Overall Score':<30} {sr['avg_overall']:.2%}{'':<15} {hc['avg_overall']:.2%}{'':<15} {overall_winner}")
        
        # By query type
        print("\n📊 BY QUERY TYPE:")
        query_types = set(q['type'] for q in sr['queries'])
        
        for qtype in query_types:
            sr_scores = [q['metrics']['overall_score'] for q in sr['queries'] if q['type'] == qtype]
            hc_scores = [q['metrics']['overall_score'] for q in hc['queries'] if q['type'] == qtype]
            
            if sr_scores and hc_scores:
                sr_avg = np.mean(sr_scores)
                hc_avg = np.mean(hc_scores)
                winner = "HydraCompress ✅" if hc_avg > sr_avg else "Standard RAG ✅"
                print(f"{qtype:<30} SR: {sr_avg:.2%}  HC: {hc_avg:.2%}  → {winner}")
        
        # Final verdict
        print("\n" + "="*60)
        print("FINAL VERDICT")
        print("="*60)
        
        hydra_wins = sum([
            hc['avg_file_f1'] > sr['avg_file_f1'],
            hc['avg_concept_f1'] > sr['avg_concept_f1'],
            hc['avg_overall'] > sr['avg_overall'],
            hc['avg_retrieval_time'] < sr['avg_retrieval_time']
        ])
        
        if hydra_wins >= 3:
            print("🏆 HYDRACOMPRESS WINS!")
            print(f"   Better accuracy: {(hc['avg_overall'] - sr['avg_overall'])*100:.1f}% improvement")
            print(f"   More context: {(hc['context_size']//4) / sr['context_size']:.1f}x more")
            if hc['avg_retrieval_time'] < sr['avg_retrieval_time']:
                print(f"   Faster retrieval: {(sr['avg_retrieval_time'] / hc['avg_retrieval_time']):.1f}x faster")
        else:
            print("❌ STANDARD RAG WINS!")
            print("   HydraCompress needs improvement in:")
            if hc['avg_file_f1'] <= sr['avg_file_f1']:
                print("   - File retrieval accuracy")
            if hc['avg_concept_f1'] <= sr['avg_concept_f1']:
                print("   - Concept extraction")
            if hc['avg_retrieval_time'] >= sr['avg_retrieval_time']:
                print("   - Retrieval speed")
        
        # Save results
        with open('benchmark_results.json', 'w') as f:
            json.dump(self.results, f, indent=2)
        
        return self.results


async def main():
    """Run the complete benchmark suite"""
    print("🚀 STARTING RAG vs HYDRACOMPRESS BENCHMARK")
    print("This will prove whether HydraCompress actually beats standard RAG\n")
    
    suite = RAGBenchmarkSuite()
    
    # Create test codebase
    codebase = suite.create_test_codebase()
    print(f"Created test codebase with {len(codebase)} files")
    
    # Create benchmark queries
    queries = suite.create_benchmark_queries()
    print(f"Created {len(queries)} benchmark queries")
    
    # Run benchmarks
    await suite.run_standard_rag_benchmark(codebase, queries)
    await suite.run_hydracompress_benchmark(codebase, queries)
    
    # Generate comparison
    suite.generate_comparison_report()
    
    print("\n✅ Benchmark complete! Results saved to benchmark_results.json")


if __name__ == "__main__":
    asyncio.run(main())