import re
"""
Dynamic Compression and Retrieval System
Automatically selects compression strategy and retrieves relevant context
"""

import time
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from collections import defaultdict
import numpy as np
import tiktoken

# Import our compression and storage modules
from core.aggressive_compressor import AggressiveCompressor
from core.pattern_extractor_v2 import PatternExtractorV2
from storage.hierarchical_memory import HierarchicalMemorySystem as HierarchicalMemory
from storage.storage_optimizer import StorageOptimizer

class DynamicCompressor:
    """
    Dynamic compression with intelligent strategy selection
    and cross-tier memory retrieval
    """
    
    def __init__(self, memory_system: Optional[HierarchicalMemory] = None):
        # Compression engines
        self.aggressive = AggressiveCompressor()
        self.pattern_v2 = PatternExtractorV2()
        
        # Memory system
        self.memory = memory_system or HierarchicalMemory()
        self.optimizer = StorageOptimizer()
        
        # Token counter
        try:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
        except:
            self.tokenizer = None
        
        # Compression history for learning
        self.compression_history = defaultdict(list)
        
    def analyze_content(self, content: str) -> Dict:
        """Analyze content to determine optimal compression strategy"""
        lines = content.split('\n')
        tokens = self.count_tokens(content)
        
        # Check for code patterns
        code_patterns = [
            'def ', 'class ', 'import ', 'from ', 'return ',
            'if ', 'for ', 'while ', 'try:', 'except:',
            'function ', 'const ', 'let ', 'var ', '```'
        ]
        code_score = sum(1 for line in lines for pattern in code_patterns if pattern in line)
        
        # Check for repetition
        unique_lines = len(set(lines))
        line_repetition = 1 - (unique_lines / max(1, len(lines)))
        
        # Check for structured data (JSON, XML, etc.)
        structured_indicators = ['{', '}', '[', ']', '<', '>', '":"', '","']
        structured_score = sum(1 for ind in structured_indicators if content.count(ind) > 10)
        
        # Word-level analysis
        words = content.split()
        unique_words = len(set(words))
        word_repetition = 1 - (unique_words / max(1, len(words)))
        
        # Pattern density
        pattern_density = self._calculate_pattern_density(content)
        
        return {
            'content_type': self._determine_content_type(code_score, structured_score, len(lines)),
            'chars': len(content),
            'tokens': tokens,
            'lines': len(lines),
            'unique_lines': unique_lines,
            'line_repetition': line_repetition,
            'word_repetition': word_repetition,
            'pattern_density': pattern_density,
            'compressibility_score': self._calculate_compressibility(
                line_repetition, word_repetition, pattern_density
            )
        }
    
    def _determine_content_type(self, code_score: int, structured_score: int, lines: int) -> str:
        """Determine the type of content"""
        if code_score > lines * 0.3:
            return 'code'
        elif structured_score > 20:
            return 'structured'
        elif code_score > lines * 0.1:
            return 'mixed'
        else:
            return 'prose'
    
    def _calculate_pattern_density(self, content: str) -> float:
        """Calculate density of repeating patterns"""
        # Find all substrings of length 10-50
        patterns = defaultdict(int)
        for length in [50, 30, 20, 10]:
            for i in range(len(content) - length + 1):
                substring = content[i:i+length]
                if substring.strip():
                    patterns[substring] += 1
        
        # Calculate pattern coverage
        repeated_patterns = [p for p, count in patterns.items() if count >= 2]
        if not repeated_patterns:
            return 0.0
        
        total_pattern_chars = sum(len(p) * patterns[p] for p in repeated_patterns)
        return min(1.0, total_pattern_chars / len(content))
    
    def _calculate_compressibility(self, line_rep: float, word_rep: float, pattern_density: float) -> float:
        """Calculate overall compressibility score (0-1)"""
        return (line_rep * 0.4 + word_rep * 0.3 + pattern_density * 0.3)
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        if self.tokenizer:
            return len(self.tokenizer.encode(text))
        return len(text) // 4
    
    def dynamic_compress(self, content: str, context: Dict = None) -> Dict:
        """
        Dynamically compress content based on analysis
        Returns compressed data with metadata
        """
        # Analyze content
        analysis = self.analyze_content(content)
        
        # Generate content hash for deduplication
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # Check if already compressed
        existing = self.memory.search_embeddings(content_hash, k=1)
        if existing and existing[0].get('hash') == content_hash:
            return {
                'status': 'duplicate',
                'hash': content_hash,
                'reference': existing[0]['id'],
                'analysis': analysis
            }
        
        # Select compression strategy
        strategy = self._select_strategy(analysis)
        
        # Apply compression
        start_time = time.time()
        
        if strategy == 'aggressive':
            # Use aggressive compressor for highly repetitive content
            if analysis['content_type'] == 'code':
                compressed, patterns, metrics = self.aggressive.aggressive_dedup(content)
            else:
                compressed, patterns, metrics = self.aggressive.compress_prose(content)
        
        elif strategy == 'pattern':
            # Use pattern extractor for moderate repetition
            compressed, patterns, metrics = self.pattern_v2.smart_compress(content)
        
        else:  # strategy == 'light'
            # Light compression for low-repetition content
            compressed, patterns, metrics = self._light_compress(content)
        
        compression_time = time.time() - start_time
        
        # Store in appropriate memory tier
        tier = self._select_memory_tier(analysis, metrics)
        
        # Create memory entry
        memory_entry = {
            'hash': content_hash,
            'compressed': compressed,
            'patterns': patterns,
            'metrics': metrics,
            'analysis': analysis,
            'strategy': strategy,
            'tier': tier,
            'timestamp': time.time(),
            'compression_time': compression_time
        }
        
        # Store in memory system
        stored_id = self._store_in_memory(memory_entry, tier)
        memory_entry['id'] = stored_id
        
        # Update compression history
        self.compression_history[strategy].append({
            'ratio': metrics.get('char_ratio', 1.0),
            'time': compression_time,
            'size': len(content)
        })
        
        return memory_entry
    
    def _select_strategy(self, analysis: Dict) -> str:
        """Select optimal compression strategy"""
        compressibility = analysis['compressibility_score']
        content_type = analysis['content_type']
        
        # High repetition -> aggressive compression
        if compressibility > 0.5 or (content_type == 'code' and analysis['line_repetition'] > 0.3):
            return 'aggressive'
        
        # Moderate repetition -> pattern extraction
        elif compressibility > 0.2 or content_type in ['mixed', 'structured']:
            return 'pattern'
        
        # Low repetition -> light compression
        else:
            return 'light'
    
    def _light_compress(self, content: str) -> Tuple[str, Dict, Dict]:
        """Light compression for low-repetition content"""
        compressed = content
        patterns = {}
        
        # Simple word frequency replacement
        words = content.split()
        word_freq = defaultdict(int)
        for word in words:
            if len(word) > 10:
                word_freq[word] += 1
        
        # Replace only very frequent long words
        ref_counter = 0
        for word, count in word_freq.items():
            if count > 5:
                ref = f"@w{ref_counter}"
                compressed = compressed.replace(word, ref)
                patterns[ref] = word
                ref_counter += 1
        
        metrics = {
            'original_chars': len(content),
            'compressed_chars': len(compressed),
            'char_ratio': len(content) / max(1, len(compressed)),
            'patterns_found': len(patterns)
        }
        
        return compressed, patterns, metrics
    
    def _select_memory_tier(self, analysis: Dict, metrics: Dict) -> str:
        """Select appropriate memory tier for storage"""
        ratio = metrics.get('char_ratio', 1.0)
        
        # High compression ratio -> frequently accessed patterns
        if ratio > 10:
            return 'L3_frequent'
        
        # Recent content -> cache
        elif analysis['compressibility_score'] > 0.3:
            return 'L2_cache'
        
        # Active working set
        elif ratio > 3:
            return 'L1_active'
        
        # Low value -> cold storage
        else:
            return 'L4_cold'
    
    def _store_in_memory(self, entry: Dict, tier: str) -> str:
        """Store compressed data in memory tier"""
        tier_map = {
            'L1_active': self.memory.active_memory,
            'L2_cache': self.memory.recent_cache,
            'L3_frequent': self.memory.frequent_patterns,
            'L4_cold': self.memory.cold_archive,
            'L5_embeddings': self.memory.embedding_memory
        }
        
        storage = tier_map.get(tier, self.memory.recent_cache)
        
        # Generate ID
        entry_id = f"{tier}_{entry['hash'][:8]}_{int(time.time())}"
        
        # Store based on tier
        if tier == 'L1_active':
            storage.add_context(entry_id, entry['compressed'], entry['metrics'])
        elif tier == 'L2_cache':
            storage.add_to_cache(entry_id, entry)
        elif tier == 'L3_frequent':
            storage.add_pattern(entry_id, entry['compressed'], entry['patterns'])
        elif tier == 'L4_cold':
            storage.archive_content(entry_id, entry)
        
        return entry_id
    
    def dynamic_retrieve(self, query: str, max_context: int = 8192) -> List[Dict]:
        """
        Dynamically retrieve most relevant context across memory tiers
        """
        results = []
        
        # Search across all tiers
        tier_results = []
        
        # L1: Check active memory
        active = self.memory.active_memory.get_active_contexts()
        for ctx_id, ctx_data in active.items():
            relevance = self._calculate_relevance(query, ctx_data.get('content', ''))
            tier_results.append({
                'tier': 'L1_active',
                'id': ctx_id,
                'data': ctx_data,
                'relevance': relevance
            })
        
        # L2: Check recent cache
        cache_results = self.memory.recent_cache.search_cache(query)
        for result in cache_results:
            tier_results.append({
                'tier': 'L2_cache',
                'id': result.get('id'),
                'data': result,
                'relevance': result.get('score', 0.5)
            })
        
        # L3: Check frequent patterns
        patterns = self.memory.frequent_patterns.find_similar_patterns(query, threshold=0.3)
        for pattern_id, pattern_data in patterns.items():
            tier_results.append({
                'tier': 'L3_frequent',
                'id': pattern_id,
                'data': pattern_data,
                'relevance': pattern_data.get('similarity', 0.3)
            })
        
        # L5: Embedding search
        embedding_results = self.memory.search_embeddings(query, k=5)
        for emb_result in embedding_results:
            tier_results.append({
                'tier': 'L5_embeddings',
                'id': emb_result.get('id'),
                'data': emb_result,
                'relevance': emb_result.get('score', 0.2)
            })
        
        # Sort by relevance
        tier_results.sort(key=lambda x: x['relevance'], reverse=True)
        
        # Build context up to max size
        current_size = 0
        for result in tier_results:
            # Decompress if needed
            decompressed = self._decompress_result(result)
            
            result_size = len(decompressed)
            if current_size + result_size <= max_context:
                results.append({
                    'tier': result['tier'],
                    'id': result['id'],
                    'content': decompressed,
                    'relevance': result['relevance'],
                    'size': result_size
                })
                current_size += result_size
            else:
                # Try to fit partial content
                remaining = max_context - current_size
                if remaining > 100:  # Only include if meaningful amount
                    results.append({
                        'tier': result['tier'],
                        'id': result['id'],
                        'content': decompressed[:remaining],
                        'relevance': result['relevance'],
                        'size': remaining,
                        'truncated': True
                    })
                break
        
        return results
    
    def _calculate_relevance(self, query: str, content: str) -> float:
        """Calculate relevance score between query and content"""
        if not content:
            return 0.0
        
        # Simple keyword matching
        query_words = set(query.lower().split())
        content_words = set(content.lower().split())
        
        if not query_words:
            return 0.0
        
        overlap = len(query_words & content_words)
        return overlap / len(query_words)
    
    def _decompress_result(self, result: Dict) -> str:
        """Decompress a result from memory"""
        data = result.get('data', {})
        
        # Check if already decompressed
        if 'content' in data and isinstance(data['content'], str):
            return data['content']
        
        # Get compressed data and patterns
        compressed = data.get('compressed', '')
        patterns = data.get('patterns', {})
        
        # Decompress based on strategy
        if patterns:
            # Use appropriate decompressor
            if any(ref.startswith('α') or ref.startswith('β') for ref in patterns):
                # Aggressive compressor format
                return self.aggressive.decompress(compressed, patterns)
            else:
                # Pattern extractor format
                return self.pattern_v2.decompress(compressed, patterns)
        
        return compressed
    
    def optimize_memory(self):
        """Optimize memory usage across tiers"""
        # Promote frequently accessed cold items
        cold_items = self.memory.cold_archive.list_archives()
        for item_id in cold_items:
            item = self.memory.cold_archive.retrieve_content(item_id)
            if item and item.get('access_count', 0) > 5:
                # Promote to frequent patterns
                self._store_in_memory(item, 'L3_frequent')
                self.memory.cold_archive.delete_archive(item_id)
        
        # Demote inactive items
        active_contexts = self.memory.active_memory.get_active_contexts()
        current_time = time.time()
        for ctx_id, ctx_data in active_contexts.items():
            last_access = ctx_data.get('last_access', current_time)
            if current_time - last_access > 3600:  # 1 hour inactive
                # Move to cache
                self._store_in_memory(ctx_data, 'L2_cache')
                # Remove from active (would need to add this method)
        
        # Clean up old cache entries
        self.memory.recent_cache.cleanup_old_entries(max_age=86400)  # 24 hours
    
    def get_compression_stats(self) -> Dict:
        """Get compression statistics"""
        stats = {
            'strategies': {},
            'memory_usage': {}
        }
        
        # Strategy statistics
        for strategy, history in self.compression_history.items():
            if history:
                ratios = [h['ratio'] for h in history]
                times = [h['time'] for h in history]
                stats['strategies'][strategy] = {
                    'count': len(history),
                    'avg_ratio': np.mean(ratios),
                    'max_ratio': max(ratios),
                    'avg_time': np.mean(times)
                }
        
        # Memory tier usage
        stats['memory_usage'] = {
            'L1_active': len(self.memory.active_memory.get_active_contexts()),
            'L2_cache': self.memory.recent_cache.get_cache_size(),
            'L3_frequent': len(self.memory.frequent_patterns.patterns),
            'L4_cold': len(self.memory.cold_archive.list_archives())
        }
        
        return stats