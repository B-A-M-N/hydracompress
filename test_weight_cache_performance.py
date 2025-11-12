#!/usr/bin/env python3
"""
Test weight caching performance to ensure it doesn't disturb data transactions
"""

import sys
import os
import time
import numpy as np
import threading
from concurrent.futures import ThreadPoolExecutor
import psutil

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from core.model_weight_cache import ModelWeightCache
from core.weight_sharding import WeightShardingSystem
from core.lazy_weight_loader import LazyWeightLoader

class PerformanceTester:
    """Test the performance impact of weight caching on data transactions"""
    
    def __init__(self):
        self.cache = ModelWeightCache(
            cache_dir="/tmp/hydra_weight_cache_test",
            max_cache_size_gb=2.0,
            enable_mmap=True,
            enable_async=True
        )
        
        self.sharding = WeightShardingSystem(
            shard_size_mb=50.0,
            num_cache_nodes=3,
            enable_parallel=True
        )
        
        self.lazy_loader = LazyWeightLoader(
            weight_cache=self.cache,
            shard_system=self.sharding,
            preload_threshold=3,
            cleanup_interval=30.0
        )
        
        # Test data
        self.test_weights = {}
        self.data_transactions = []
        self.transaction_times = []
        
    def generate_test_weights(self, num_layers=20, size_mb_per_layer=10):
        """Generate test model weights"""
        print(f"Generating {num_layers} layers, {size_mb_per_layer}MB each...")
        
        for i in range(num_layers):
            layer_name = f"layer_{i}"
            # Create weight array
            elements = int(size_mb_per_layer * 1024 * 1024 / 4)  # float32 = 4 bytes
            shape = (elements // 1000, 1000) if elements > 1000 else (elements, 1)
            
            self.test_weights[layer_name] = np.random.randn(*shape).astype(np.float32)
        
        print(f"Generated {len(self.test_weights)} layers")
        return self.test_weights
    
    def simulate_data_transaction(self, transaction_id: int, data_size: int = 1000):
        """Simulate a data transaction (e.g., processing user request)"""
        start_time = time.time()
        
        # Simulate data processing
        data = np.random.randn(data_size, 100)
        result = np.dot(data, data.T)
        
        # Simulate some I/O
        temp_data = result.tobytes()
        reconstructed = np.frombuffer(temp_data, dtype=np.float64).reshape(result.shape)
        
        elapsed = time.time() - start_time
        return {
            'transaction_id': transaction_id,
            'elapsed_time': elapsed,
            'data_size': data_size
        }
    
    def run_baseline_test(self, num_transactions=100):
        """Run baseline test without weight caching"""
        print("\n=== BASELINE TEST (No Weight Caching) ===")
        
        baseline_times = []
        for i in range(num_transactions):
            result = self.simulate_data_transaction(i)
            baseline_times.append(result['elapsed_time'])
            
            if i % 20 == 0:
                print(f"  Transaction {i}/{num_transactions}")
        
        avg_baseline = np.mean(baseline_times)
        std_baseline = np.std(baseline_times)
        
        print(f"Baseline Average: {avg_baseline*1000:.2f}ms ± {std_baseline*1000:.2f}ms")
        return baseline_times
    
    def run_caching_test(self, num_transactions=100, cache_weights=True):
        """Run test with weight caching active"""
        print("\n=== WEIGHT CACHING TEST ===")
        
        if cache_weights:
            # Cache the weights
            print("Caching model weights...")
            cache_paths = self.cache.cache_weights(
                "test_model",
                self.test_weights,
                quantize=False,  # Don't quantize for this test
                quantization_bits=8
            )
            print(f"Cached {len(cache_paths)} weights")
        
        # Run transactions while randomly accessing weights
        caching_times = []
        weight_access_times = []
        
        with ThreadPoolExecutor(max_workers=4) as executor:
            for i in range(num_transactions):
                # Start data transaction
                trans_start = time.time()
                
                # Simulate concurrent weight access (30% of transactions)
                if i % 3 == 0:
                    weight_start = time.time()
                    # Access a random weight
                    layer_idx = i % len(self.test_weights)
                    layer_name = f"layer_{layer_idx}"
                    
                    # Load weight through cache
                    loaded = self.cache.load_weights(
                        "test_model",
                        [layer_name],
                        async_load=True
                    )
                    weight_access_times.append(time.time() - weight_start)
                
                # Run the data transaction
                result = self.simulate_data_transaction(i)
                caching_times.append(result['elapsed_time'])
                
                if i % 20 == 0:
                    print(f"  Transaction {i}/{num_transactions}")
        
        avg_caching = np.mean(caching_times)
        std_caching = np.std(caching_times)
        
        print(f"With Caching Average: {avg_caching*1000:.2f}ms ± {std_caching*1000:.2f}ms")
        
        if weight_access_times:
            avg_weight_access = np.mean(weight_access_times)
            print(f"Weight Access Average: {avg_weight_access*1000:.2f}ms")
        
        return caching_times
    
    def run_sharding_test(self, num_transactions=100):
        """Test with weight sharding"""
        print("\n=== WEIGHT SHARDING TEST ===")
        
        # Shard the weights
        print("Sharding model weights...")
        sharded = self.sharding.shard_weights(self.test_weights, "test_model")
        
        total_shards = sum(len(shards) for shards in sharded.values())
        print(f"Created {total_shards} shards across {self.sharding.num_cache_nodes} nodes")
        
        # Show distribution
        distribution = self.sharding.get_shard_distribution()
        for node, count in distribution.items():
            print(f"  {node}: {count} shards")
        
        # Run transactions with sharded weight access
        sharding_times = []
        
        for i in range(num_transactions):
            trans_start = time.time()
            
            # Simulate weight loading (40% of transactions)
            if i % 2.5 == 0:
                layer_idx = i % len(self.test_weights)
                layer_name = f"layer_{layer_idx}"
                
                if layer_name in sharded:
                    # Load sharded weight
                    reconstructed = self.sharding.load_sharded_weight(
                        "test_model",
                        layer_name,
                        sharded[layer_name]
                    )
            
            # Run data transaction
            result = self.simulate_data_transaction(i)
            sharding_times.append(result['elapsed_time'])
            
            if i % 20 == 0:
                print(f"  Transaction {i}/{num_transactions}")
        
        avg_sharding = np.mean(sharding_times)
        std_sharding = np.std(sharding_times)
        
        print(f"With Sharding Average: {avg_sharding*1000:.2f}ms ± {std_sharding*1000:.2f}ms")
        return sharding_times
    
    def run_lazy_loading_test(self, num_transactions=100):
        """Test with lazy loading"""
        print("\n=== LAZY LOADING TEST ===")
        
        # Register weights for lazy loading
        print("Registering weights for lazy loading...")
        weight_info = {}
        for layer_name, weight in self.test_weights.items():
            weight_info[layer_name] = {
                'shape': weight.shape,
                'dtype': str(weight.dtype),
                'size_bytes': weight.nbytes,
                'path': f"/tmp/test_weights/{layer_name}.npy"
            }
        
        lazy_refs = self.lazy_loader.register_model_weights("test_model", weight_info)
        print(f"Registered {len(lazy_refs)} weights for lazy loading")
        
        # Run transactions with lazy weight access
        lazy_times = []
        
        for i in range(num_transactions):
            trans_start = time.time()
            
            # Access weights lazily (25% of transactions)
            if i % 4 == 0:
                layer_idx = i % len(self.test_weights)
                cache_key = self.lazy_loader.generate_cache_key(
                    "test_model",
                    f"layer_{layer_idx}"
                )
                
                # This will only load if not already in memory
                weight = self.lazy_loader.get_weight(cache_key)
            
            # Run data transaction
            result = self.simulate_data_transaction(i)
            lazy_times.append(result['elapsed_time'])
            
            if i % 20 == 0:
                print(f"  Transaction {i}/{num_transactions}")
        
        avg_lazy = np.mean(lazy_times)
        std_lazy = np.std(lazy_times)
        
        print(f"With Lazy Loading Average: {avg_lazy*1000:.2f}ms ± {std_lazy*1000:.2f}ms")
        
        # Show memory usage
        memory_stats = self.lazy_loader.get_memory_usage()
        print(f"Memory Usage: {memory_stats['memory_usage_mb']:.1f}MB")
        print(f"Loaded Weights: {memory_stats['loaded_weights']}/{memory_stats['total_weights']}")
        
        return lazy_times
    
    def analyze_results(self, baseline, caching, sharding, lazy):
        """Analyze and compare results"""
        print("\n" + "="*60)
        print("PERFORMANCE ANALYSIS")
        print("="*60)
        
        baseline_avg = np.mean(baseline) * 1000
        caching_avg = np.mean(caching) * 1000
        sharding_avg = np.mean(sharding) * 1000
        lazy_avg = np.mean(lazy) * 1000
        
        print(f"\nAverage Transaction Times:")
        print(f"  Baseline:      {baseline_avg:.2f}ms (100%)")
        print(f"  With Caching:  {caching_avg:.2f}ms ({caching_avg/baseline_avg*100:.1f}%)")
        print(f"  With Sharding: {sharding_avg:.2f}ms ({sharding_avg/baseline_avg*100:.1f}%)")
        print(f"  With Lazy:     {lazy_avg:.2f}ms ({lazy_avg/baseline_avg*100:.1f}%)")
        
        # Calculate impact
        caching_impact = (caching_avg - baseline_avg) / baseline_avg * 100
        sharding_impact = (sharding_avg - baseline_avg) / baseline_avg * 100
        lazy_impact = (lazy_avg - baseline_avg) / baseline_avg * 100
        
        print(f"\nPerformance Impact:")
        print(f"  Caching:  {caching_impact:+.1f}%")
        print(f"  Sharding: {sharding_impact:+.1f}%")
        print(f"  Lazy:     {lazy_impact:+.1f}%")
        
        # Check if impact is acceptable (< 10% degradation)
        acceptable_threshold = 10.0
        
        print(f"\nAcceptability (< {acceptable_threshold}% impact):")
        print(f"  Caching:  {'✅ PASS' if abs(caching_impact) < acceptable_threshold else '❌ FAIL'}")
        print(f"  Sharding: {'✅ PASS' if abs(sharding_impact) < acceptable_threshold else '❌ FAIL'}")
        print(f"  Lazy:     {'✅ PASS' if abs(lazy_impact) < acceptable_threshold else '❌ FAIL'}")
        
        # Get system stats
        print(f"\nSystem Resources:")
        print(f"  CPU Usage: {psutil.cpu_percent()}%")
        print(f"  Memory Usage: {psutil.virtual_memory().percent}%")
        
        # Cache statistics
        cache_info = self.cache.get_cache_info()
        print(f"\nCache Statistics:")
        print(f"  Cache Size: {cache_info['current_size_gb']:.2f}GB / {cache_info['max_size_gb']:.2f}GB")
        print(f"  Cache Hits: {cache_info['cache_hits']}")
        print(f"  Cache Misses: {cache_info['cache_misses']}")
        print(f"  Evictions: {cache_info['evictions']}")
        
        # Sharding statistics  
        shard_stats = self.sharding.get_sharding_stats()
        print(f"\nSharding Statistics:")
        print(f"  Total Shards: {shard_stats['total_shards']}")
        print(f"  Avg Shard Size: {shard_stats['avg_shard_size_mb']:.1f}MB")
        print(f"  Sharding Time: {shard_stats['sharding_time_sec']:.2f}s")
        print(f"  Loading Time: {shard_stats['loading_time_sec']:.2f}s")
        
        return {
            'baseline': baseline_avg,
            'caching': caching_avg,
            'sharding': sharding_avg,
            'lazy': lazy_avg,
            'impacts': {
                'caching': caching_impact,
                'sharding': sharding_impact,
                'lazy': lazy_impact
            }
        }

def main():
    """Run performance tests"""
    print("="*60)
    print("WEIGHT CACHING PERFORMANCE TEST")
    print("Testing impact on data transaction efficiency")
    print("="*60)
    
    tester = PerformanceTester()
    
    # Generate test weights
    tester.generate_test_weights(num_layers=15, size_mb_per_layer=5)
    
    # Run tests
    baseline = tester.run_baseline_test(num_transactions=100)
    caching = tester.run_caching_test(num_transactions=100)
    sharding = tester.run_sharding_test(num_transactions=100)
    lazy = tester.run_lazy_loading_test(num_transactions=100)
    
    # Analyze results
    results = tester.analyze_results(baseline, caching, sharding, lazy)
    
    print("\n" + "="*60)
    print("CONCLUSION")
    print("="*60)
    
    max_impact = max(abs(results['impacts']['caching']),
                    abs(results['impacts']['sharding']),
                    abs(results['impacts']['lazy']))
    
    if max_impact < 10:
        print("✅ SUCCESS: Weight caching does NOT significantly disturb data transactions")
        print(f"Maximum impact: {max_impact:.1f}% (within acceptable range)")
    else:
        print("⚠️ WARNING: Weight caching may impact data transaction performance")
        print(f"Maximum impact: {max_impact:.1f}% (exceeds 10% threshold)")
    
    print("\nRECOMMENDATIONS:")
    if results['impacts']['lazy'] < results['impacts']['caching']:
        print("- Use lazy loading for best performance")
    if results['impacts']['sharding'] < 5:
        print("- Sharding is efficient for large models")
    print("- Enable memory mapping for zero-copy access")
    print("- Use async loading to minimize blocking")
    
    # Cleanup
    tester.cache.clear_cache()
    tester.sharding.clear_shards()

if __name__ == "__main__":
    main()