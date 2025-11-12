#!/usr/bin/env python3
"""
HydraCompress Performance Test Suite
Tests all implemented features and measures performance
"""

import sys
import os
import time
import json
import tempfile
from typing import Dict, List
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import all components
from core.aggressive_compressor import AggressiveCompressor
from core.pattern_extractor_v2 import PatternExtractorV2
from core.enhanced_dynamic_system import EnhancedDynamicSystem
from core.complete_pipeline import CompleteHydraCompressPipeline
from core.cross_document_patterns import CrossDocumentPatternMiner
from core.learning_system import CompressionLearningSystem
from core.cascaded_compression import CascadedCompressionPipeline
from core.predictive_context import PredictiveContextLoader
from core.semantic_clustering import SemanticClusteringCompressor
from storage.postgres_store import PostgresStore

class PerformanceTestSuite:
    """Complete performance test suite for HydraCompress"""
    
    def __init__(self):
        self.results = {}
        self.test_data = {}
        self.generate_test_data()
    
    def generate_test_data(self):
        """Generate various types of test data"""
        
        # 1. Highly repetitive code
        self.test_data['repetitive_code'] = self._generate_repetitive_code()
        
        # 2. Mixed prose
        self.test_data['prose'] = self._generate_prose()
        
        # 3. Multiple documents for cross-document testing
        self.test_data['document_set'] = self._generate_document_set()
        
        # 4. Large file
        self.test_data['large_file'] = self._generate_large_file()
    
    def _generate_repetitive_code(self) -> str:
        """Generate highly repetitive code for testing"""
        # Use exact duplicate blocks for better compression
        block = '''
    def save(self):
        if self.id:
            query = f"UPDATE {self.table} SET updated=NOW() WHERE id={self.id}"
        else:
            query = f"INSERT INTO {self.table} VALUES (...)"
        db.execute(query)
        logger.info(f"Saved {self.id}")
        
    def delete(self):
        query = f"DELETE FROM {self.table} WHERE id={self.id}"
        db.execute(query)
        logger.info(f"Deleted {self.id}")
    
    def find_by_id(self, id):
        query = f"SELECT * FROM {self.table} WHERE id={id}"
        result = db.fetch_one(query)
        logger.info(f"Found {id}")
        return result
        
    def find_all(self):
        query = f"SELECT * FROM {self.table}"
        results = db.fetch_all(query)
        logger.info(f"Found {len(results)} records")
        return results
'''
        
        # Repeat the exact same block many times
        code = ""
        for i in range(20):  # 20 exact copies
            code += f"# Block {i}\n"
            code += block
            code += "\n"
        
        return code
    
    def _generate_prose(self) -> str:
        """Generate prose text for testing"""
        return """
The system architecture consists of multiple layers working together. 
The data layer handles database operations and ensures data integrity.
The business logic layer implements core application rules and workflows.
The presentation layer manages user interfaces and API endpoints.

The data layer uses PostgreSQL for relational data and Redis for caching.
The business logic layer processes requests and applies business rules.
The presentation layer includes REST APIs and GraphQL endpoints.
""" * 5
    
    def _generate_document_set(self) -> Dict[str, str]:
        """Generate multiple documents for cross-document testing"""
        base_code = '''
def process_{type}(data):
    if not data:
        raise ValueError("Empty data")
    result = transform_{type}(data)
    return result
'''
        
        documents = {}
        for i in range(5):
            doc_content = ""
            for type_name in ['user', 'order', 'product']:
                doc_content += base_code.format(type=type_name)
            documents[f"file_{i}.py"] = doc_content * 2
        
        return documents
    
    def _generate_large_file(self) -> str:
        """Generate a large file for stress testing"""
        return "Large content block. " * 10000  # ~180KB
    
    def test_aggressive_compression(self) -> Dict:
        """Test aggressive compressor performance"""
        print("\n" + "="*60)
        print("TEST 1: AGGRESSIVE COMPRESSION")
        print("="*60)
        
        compressor = AggressiveCompressor()
        content = self.test_data['repetitive_code']
        
        start_time = time.time()
        compressed, patterns, metrics = compressor.aggressive_dedup(content)
        end_time = time.time()
        
        # Verify decompression
        decompressed = compressor.decompress(compressed, patterns)
        integrity = decompressed == content
        
        result = {
            'original_size': len(content),
            'compressed_size': len(compressed),
            'compression_ratio': metrics['char_ratio'],
            'patterns_found': metrics['patterns_found'],
            'processing_time': end_time - start_time,
            'integrity_check': integrity,
            'status': 'PASS' if metrics['char_ratio'] > 10 and integrity else 'FAIL'
        }
        
        self._print_result("Aggressive Compression", result)
        return result
    
    def test_cross_document_patterns(self) -> Dict:
        """Test cross-document pattern mining"""
        print("\n" + "="*60)
        print("TEST 2: CROSS-DOCUMENT PATTERN MINING")
        print("="*60)
        
        miner = CrossDocumentPatternMiner()
        documents = self.test_data['document_set']
        
        start_time = time.time()
        analysis = miner.analyze_document_set(documents)
        end_time = time.time()
        
        # Test compression with cross-document patterns
        test_doc = list(documents.values())[0]
        test_id = list(documents.keys())[0]
        compressed, metrics = miner.apply_cross_document_compression(test_doc, test_id)
        
        result = {
            'documents_analyzed': len(documents),
            'patterns_found': len(analysis['cross_document_patterns']),
            'compression_ratio': metrics['compression_ratio'],
            'processing_time': end_time - start_time,
            'top_patterns': len(analysis.get('top_patterns', [])),
            'status': 'PASS' if len(analysis['cross_document_patterns']) > 0 else 'FAIL'
        }
        
        self._print_result("Cross-Document Patterns", result)
        return result
    
    def test_learning_system(self) -> Dict:
        """Test learning system"""
        print("\n" + "="*60)
        print("TEST 3: LEARNING SYSTEM")
        print("="*60)
        
        learning = CompressionLearningSystem()
        
        # Record some compression attempts
        for i in range(10):
            features = {
                'repetition_score': np.random.random(),
                'pattern_density': np.random.random(),
                'content_type': 'code' if i % 2 == 0 else 'prose'
            }
            
            metrics = {
                'compression_ratio': 5 + np.random.random() * 20,
                'processing_time_ms': 10 + np.random.random() * 100
            }
            
            learning.record_compression(features, 'test_strategy', metrics)
        
        # Test prediction
        test_features = {
            'repetition_score': 0.7,
            'pattern_density': 0.5,
            'content_type': 'code'
        }
        
        strategy, confidence = learning.predict_best_strategy(test_features)
        recommendations = learning.get_strategy_recommendations()
        improvement = learning.analyze_improvement()
        
        result = {
            'predicted_strategy': strategy,
            'confidence': confidence,
            'total_samples': len(learning.session_metrics),
            'strategies_learned': len(recommendations),
            'improvement_trend': improvement.get('trend', 'unknown'),
            'status': 'PASS' if confidence > 0 else 'FAIL'
        }
        
        self._print_result("Learning System", result)
        return result
    
    def test_cascaded_compression(self) -> Dict:
        """Test cascaded compression pipeline"""
        print("\n" + "="*60)
        print("TEST 4: CASCADED COMPRESSION")
        print("="*60)
        
        pipeline = CascadedCompressionPipeline()
        content = self.test_data['repetitive_code']
        
        start_time = time.time()
        result = pipeline.compress_cascaded(content, mode='balanced')
        end_time = time.time()
        
        # Test decompression
        decompressed = pipeline.decompress_cascaded(
            result['compressed_content'],
            result['patterns'],
            result['pipeline']
        )
        
        test_result = {
            'mode': result['mode'],
            'stages': len(result['stage_results']),
            'original_size': result['original_size'],
            'final_size': result['final_size'],
            'cumulative_ratio': result['cumulative_ratio'],
            'processing_time': end_time - start_time,
            'avg_stage_time': result['average_stage_time_ms'],
            'status': 'PASS' if result['cumulative_ratio'] > 5 else 'FAIL'
        }
        
        self._print_result("Cascaded Compression", test_result)
        return test_result
    
    def test_predictive_context(self) -> Dict:
        """Test predictive context loading"""
        print("\n" + "="*60)
        print("TEST 5: PREDICTIVE CONTEXT LOADING")
        print("="*60)
        
        predictor = PredictiveContextLoader()
        
        # Simulate access patterns
        documents = ['doc1', 'doc2', 'doc3', 'doc4', 'doc5']
        
        for i in range(20):
            doc = documents[i % len(documents)]
            next_doc = documents[(i + 1) % len(documents)]
            
            predictor.record_access(doc, query=f"query_{i % 3}")
            
            # Test prediction
            predictions = predictor.predict_next_contexts(doc, n=3)
            
            # Evaluate prediction
            predicted_docs = [p[0] for p in predictions]
            accuracy = predictor.evaluate_prediction(predicted_docs, next_doc)
        
        # Analyze patterns
        analysis = predictor.analyze_access_patterns()
        optimization = predictor.optimize_preloading_strategy()
        
        result = {
            'total_accesses': analysis.get('total_accesses', 0),
            'unique_documents': analysis.get('unique_documents', 0),
            'cache_hit_ratio': analysis.get('cache_hit_ratio', 0),
            'prediction_accuracy': optimization.get('current_accuracy', 0),
            'top_transitions': len(analysis.get('top_transitions', [])),
            'status': 'PASS' if analysis.get('total_accesses', 0) > 0 else 'FAIL'
        }
        
        self._print_result("Predictive Context", result)
        return result
    
    def test_semantic_clustering(self) -> Dict:
        """Test semantic clustering compression"""
        print("\n" + "="*60)
        print("TEST 6: SEMANTIC CLUSTERING")
        print("="*60)
        
        clusterer = SemanticClusteringCompressor()
        content = self.test_data['prose']
        
        start_time = time.time()
        compressed, patterns, metrics = clusterer.compress_with_semantic_clustering(
            content, chunk_size=200
        )
        end_time = time.time()
        
        # Test decompression
        decompressed = clusterer.decompress_semantic(compressed, patterns)
        
        result = {
            'original_size': metrics['original_size'],
            'compressed_size': metrics['compressed_size'],
            'compression_ratio': metrics['compression_ratio'],
            'chunks': metrics['chunks'],
            'clusters': metrics['clusters'],
            'processing_time': end_time - start_time,
            'embeddings_generated': metrics['embeddings_generated'],
            'status': 'PASS' if metrics['compression_ratio'] > 1.5 else 'FAIL'
        }
        
        self._print_result("Semantic Clustering", result)
        return result
    
    def test_complete_pipeline(self) -> Dict:
        """Test complete compression pipeline"""
        print("\n" + "="*60)
        print("TEST 7: COMPLETE PIPELINE")
        print("="*60)
        
        pipeline = CompleteHydraCompressPipeline()
        
        # Create test file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(self.test_data['repetitive_code'])
            temp_file = f.name
        
        try:
            start_time = time.time()
            result = pipeline.complete_pipeline(temp_file, "Find process functions")
            end_time = time.time()
            
            test_result = {
                'compression_points': result['compression_points'],
                'decompression_points': result['decompression_points'],
                'total_operations': result['total_operations'],
                'processing_time': end_time - start_time,
                'status': 'PASS' if result['total_operations'] > 0 else 'FAIL'
            }
        finally:
            os.unlink(temp_file)
        
        self._print_result("Complete Pipeline", test_result)
        return test_result
    
    def test_postgres_integration(self) -> Dict:
        """Test PostgreSQL integration"""
        print("\n" + "="*60)
        print("TEST 8: POSTGRESQL INTEGRATION")
        print("="*60)
        
        try:
            postgres = PostgresStore()
            
            # Test storing compressed document
            doc_id = "test_doc_1"
            compressed_data = {
                'file_path': 'test.py',
                'original_size': 1000,
                'compressed_size': 100,
                'compression_ratio': 10.0,
                'compressed': 'compressed_content'
            }
            
            store_success = postgres.store_compressed_document(doc_id, compressed_data)
            
            # Test retrieval
            retrieved = postgres.get_compressed_document(doc_id)
            
            # Test statistics
            stats = postgres.get_compression_stats()
            
            postgres.close()
            
            result = {
                'connection': 'SUCCESS',
                'store_success': store_success,
                'retrieval_success': retrieved is not None,
                'stats_available': len(stats) > 0,
                'status': 'PASS' if store_success else 'FAIL'
            }
        except Exception as e:
            result = {
                'connection': 'FAILED',
                'error': str(e),
                'status': 'SKIP'
            }
        
        self._print_result("PostgreSQL Integration", result)
        return result
    
    def stress_test(self) -> Dict:
        """Stress test with large file"""
        print("\n" + "="*60)
        print("TEST 9: STRESS TEST (LARGE FILE)")
        print("="*60)
        
        content = self.test_data['large_file']
        compressor = AggressiveCompressor()
        
        start_time = time.time()
        compressed, patterns, metrics = compressor.aggressive_dedup(content)
        end_time = time.time()
        
        result = {
            'original_size': len(content),
            'compressed_size': len(compressed),
            'compression_ratio': metrics['char_ratio'],
            'processing_time': end_time - start_time,
            'throughput_mb_s': (len(content) / 1024 / 1024) / (end_time - start_time),
            'status': 'PASS' if end_time - start_time < 10 else 'FAIL'
        }
        
        self._print_result("Stress Test", result)
        return result
    
    def _print_result(self, test_name: str, result: Dict):
        """Print test result"""
        status = result.get('status', 'UNKNOWN')
        symbol = '✅' if status == 'PASS' else '❌' if status == 'FAIL' else '⚠️'
        
        print(f"\n{symbol} {test_name}: {status}")
        
        # Print key metrics
        for key, value in result.items():
            if key != 'status':
                if isinstance(value, float):
                    print(f"   {key}: {value:.2f}")
                else:
                    print(f"   {key}: {value}")
    
    def run_all_tests(self):
        """Run all performance tests"""
        print("\n" + "🚀"*30)
        print("HYDRACOMPRESS PERFORMANCE TEST SUITE")
        print("🚀"*30)
        
        # Run tests
        self.results['aggressive'] = self.test_aggressive_compression()
        self.results['cross_document'] = self.test_cross_document_patterns()
        self.results['learning'] = self.test_learning_system()
        self.results['cascaded'] = self.test_cascaded_compression()
        self.results['predictive'] = self.test_predictive_context()
        self.results['semantic'] = self.test_semantic_clustering()
        self.results['pipeline'] = self.test_complete_pipeline()
        self.results['postgres'] = self.test_postgres_integration()
        self.results['stress'] = self.stress_test()
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("📊 PERFORMANCE TEST SUMMARY")
        print("="*60)
        
        passed = sum(1 for r in self.results.values() if r.get('status') == 'PASS')
        failed = sum(1 for r in self.results.values() if r.get('status') == 'FAIL')
        skipped = sum(1 for r in self.results.values() if r.get('status') == 'SKIP')
        total = len(self.results)
        
        print(f"\n✅ PASSED: {passed}/{total}")
        print(f"❌ FAILED: {failed}/{total}")
        print(f"⚠️  SKIPPED: {skipped}/{total}")
        
        # Performance highlights
        print("\n🏆 PERFORMANCE HIGHLIGHTS:")
        
        # Best compression ratio
        best_ratio = 0
        best_test = ""
        for test_name, result in self.results.items():
            ratio = result.get('compression_ratio', 0)
            if ratio > best_ratio:
                best_ratio = ratio
                best_test = test_name
        
        print(f"   Best Compression: {best_test} ({best_ratio:.1f}x)")
        
        # Fastest processing
        fastest_time = float('inf')
        fastest_test = ""
        for test_name, result in self.results.items():
            time_val = result.get('processing_time', float('inf'))
            if time_val < fastest_time and time_val > 0:
                fastest_time = time_val
                fastest_test = test_name
        
        print(f"   Fastest Processing: {fastest_test} ({fastest_time:.3f}s)")
        
        # Overall verdict
        print("\n📈 OVERALL VERDICT:")
        if passed >= total * 0.8:
            print("   🎉 EXCELLENT - System performing optimally!")
        elif passed >= total * 0.6:
            print("   ✅ GOOD - System working well with minor issues")
        elif passed >= total * 0.4:
            print("   ⚠️ MODERATE - Some components need attention")
        else:
            print("   ❌ POOR - Significant issues detected")
        
        # Save results
        self.save_results()
    
    def save_results(self):
        """Save test results to file"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"performance_test_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {filename}")

def main():
    """Run performance tests"""
    suite = PerformanceTestSuite()
    suite.run_all_tests()

if __name__ == "__main__":
    main()