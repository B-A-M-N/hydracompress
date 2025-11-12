"""
Lazy Weight Loading System for HydraCompress
Load model weights only when actually needed
"""

import numpy as np
import threading
import weakref
from typing import Dict, Optional, Callable, Any, List, Tuple
from dataclasses import dataclass
from pathlib import Path
import time
import hashlib

@dataclass
class LazyWeight:
    """Lazy-loaded weight reference"""
    layer_name: str
    shape: Tuple[int, ...]
    dtype: str
    loader_func: Callable
    cache_key: str
    last_access: float = 0
    access_count: int = 0
    _data: Optional[np.ndarray] = None
    _weak_ref: Optional[weakref.ref] = None

class LazyWeightLoader:
    """
    Lazy loading system that loads weights only when accessed
    """
    
    def __init__(self,
                 weight_cache,  # ModelWeightCache instance
                 shard_system=None,  # WeightShardingSystem instance
                 preload_threshold: int = 5,
                 cleanup_interval: float = 60.0):
        
        self.weight_cache = weight_cache
        self.shard_system = shard_system
        self.preload_threshold = preload_threshold
        self.cleanup_interval = cleanup_interval
        
        # Lazy weight registry
        self.lazy_weights = {}
        
        # Access tracking for predictive loading
        self.access_sequence = []
        self.access_patterns = {}
        
        # Thread management
        self.cleanup_thread = None
        self.cleanup_lock = threading.RLock()
        self.stop_cleanup = threading.Event()
        
        # Start cleanup thread
        self.start_cleanup_thread()
        
    def register_model_weights(self, 
                              model_name: str,
                              weight_info: Dict[str, Dict]) -> Dict[str, LazyWeight]:
        """
        Register model weights for lazy loading
        
        Args:
            model_name: Name of the model
            weight_info: Dict of layer_name -> {shape, dtype, path}
        
        Returns:
            Dictionary of layer_name -> LazyWeight
        """
        lazy_refs = {}
        
        for layer_name, info in weight_info.items():
            cache_key = self.generate_cache_key(model_name, layer_name)
            
            # Create loader function
            if self.shard_system and info.get('size_bytes', 0) > 100 * 1024 * 1024:
                # Use sharding for large weights
                loader = self.create_sharded_loader(model_name, layer_name, info)
            else:
                # Use cache for smaller weights
                loader = self.create_cached_loader(model_name, layer_name, info)
            
            # Create lazy weight
            lazy_weight = LazyWeight(
                layer_name=layer_name,
                shape=tuple(info['shape']),
                dtype=info['dtype'],
                loader_func=loader,
                cache_key=cache_key
            )
            
            # Register
            self.lazy_weights[cache_key] = lazy_weight
            lazy_refs[layer_name] = lazy_weight
        
        return lazy_refs
    
    def create_cached_loader(self, 
                           model_name: str,
                           layer_name: str,
                           info: Dict) -> Callable:
        """Create loader function using cache"""
        def loader():
            # Try to load from cache first
            weights = self.weight_cache.load_weights(
                model_name,
                [layer_name],
                async_load=False
            )
            
            if layer_name in weights:
                return weights[layer_name]
            
            # Load from disk if not cached
            path = info.get('path')
            if path and Path(path).exists():
                weight = np.load(path, allow_pickle=False)
                
                # Cache for future use
                self.weight_cache.cache_weights(
                    model_name,
                    {layer_name: weight},
                    quantize=info.get('quantize', False)
                )
                
                return weight
            
            # Generate placeholder if no source
            return np.zeros(info['shape'], dtype=np.dtype(info['dtype']))
        
        return loader
    
    def create_sharded_loader(self,
                            model_name: str,
                            layer_name: str,
                            info: Dict) -> Callable:
        """Create loader function using sharding"""
        def loader():
            if not self.shard_system:
                # Fallback to cache
                return self.create_cached_loader(model_name, layer_name, info)()
            
            # Check if already sharded
            shard_id = f"{model_name}_{layer_name}"
            if shard_id in self.shard_system.shard_registry:
                # Load from shards
                shard_infos = [
                    s['info'] for s in self.shard_system.shard_registry.values()
                    if s['model'] == model_name and s['info'].layer_name == layer_name
                ]
                
                if shard_infos:
                    return self.shard_system.load_sharded_weight(
                        model_name,
                        layer_name,
                        shard_infos
                    )
            
            # Load and shard
            path = info.get('path')
            if path and Path(path).exists():
                weight = np.load(path, allow_pickle=False)
                
                # Shard for future use
                shards = self.shard_system.shard_weights(
                    {layer_name: weight},
                    model_name
                )
                
                return weight
            
            # Generate placeholder
            return np.zeros(info['shape'], dtype=np.dtype(info['dtype']))
        
        return loader
    
    def get_weight(self, cache_key: str) -> np.ndarray:
        """
        Get weight data, loading if necessary
        
        Args:
            cache_key: Cache key for the weight
        
        Returns:
            Weight array
        """
        with self.cleanup_lock:
            lazy_weight = self.lazy_weights.get(cache_key)
            if not lazy_weight:
                raise KeyError(f"Weight {cache_key} not registered")
            
            # Track access
            self.track_access(cache_key)
            
            # Check if already loaded
            if lazy_weight._data is not None:
                lazy_weight.last_access = time.time()
                lazy_weight.access_count += 1
                return lazy_weight._data
            
            # Check weak reference
            if lazy_weight._weak_ref:
                data = lazy_weight._weak_ref()
                if data is not None:
                    lazy_weight._data = data
                    lazy_weight.last_access = time.time()
                    lazy_weight.access_count += 1
                    return data
            
            # Load the weight
            data = lazy_weight.loader_func()
            
            # Store with weak reference for automatic cleanup
            lazy_weight._data = data
            lazy_weight._weak_ref = weakref.ref(data)
            lazy_weight.last_access = time.time()
            lazy_weight.access_count += 1
            
            # Predictive preloading
            self.predictive_preload(cache_key)
            
            return data
    
    def track_access(self, cache_key: str):
        """Track access patterns for predictive loading"""
        self.access_sequence.append(cache_key)
        
        # Keep only recent accesses
        if len(self.access_sequence) > 100:
            self.access_sequence = self.access_sequence[-100:]
        
        # Update access patterns
        if len(self.access_sequence) >= 2:
            prev_key = self.access_sequence[-2]
            if prev_key not in self.access_patterns:
                self.access_patterns[prev_key] = {}
            
            if cache_key not in self.access_patterns[prev_key]:
                self.access_patterns[prev_key][cache_key] = 0
            
            self.access_patterns[prev_key][cache_key] += 1
    
    def predictive_preload(self, current_key: str):
        """Predictively preload weights likely to be accessed next"""
        if current_key not in self.access_patterns:
            return
        
        # Find likely next accesses
        next_weights = self.access_patterns[current_key]
        
        # Sort by frequency
        likely_next = sorted(
            next_weights.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Preload top candidates that meet threshold
        for next_key, count in likely_next[:3]:
            if count >= self.preload_threshold:
                # Preload in background
                threading.Thread(
                    target=self.preload_weight,
                    args=(next_key,),
                    daemon=True
                ).start()
    
    def preload_weight(self, cache_key: str):
        """Preload a weight in background"""
        try:
            with self.cleanup_lock:
                lazy_weight = self.lazy_weights.get(cache_key)
                if not lazy_weight or lazy_weight._data is not None:
                    return
                
                # Load but don't force retention
                data = lazy_weight.loader_func()
                lazy_weight._weak_ref = weakref.ref(data)
                
        except Exception:
            pass  # Silent fail for background preloading
    
    def unload_weight(self, cache_key: str):
        """Explicitly unload a weight from memory"""
        with self.cleanup_lock:
            lazy_weight = self.lazy_weights.get(cache_key)
            if lazy_weight:
                lazy_weight._data = None
                lazy_weight._weak_ref = None
    
    def cleanup_unused_weights(self):
        """Clean up weights that haven't been used recently"""
        current_time = time.time()
        cleanup_threshold = 300  # 5 minutes
        
        with self.cleanup_lock:
            for cache_key, lazy_weight in list(self.lazy_weights.items()):
                if lazy_weight._data is not None:
                    time_since_access = current_time - lazy_weight.last_access
                    
                    if time_since_access > cleanup_threshold:
                        # Low access count weights can be unloaded
                        if lazy_weight.access_count < 10:
                            lazy_weight._data = None
                            # Keep weak reference for quick reload
    
    def start_cleanup_thread(self):
        """Start background cleanup thread"""
        def cleanup_loop():
            while not self.stop_cleanup.is_set():
                self.cleanup_unused_weights()
                self.stop_cleanup.wait(self.cleanup_interval)
        
        self.cleanup_thread = threading.Thread(
            target=cleanup_loop,
            daemon=True
        )
        self.cleanup_thread.start()
    
    def generate_cache_key(self, model_name: str, layer_name: str) -> str:
        """Generate cache key for weight"""
        key_string = f"{model_name}_{layer_name}"
        return hashlib.md5(key_string.encode()).hexdigest()[:16]
    
    def get_memory_usage(self) -> Dict:
        """Get current memory usage of loaded weights"""
        with self.cleanup_lock:
            loaded_weights = 0
            total_size = 0
            
            for lazy_weight in self.lazy_weights.values():
                if lazy_weight._data is not None:
                    loaded_weights += 1
                    total_size += lazy_weight._data.nbytes
            
            return {
                'total_weights': len(self.lazy_weights),
                'loaded_weights': loaded_weights,
                'memory_usage_mb': total_size / (1024 * 1024),
                'access_patterns': len(self.access_patterns)
            }
    
    def create_weight_proxy(self, lazy_weight: LazyWeight):
        """
        Create a proxy object that loads weight on access
        """
        class WeightProxy:
            def __init__(self, loader, cache_key):
                self.loader = loader
                self.cache_key = cache_key
                self._data = None
            
            def __array__(self):
                """NumPy array interface"""
                if self._data is None:
                    self._data = self.loader.get_weight(self.cache_key)
                return self._data
            
            def __getattr__(self, name):
                """Delegate to actual array"""
                if self._data is None:
                    self._data = self.loader.get_weight(self.cache_key)
                return getattr(self._data, name)
            
            @property
            def shape(self):
                return lazy_weight.shape
            
            @property
            def dtype(self):
                return np.dtype(lazy_weight.dtype)
        
        return WeightProxy(self, lazy_weight.cache_key)
    
    def optimize_access_patterns(self):
        """Optimize based on observed access patterns"""
        with self.cleanup_lock:
            # Find frequently accessed together
            coaccessed = {}
            
            for i in range(len(self.access_sequence) - 1):
                key1 = self.access_sequence[i]
                key2 = self.access_sequence[i + 1]
                
                pair = tuple(sorted([key1, key2]))
                if pair not in coaccessed:
                    coaccessed[pair] = 0
                coaccessed[pair] += 1
            
            # Group weights that are frequently accessed together
            groups = []
            for (key1, key2), count in coaccessed.items():
                if count >= self.preload_threshold:
                    # Find or create group
                    added = False
                    for group in groups:
                        if key1 in group or key2 in group:
                            group.add(key1)
                            group.add(key2)
                            added = True
                            break
                    
                    if not added:
                        groups.append({key1, key2})
            
            return groups
    
    def __del__(self):
        """Cleanup on deletion"""
        self.stop_cleanup.set()
        if self.cleanup_thread:
            self.cleanup_thread.join(timeout=1)