"""
Weight Sharding System for Distributed Caching
Efficiently shard model weights across multiple cache nodes
"""

import numpy as np
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

@dataclass
class ShardInfo:
    """Information about a weight shard"""
    shard_id: str
    layer_name: str
    shard_index: int
    total_shards: int
    shape: Tuple[int, ...]
    start_idx: int
    end_idx: int
    cache_node: Optional[str] = None
    size_bytes: int = 0

class WeightShardingSystem:
    """
    Shard large model weights for efficient distributed caching
    """
    
    def __init__(self,
                 shard_size_mb: float = 100.0,
                 num_cache_nodes: int = 1,
                 enable_parallel: bool = True):
        
        self.shard_size_bytes = int(shard_size_mb * 1024 * 1024)
        self.num_cache_nodes = num_cache_nodes
        self.enable_parallel = enable_parallel
        
        # Shard registry
        self.shard_registry = {}
        
        # Cache nodes (could be different machines/processes)
        self.cache_nodes = [f"node_{i}" for i in range(num_cache_nodes)]
        
        # Thread pool for parallel operations
        self.executor = ThreadPoolExecutor(max_workers=4) if enable_parallel else None
        
        # Lock for thread safety
        self.shard_lock = threading.RLock()
        
        # Statistics
        self.stats = {
            'total_shards': 0,
            'total_size': 0,
            'sharding_time': 0,
            'loading_time': 0
        }
    
    def shard_weights(self, 
                     weights: Dict[str, np.ndarray],
                     model_name: str) -> Dict[str, List[ShardInfo]]:
        """
        Shard model weights into smaller chunks
        
        Args:
            weights: Dictionary of layer_name -> weight array
            model_name: Name of the model
        
        Returns:
            Dictionary of layer_name -> list of ShardInfo
        """
        start_time = time.time()
        sharded_weights = {}
        
        for layer_name, weight in weights.items():
            # Calculate number of shards needed
            weight_size = weight.nbytes
            num_shards = max(1, (weight_size + self.shard_size_bytes - 1) // self.shard_size_bytes)
            
            if num_shards == 1:
                # No sharding needed
                shard_info = self.create_single_shard(model_name, layer_name, weight)
                sharded_weights[layer_name] = [shard_info]
            else:
                # Shard the weight
                shards = self.create_shards(model_name, layer_name, weight, num_shards)
                sharded_weights[layer_name] = shards
            
            with self.shard_lock:
                self.stats['total_shards'] += num_shards
                self.stats['total_size'] += weight_size
        
        self.stats['sharding_time'] = time.time() - start_time
        return sharded_weights
    
    def create_single_shard(self,
                           model_name: str,
                           layer_name: str,
                           weight: np.ndarray) -> ShardInfo:
        """Create a single shard for small weights"""
        shard_id = self.generate_shard_id(model_name, layer_name, 0)
        
        shard_info = ShardInfo(
            shard_id=shard_id,
            layer_name=layer_name,
            shard_index=0,
            total_shards=1,
            shape=weight.shape,
            start_idx=0,
            end_idx=weight.shape[0] if weight.ndim > 0 else 1,
            cache_node=self.assign_cache_node(shard_id),
            size_bytes=weight.nbytes
        )
        
        # Register shard
        with self.shard_lock:
            self.shard_registry[shard_id] = {
                'info': shard_info,
                'data': weight,
                'model': model_name
            }
        
        return shard_info
    
    def create_shards(self,
                     model_name: str,
                     layer_name: str,
                     weight: np.ndarray,
                     num_shards: int) -> List[ShardInfo]:
        """Create multiple shards for large weights"""
        shards = []
        
        # Determine sharding dimension (shard along first dimension)
        if weight.ndim == 0:
            # Scalar - can't shard
            return [self.create_single_shard(model_name, layer_name, weight)]
        
        shard_dim_size = weight.shape[0]
        base_shard_size = shard_dim_size // num_shards
        remainder = shard_dim_size % num_shards
        
        current_idx = 0
        
        for i in range(num_shards):
            # Calculate shard size (distribute remainder)
            shard_size = base_shard_size + (1 if i < remainder else 0)
            
            # Extract shard
            end_idx = current_idx + shard_size
            weight_shard = weight[current_idx:end_idx]
            
            # Create shard info
            shard_id = self.generate_shard_id(model_name, layer_name, i)
            
            shard_info = ShardInfo(
                shard_id=shard_id,
                layer_name=layer_name,
                shard_index=i,
                total_shards=num_shards,
                shape=weight_shard.shape,
                start_idx=current_idx,
                end_idx=end_idx,
                cache_node=self.assign_cache_node(shard_id),
                size_bytes=weight_shard.nbytes
            )
            
            # Register shard
            with self.shard_lock:
                self.shard_registry[shard_id] = {
                    'info': shard_info,
                    'data': weight_shard,
                    'model': model_name
                }
            
            shards.append(shard_info)
            current_idx = end_idx
        
        return shards
    
    def load_sharded_weight(self,
                           model_name: str,
                           layer_name: str,
                           shard_infos: List[ShardInfo]) -> np.ndarray:
        """
        Load and reconstruct weight from shards
        
        Args:
            model_name: Name of the model
            layer_name: Name of the layer
            shard_infos: List of shard information
        
        Returns:
            Reconstructed weight array
        """
        start_time = time.time()
        
        if len(shard_infos) == 1:
            # Single shard - load directly
            shard_data = self.load_single_shard(shard_infos[0].shard_id)
            self.stats['loading_time'] = time.time() - start_time
            return shard_data
        
        # Multiple shards - load in parallel if enabled
        if self.enable_parallel and self.executor:
            weight = self.load_shards_parallel(shard_infos)
        else:
            weight = self.load_shards_sequential(shard_infos)
        
        self.stats['loading_time'] = time.time() - start_time
        return weight
    
    def load_single_shard(self, shard_id: str) -> np.ndarray:
        """Load a single shard from cache"""
        with self.shard_lock:
            shard_entry = self.shard_registry.get(shard_id)
            if not shard_entry:
                raise KeyError(f"Shard {shard_id} not found")
            
            return shard_entry['data'].copy()
    
    def load_shards_sequential(self, shard_infos: List[ShardInfo]) -> np.ndarray:
        """Load shards sequentially and reconstruct"""
        # Sort shards by index
        sorted_shards = sorted(shard_infos, key=lambda s: s.shard_index)
        
        # Load all shards
        shard_data = []
        for shard_info in sorted_shards:
            data = self.load_single_shard(shard_info.shard_id)
            shard_data.append(data)
        
        # Concatenate along first dimension
        reconstructed = np.concatenate(shard_data, axis=0)
        
        return reconstructed
    
    def load_shards_parallel(self, shard_infos: List[ShardInfo]) -> np.ndarray:
        """Load shards in parallel and reconstruct"""
        # Sort shards by index
        sorted_shards = sorted(shard_infos, key=lambda s: s.shard_index)
        
        # Submit load tasks
        futures = {}
        for shard_info in sorted_shards:
            future = self.executor.submit(self.load_single_shard, shard_info.shard_id)
            futures[shard_info.shard_index] = future
        
        # Collect results in order
        shard_data = []
        for i in range(len(sorted_shards)):
            data = futures[i].result()
            shard_data.append(data)
        
        # Concatenate along first dimension
        reconstructed = np.concatenate(shard_data, axis=0)
        
        return reconstructed
    
    def generate_shard_id(self, 
                         model_name: str,
                         layer_name: str,
                         shard_index: int) -> str:
        """Generate unique shard identifier"""
        id_string = f"{model_name}_{layer_name}_shard{shard_index}"
        return hashlib.md5(id_string.encode()).hexdigest()[:16]
    
    def assign_cache_node(self, shard_id: str) -> str:
        """Assign shard to a cache node using consistent hashing"""
        if self.num_cache_nodes == 1:
            return self.cache_nodes[0]
        
        # Simple consistent hashing
        hash_value = int(hashlib.md5(shard_id.encode()).hexdigest()[:8], 16)
        node_index = hash_value % self.num_cache_nodes
        
        return self.cache_nodes[node_index]
    
    def get_shard_distribution(self) -> Dict[str, int]:
        """Get distribution of shards across cache nodes"""
        distribution = {node: 0 for node in self.cache_nodes}
        
        with self.shard_lock:
            for shard_entry in self.shard_registry.values():
                node = shard_entry['info'].cache_node
                if node:
                    distribution[node] += 1
        
        return distribution
    
    def optimize_shard_placement(self, access_patterns: Dict[str, int]):
        """
        Optimize shard placement based on access patterns
        
        Args:
            access_patterns: Dictionary of shard_id -> access_count
        """
        # Sort shards by access frequency
        hot_shards = sorted(
            access_patterns.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Rebalance hot shards across nodes
        for i, (shard_id, access_count) in enumerate(hot_shards[:10]):  # Top 10 hot shards
            # Assign to different nodes in round-robin fashion
            preferred_node = self.cache_nodes[i % self.num_cache_nodes]
            
            with self.shard_lock:
                if shard_id in self.shard_registry:
                    self.shard_registry[shard_id]['info'].cache_node = preferred_node
    
    def prefetch_shards(self, 
                       shard_ids: List[str],
                       priority: str = "normal") -> None:
        """
        Prefetch shards into cache
        
        Args:
            shard_ids: List of shard IDs to prefetch
            priority: Priority level ("high", "normal", "low")
        """
        if not self.enable_parallel or not self.executor:
            return
        
        # Submit prefetch tasks based on priority
        for shard_id in shard_ids:
            if priority == "high":
                # Load immediately
                self.executor.submit(self.load_single_shard, shard_id)
            elif priority == "normal":
                # Load with small delay
                self.executor.submit(self._delayed_load, shard_id, 0.1)
            else:
                # Load with larger delay
                self.executor.submit(self._delayed_load, shard_id, 1.0)
    
    def _delayed_load(self, shard_id: str, delay: float):
        """Load shard after delay"""
        time.sleep(delay)
        return self.load_single_shard(shard_id)
    
    def get_sharding_stats(self) -> Dict:
        """Get statistics about sharding"""
        with self.shard_lock:
            return {
                'total_shards': self.stats['total_shards'],
                'total_size_mb': self.stats['total_size'] / (1024 * 1024),
                'avg_shard_size_mb': (self.stats['total_size'] / self.stats['total_shards'] / (1024 * 1024)) 
                                    if self.stats['total_shards'] > 0 else 0,
                'sharding_time_sec': self.stats['sharding_time'],
                'loading_time_sec': self.stats['loading_time'],
                'num_cache_nodes': self.num_cache_nodes,
                'shard_distribution': self.get_shard_distribution()
            }
    
    def clear_shards(self):
        """Clear all shards from registry"""
        with self.shard_lock:
            self.shard_registry.clear()
            self.stats = {
                'total_shards': 0,
                'total_size': 0,
                'sharding_time': 0,
                'loading_time': 0
            }
    
    def __del__(self):
        """Cleanup on deletion"""
        if self.executor:
            self.executor.shutdown(wait=False)