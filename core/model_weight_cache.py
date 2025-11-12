import re
"""
Model Weight Caching System for HydraCompress
Efficiently cache model weights without disrupting data transactions
"""

import os
import mmap
import pickle
import hashlib
import numpy as np
from typing import Dict, Optional, Any, Tuple, List
from dataclasses import dataclass
from pathlib import Path
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import json

@dataclass
class WeightMetadata:
    """Metadata for cached weights"""
    model_name: str
    layer_name: str
    shape: Tuple[int, ...]
    dtype: str
    size_bytes: int
    cache_path: str
    last_access: float
    access_count: int
    compression_type: Optional[str] = None
    quantization_bits: Optional[int] = None

class ModelWeightCache:
    """
    Efficient model weight caching system that doesn't disrupt data flow
    """
    
    def __init__(self, 
                 cache_dir: str = "/tmp/hydra_weight_cache",
                 max_cache_size_gb: float = 10.0,
                 enable_mmap: bool = True,
                 enable_async: bool = True):
        
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.max_cache_size = max_cache_size_gb * 1024 * 1024 * 1024  # Convert to bytes
        self.enable_mmap = enable_mmap
        self.enable_async = enable_async
        
        # Memory-mapped files for zero-copy access
        self.mmap_cache = {}
        
        # Weight metadata
        self.weight_metadata = {}
        
        # Cache statistics
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'current_size': 0
        }
        
        # Thread pool for async operations
        self.executor = ThreadPoolExecutor(max_workers=4) if enable_async else None
        
        # Lock for thread safety
        self.cache_lock = threading.RLock()
        
        # Load existing cache metadata
        self.load_cache_metadata()
    
    def cache_weights(self, 
                     model_name: str,
                     weights: Dict[str, np.ndarray],
                     quantize: bool = False,
                     quantization_bits: int = 8) -> Dict[str, str]:
        """
        Cache model weights efficiently
        
        Args:
            model_name: Name of the model
            weights: Dictionary of layer_name -> weight array
            quantize: Whether to quantize weights for smaller cache
            quantization_bits: Bits for quantization (8 or 16)
        
        Returns:
            Dictionary of layer_name -> cache_path
        """
        cache_paths = {}
        
        for layer_name, weight_array in weights.items():
            # Generate cache key
            cache_key = self.generate_cache_key(model_name, layer_name, weight_array)
            
            # Check if already cached
            if cache_key in self.weight_metadata:
                cache_paths[layer_name] = self.weight_metadata[cache_key].cache_path
                self.update_access_stats(cache_key)
                continue
            
            # Process weight for caching
            if quantize:
                processed_weight, metadata = self.quantize_weight(
                    weight_array, 
                    quantization_bits
                )
            else:
                processed_weight = weight_array
                metadata = {}
            
            # Save to cache
            cache_path = self.save_weight_to_cache(
                cache_key,
                model_name,
                layer_name,
                processed_weight,
                metadata
            )
            
            cache_paths[layer_name] = cache_path
        
        # Check cache size and evict if necessary
        if self.cache_stats['current_size'] > self.max_cache_size:
            self.evict_least_used()
        
        return cache_paths
    
    def load_weights(self, 
                    model_name: str,
                    layer_names: Optional[List[str]] = None,
                    async_load: bool = None) -> Dict[str, np.ndarray]:
        """
        Load weights from cache
        
        Args:
            model_name: Name of the model
            layer_names: Specific layers to load (None = all)
            async_load: Whether to load asynchronously
        
        Returns:
            Dictionary of layer_name -> weight array
        """
        if async_load is None:
            async_load = self.enable_async
        
        weights = {}
        
        # Find relevant cache entries
        relevant_keys = [
            key for key, meta in self.weight_metadata.items()
            if meta.model_name == model_name and
            (layer_names is None or meta.layer_name in layer_names)
        ]
        
        if async_load and self.executor:
            # Load weights asynchronously
            futures = {}
            for cache_key in relevant_keys:
                future = self.executor.submit(self.load_single_weight, cache_key)
                futures[cache_key] = future
            
            # Collect results
            for cache_key, future in futures.items():
                meta = self.weight_metadata[cache_key]
                weights[meta.layer_name] = future.result()
        else:
            # Load weights synchronously
            for cache_key in relevant_keys:
                meta = self.weight_metadata[cache_key]
                weights[meta.layer_name] = self.load_single_weight(cache_key)
        
        return weights
    
    def load_single_weight(self, cache_key: str) -> np.ndarray:
        """Load a single weight from cache"""
        with self.cache_lock:
            meta = self.weight_metadata.get(cache_key)
            if not meta:
                raise KeyError(f"Weight {cache_key} not found in cache")
            
            # Update access statistics
            self.update_access_stats(cache_key)
            
            # Check if we have memory-mapped version
            if self.enable_mmap and cache_key in self.mmap_cache:
                return self.mmap_cache[cache_key]
            
            # Load from disk
            cache_path = Path(meta.cache_path)
            
            if self.enable_mmap:
                # Use memory mapping for efficient access
                weight = self.load_mmap_weight(cache_path, meta)
                self.mmap_cache[cache_key] = weight
            else:
                # Regular numpy load
                weight = np.load(cache_path, allow_pickle=True)
                
                # Dequantize if necessary
                if meta.quantization_bits:
                    weight = self.dequantize_weight(
                        weight,
                        cache_path.with_suffix('.meta')
                    )
            
            self.cache_stats['hits'] += 1
            return weight
    
    def load_mmap_weight(self, cache_path: Path, meta: WeightMetadata) -> np.ndarray:
        """Load weight using memory mapping for zero-copy access"""
        # For .npy files, use numpy's memory map directly
        try:
            # Try numpy's memmap for .npy files
            weight = np.load(cache_path, mmap_mode='r')
            return weight
        except:
            # Fallback to regular loading if mmap fails
            return np.load(cache_path, allow_pickle=True)
    
    def quantize_weight(self, 
                       weight: np.ndarray,
                       bits: int = 8) -> Tuple[np.ndarray, Dict]:
        """
        Quantize weights to reduce cache size
        
        Args:
            weight: Weight array to quantize
            bits: Number of bits (8 or 16)
        
        Returns:
            Quantized weight and metadata for dequantization
        """
        # Calculate scale and zero point
        min_val = weight.min()
        max_val = weight.max()
        
        if bits == 8:
            dtype = np.uint8
            qmax = 255
        elif bits == 16:
            dtype = np.uint16
            qmax = 65535
        else:
            raise ValueError(f"Unsupported quantization bits: {bits}")
        
        # Calculate quantization parameters
        scale = (max_val - min_val) / qmax if max_val != min_val else 1.0
        zero_point = -min_val / scale if scale != 0 else 0
        
        # Quantize
        quantized = np.round(weight / scale + zero_point).astype(dtype)
        
        metadata = {
            'scale': float(scale),
            'zero_point': float(zero_point),
            'min_val': float(min_val),
            'max_val': float(max_val),
            'original_dtype': str(weight.dtype),
            'bits': bits
        }
        
        return quantized, metadata
    
    def dequantize_weight(self, 
                         quantized: np.ndarray,
                         metadata_path: Path) -> np.ndarray:
        """Dequantize weight back to original precision"""
        # Load metadata
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        # Dequantize
        scale = metadata['scale']
        zero_point = metadata['zero_point']
        original_dtype = np.dtype(metadata['original_dtype'])
        
        dequantized = (quantized.astype(np.float32) - zero_point) * scale
        
        return dequantized.astype(original_dtype)
    
    def save_weight_to_cache(self,
                            cache_key: str,
                            model_name: str,
                            layer_name: str,
                            weight: np.ndarray,
                            metadata: Dict) -> str:
        """Save weight to cache directory"""
        # Create cache file path
        cache_filename = f"{cache_key}.npy"
        cache_path = self.cache_dir / cache_filename
        
        # Save weight
        np.save(cache_path, weight, allow_pickle=False)
        
        # Save metadata if exists
        if metadata:
            meta_path = cache_path.with_suffix('.meta')
            with open(meta_path, 'w') as f:
                json.dump(metadata, f)
        
        # Create weight metadata entry
        weight_meta = WeightMetadata(
            model_name=model_name,
            layer_name=layer_name,
            shape=weight.shape,
            dtype=str(weight.dtype),
            size_bytes=weight.nbytes,
            cache_path=str(cache_path),
            last_access=time.time(),
            access_count=1,
            quantization_bits=metadata.get('bits') if metadata else None
        )
        
        with self.cache_lock:
            self.weight_metadata[cache_key] = weight_meta
            self.cache_stats['current_size'] += weight.nbytes
        
        # Save metadata
        self.save_cache_metadata()
        
        return str(cache_path)
    
    def generate_cache_key(self, 
                          model_name: str,
                          layer_name: str,
                          weight: np.ndarray) -> str:
        """Generate unique cache key for weight"""
        # Include shape and dtype in key for safety
        key_string = f"{model_name}_{layer_name}_{weight.shape}_{weight.dtype}"
        
        # Add content hash for uniqueness (first 1000 elements)
        sample = weight.flatten()[:1000].tobytes()
        content_hash = hashlib.md5(sample).hexdigest()[:8]
        
        return f"{key_string}_{content_hash}"
    
    def update_access_stats(self, cache_key: str):
        """Update access statistics for cache entry"""
        with self.cache_lock:
            if cache_key in self.weight_metadata:
                self.weight_metadata[cache_key].last_access = time.time()
                self.weight_metadata[cache_key].access_count += 1
    
    def evict_least_used(self):
        """Evict least recently used weights when cache is full"""
        with self.cache_lock:
            # Sort by last access time
            sorted_weights = sorted(
                self.weight_metadata.items(),
                key=lambda x: (x[1].last_access, -x[1].access_count)
            )
            
            # Evict until we're under the limit
            while self.cache_stats['current_size'] > self.max_cache_size * 0.9:
                if not sorted_weights:
                    break
                
                cache_key, meta = sorted_weights.pop(0)
                
                # Remove from cache
                cache_path = Path(meta.cache_path)
                if cache_path.exists():
                    cache_path.unlink()
                
                # Remove metadata file if exists
                meta_path = cache_path.with_suffix('.meta')
                if meta_path.exists():
                    meta_path.unlink()
                
                # Remove from memory map cache
                if cache_key in self.mmap_cache:
                    del self.mmap_cache[cache_key]
                
                # Update statistics
                self.cache_stats['current_size'] -= meta.size_bytes
                self.cache_stats['evictions'] += 1
                
                # Remove from metadata
                del self.weight_metadata[cache_key]
            
            self.save_cache_metadata()
    
    def save_cache_metadata(self):
        """Save cache metadata to disk"""
        metadata_path = self.cache_dir / "cache_metadata.json"
        
        # Convert metadata to serializable format
        serializable_meta = {}
        for key, meta in self.weight_metadata.items():
            serializable_meta[key] = {
                'model_name': meta.model_name,
                'layer_name': meta.layer_name,
                'shape': list(meta.shape),
                'dtype': meta.dtype,
                'size_bytes': meta.size_bytes,
                'cache_path': meta.cache_path,
                'last_access': meta.last_access,
                'access_count': meta.access_count,
                'quantization_bits': meta.quantization_bits
            }
        
        with open(metadata_path, 'w') as f:
            json.dump({
                'metadata': serializable_meta,
                'stats': self.cache_stats
            }, f)
    
    def load_cache_metadata(self):
        """Load cache metadata from disk"""
        metadata_path = self.cache_dir / "cache_metadata.json"
        
        if not metadata_path.exists():
            return
        
        try:
            with open(metadata_path, 'r') as f:
                data = json.load(f)
            
            # Reconstruct metadata
            for key, meta_dict in data.get('metadata', {}).items():
                self.weight_metadata[key] = WeightMetadata(
                    model_name=meta_dict['model_name'],
                    layer_name=meta_dict['layer_name'],
                    shape=tuple(meta_dict['shape']),
                    dtype=meta_dict['dtype'],
                    size_bytes=meta_dict['size_bytes'],
                    cache_path=meta_dict['cache_path'],
                    last_access=meta_dict['last_access'],
                    access_count=meta_dict['access_count'],
                    quantization_bits=meta_dict.get('quantization_bits')
                )
            
            # Load statistics
            self.cache_stats.update(data.get('stats', {}))
            
        except Exception as e:
            print(f"Warning: Could not load cache metadata: {e}")
    
    def get_cache_info(self) -> Dict:
        """Get information about cache status"""
        with self.cache_lock:
            return {
                'cache_dir': str(self.cache_dir),
                'max_size_gb': self.max_cache_size / (1024**3),
                'current_size_gb': self.cache_stats['current_size'] / (1024**3),
                'usage_percent': (self.cache_stats['current_size'] / self.max_cache_size) * 100,
                'num_weights': len(self.weight_metadata),
                'cache_hits': self.cache_stats['hits'],
                'cache_misses': self.cache_stats['misses'],
                'evictions': self.cache_stats['evictions'],
                'mmap_enabled': self.enable_mmap,
                'async_enabled': self.enable_async
            }
    
    def clear_cache(self):
        """Clear all cached weights"""
        with self.cache_lock:
            # Remove all cache files
            for meta in self.weight_metadata.values():
                cache_path = Path(meta.cache_path)
                if cache_path.exists():
                    cache_path.unlink()
                
                meta_path = cache_path.with_suffix('.meta')
                if meta_path.exists():
                    meta_path.unlink()
            
            # Clear memory
            self.weight_metadata.clear()
            self.mmap_cache.clear()
            
            # Reset statistics
            self.cache_stats = {
                'hits': 0,
                'misses': 0,
                'evictions': 0,
                'current_size': 0
            }
            
            self.save_cache_metadata()
    
    def __del__(self):
        """Cleanup on deletion"""
        # Close thread pool
        if self.executor:
            self.executor.shutdown(wait=False)
        
        # Close memory maps
        for weight in self.mmap_cache.values():
            if hasattr(weight, 'mmap'):
                weight.mmap.close()