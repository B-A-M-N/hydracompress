#!/usr/bin/env python3
"""
Content-Hash Based Caching for HydraCompress
Cache by content hash for permanent caching of unchanged files
"""

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Dict, Optional, Tuple, Any
from dataclasses import dataclass, asdict
import pickle
import gzip


@dataclass
class CacheEntry:
    """Cache entry with metadata"""
    content_hash: str
    compressed_content: str
    original_size: int
    compressed_size: int
    compression_ratio: float
    task_type: str
    preservation_ratio: float
    timestamp: float
    hit_count: int = 0
    last_accessed: float = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CacheEntry':
        """Create from dictionary"""
        return cls(**data)


class ContentHashCache:
    """
    Content-based caching system
    Files are cached by their content hash, not file path
    This provides permanent caching for unchanged content
    """
    
    def __init__(self, 
                 cache_dir: str = ".hydra_cache",
                 max_cache_size_mb: int = 500,
                 enable_compression: bool = True):
        """
        Initialize content-hash cache
        
        Args:
            cache_dir: Directory to store cache files
            max_cache_size_mb: Maximum cache size in MB
            enable_compression: Whether to compress cache entries
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.max_cache_size = max_cache_size_mb * 1024 * 1024  # Convert to bytes
        self.enable_compression = enable_compression
        
        # Cache index file
        self.index_file = self.cache_dir / "cache_index.json"
        self.cache_index = self.load_index()
        
        # Statistics
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'savings_bytes': 0,
            'savings_time': 0.0
        }
    
    def compute_content_hash(self, content: str) -> str:
        """
        Compute SHA-256 hash of content
        
        Args:
            content: File content to hash
            
        Returns:
            Hex digest of content hash
        """
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    
    def get_cache_key(self, 
                      content_hash: str, 
                      task_type: str,
                      preservation_ratio: float) -> str:
        """
        Generate cache key from content hash and parameters
        
        Different task types and preservation ratios get different cache entries
        """
        # Include task type and ratio in key for different compressions
        key_parts = [
            content_hash[:16],  # Use first 16 chars of hash
            task_type,
            f"p{int(preservation_ratio * 100)}"  # e.g., p37 for 37%
        ]
        return "_".join(key_parts)
    
    def get(self, 
            content: str,
            task_type: str = "generate",
            preservation_ratio: float = 0.37) -> Optional[Dict]:
        """
        Get compressed content from cache
        
        Args:
            content: Original file content
            task_type: Type of task
            preservation_ratio: Preservation ratio used
            
        Returns:
            Cached compression result or None
        """
        content_hash = self.compute_content_hash(content)
        cache_key = self.get_cache_key(content_hash, task_type, preservation_ratio)
        
        if cache_key in self.cache_index:
            # Load cache entry
            entry_file = self.cache_dir / f"{cache_key}.cache"
            
            try:
                if entry_file.exists():
                    # Load cached data
                    if self.enable_compression:
                        with gzip.open(entry_file, 'rb') as f:
                            entry_data = pickle.load(f)
                    else:
                        with open(entry_file, 'rb') as f:
                            entry_data = pickle.load(f)
                    
                    entry = CacheEntry.from_dict(entry_data)
                    
                    # Update statistics
                    entry.hit_count += 1
                    entry.last_accessed = time.time()
                    self.stats['hits'] += 1
                    self.stats['savings_bytes'] += entry.original_size
                    
                    # Update index
                    self.cache_index[cache_key] = entry.to_dict()
                    
                    return {
                        'compressed': entry.compressed_content,
                        'original_size': entry.original_size,
                        'compressed_size': entry.compressed_size,
                        'compression_ratio': entry.compression_ratio,
                        'cache_hit': True
                    }
            except Exception as e:
                # Cache entry corrupted, remove it
                print(f"Cache entry corrupted: {e}")
                del self.cache_index[cache_key]
                if entry_file.exists():
                    entry_file.unlink()
        
        self.stats['misses'] += 1
        return None
    
    def put(self,
            content: str,
            compressed: str,
            task_type: str = "generate",
            preservation_ratio: float = 0.37,
            compression_ratio: float = 1.0) -> bool:
        """
        Store compressed content in cache
        
        Args:
            content: Original content
            compressed: Compressed content
            task_type: Type of task
            preservation_ratio: Preservation ratio used
            compression_ratio: Achieved compression ratio
            
        Returns:
            True if cached successfully
        """
        content_hash = self.compute_content_hash(content)
        cache_key = self.get_cache_key(content_hash, task_type, preservation_ratio)
        
        # Create cache entry
        entry = CacheEntry(
            content_hash=content_hash,
            compressed_content=compressed,
            original_size=len(content),
            compressed_size=len(compressed),
            compression_ratio=compression_ratio,
            task_type=task_type,
            preservation_ratio=preservation_ratio,
            timestamp=time.time(),
            last_accessed=time.time()
        )
        
        # Check cache size and evict if needed
        self.evict_if_needed(entry.compressed_size)
        
        # Save to file
        entry_file = self.cache_dir / f"{cache_key}.cache"
        
        try:
            if self.enable_compression:
                with gzip.open(entry_file, 'wb') as f:
                    pickle.dump(entry.to_dict(), f)
            else:
                with open(entry_file, 'wb') as f:
                    pickle.dump(entry.to_dict(), f)
            
            # Update index
            self.cache_index[cache_key] = entry.to_dict()
            self.save_index()
            
            return True
            
        except Exception as e:
            print(f"Failed to cache: {e}")
            return False
    
    def evict_if_needed(self, new_entry_size: int):
        """
        Evict old entries if cache is too large
        
        Uses LRU (Least Recently Used) eviction policy
        """
        current_size = self.get_cache_size()
        
        if current_size + new_entry_size > self.max_cache_size:
            # Sort by last accessed time (LRU)
            sorted_entries = sorted(
                self.cache_index.items(),
                key=lambda x: x[1].get('last_accessed', x[1]['timestamp'])
            )
            
            # Evict until we have space
            while current_size + new_entry_size > self.max_cache_size and sorted_entries:
                cache_key, entry_data = sorted_entries.pop(0)
                
                # Delete file
                entry_file = self.cache_dir / f"{cache_key}.cache"
                if entry_file.exists():
                    entry_file.unlink()
                
                # Remove from index
                if cache_key in self.cache_index:
                    current_size -= entry_data['compressed_size']
                    del self.cache_index[cache_key]
                    self.stats['evictions'] += 1
    
    def get_cache_size(self) -> int:
        """Get total size of cache in bytes"""
        total_size = 0
        for entry in self.cache_index.values():
            total_size += entry.get('compressed_size', 0)
        return total_size
    
    def load_index(self) -> Dict:
        """Load cache index from file"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_index(self):
        """Save cache index to file"""
        try:
            with open(self.index_file, 'w') as f:
                json.dump(self.cache_index, f, indent=2)
        except Exception as e:
            print(f"Failed to save cache index: {e}")
    
    def clear_cache(self):
        """Clear entire cache"""
        # Remove all cache files
        for cache_file in self.cache_dir.glob("*.cache"):
            cache_file.unlink()
        
        # Clear index
        self.cache_index = {}
        self.save_index()
        
        # Reset stats
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'savings_bytes': 0,
            'savings_time': 0.0
        }
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = self.stats['hits'] / total_requests if total_requests > 0 else 0
        
        return {
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'hit_rate': hit_rate,
            'evictions': self.stats['evictions'],
            'cache_entries': len(self.cache_index),
            'cache_size_mb': self.get_cache_size() / (1024 * 1024),
            'max_size_mb': self.max_cache_size / (1024 * 1024),
            'savings_mb': self.stats['savings_bytes'] / (1024 * 1024),
            'time_saved_seconds': self.stats['savings_time']
        }
    
    def prune_old_entries(self, max_age_days: int = 30):
        """
        Remove cache entries older than specified days
        
        Args:
            max_age_days: Maximum age in days
        """
        current_time = time.time()
        max_age_seconds = max_age_days * 24 * 3600
        
        entries_to_remove = []
        
        for cache_key, entry_data in self.cache_index.items():
            age = current_time - entry_data['timestamp']
            if age > max_age_seconds:
                entries_to_remove.append(cache_key)
        
        for cache_key in entries_to_remove:
            # Delete file
            entry_file = self.cache_dir / f"{cache_key}.cache"
            if entry_file.exists():
                entry_file.unlink()
            
            # Remove from index
            del self.cache_index[cache_key]
        
        if entries_to_remove:
            self.save_index()
            
        return len(entries_to_remove)


# Integration wrapper for HydraCompress
class HydraCompressCacheManager:
    """
    Cache manager specifically for HydraCompress integration
    """
    
    def __init__(self):
        self.cache = ContentHashCache(
            cache_dir=".hydra_cache",
            max_cache_size_mb=500,
            enable_compression=True
        )
        
        # Track compression time for savings calculation
        self.last_compression_time = 0.0
    
    def get_cached_compression(self,
                              file_content: str,
                              file_path: str,
                              task_type: str,
                              preservation_ratio: float) -> Optional[Dict]:
        """
        Get cached compression if available
        
        Returns None if not cached, compression dict if cached
        """
        result = self.cache.get(file_content, task_type, preservation_ratio)
        
        if result:
            # Add estimated time saved (avg 0.5s per compression)
            self.cache.stats['savings_time'] += 0.5
            
            print(f"  ✅ Cache hit for {file_path} "
                  f"(saved {result['original_size']/1024:.1f}KB compression)")
        
        return result
    
    def cache_compression(self,
                         file_content: str,
                         compressed_content: str,
                         file_path: str,
                         task_type: str,
                         preservation_ratio: float,
                         compression_ratio: float):
        """Cache a compression result"""
        success = self.cache.put(
            file_content,
            compressed_content,
            task_type,
            preservation_ratio,
            compression_ratio
        )
        
        if success:
            print(f"  💾 Cached {file_path} ({compression_ratio:.1f}x compression)")
    
    def show_cache_stats(self):
        """Display cache statistics"""
        stats = self.cache.get_stats()
        
        print("\n📊 Cache Statistics:")
        print(f"  Hit rate: {stats['hit_rate']*100:.1f}%")
        print(f"  Entries: {stats['cache_entries']}")
        print(f"  Size: {stats['cache_size_mb']:.1f}/{stats['max_size_mb']:.0f} MB")
        print(f"  Savings: {stats['savings_mb']:.1f} MB compressed")
        print(f"  Time saved: {stats['time_saved_seconds']:.1f} seconds")


if __name__ == "__main__":
    print("💾 CONTENT-HASH CACHING SYSTEM")
    print("=" * 60)
    
    # Test the cache
    cache = ContentHashCache()
    
    # Test content
    test_content = """
def process_data(data):
    '''Process some data'''
    result = []
    for item in data:
        if validate(item):
            result.append(transform(item))
    return result
"""
    
    compressed = "def process_data(d):return[transform(i)for i in d if validate(i)]"
    
    print("\n🔧 Testing Cache Operations:")
    
    # Test put
    print("\n1. Storing in cache...")
    success = cache.put(
        test_content,
        compressed,
        task_type="generate",
        preservation_ratio=0.37,
        compression_ratio=3.5
    )
    print(f"   Stored: {success}")
    
    # Test get (should hit)
    print("\n2. Retrieving from cache...")
    result = cache.get(test_content, "generate", 0.37)
    if result:
        print(f"   ✅ Cache hit!")
        print(f"   Compression ratio: {result['compression_ratio']:.1f}x")
    else:
        print(f"   ❌ Cache miss")
    
    # Test different task type (should miss)
    print("\n3. Different task type...")
    result = cache.get(test_content, "debug", 0.37)
    if result:
        print(f"   Cache hit (unexpected)")
    else:
        print(f"   ✅ Cache miss (expected - different task)")
    
    # Test different content (should miss)
    print("\n4. Different content...")
    result = cache.get(test_content + "\n# comment", "generate", 0.37)
    if result:
        print(f"   Cache hit (unexpected)")
    else:
        print(f"   ✅ Cache miss (expected - different content)")
    
    # Show stats
    stats = cache.get_stats()
    print(f"\n📊 Final Statistics:")
    print(f"   Hits: {stats['hits']}")
    print(f"   Misses: {stats['misses']}")
    print(f"   Hit rate: {stats['hit_rate']*100:.1f}%")
    print(f"   Cache size: {stats['cache_size_mb']:.2f} MB")
    
    print(f"\n✅ Benefits of Content-Hash Caching:")
    print(f"   • Permanent cache for unchanged files")
    print(f"   • Works across different file paths")
    print(f"   • Task-aware caching")
    print(f"   • LRU eviction policy")
    print(f"   • Compressed cache storage")