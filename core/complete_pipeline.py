"""
Complete HydraCompress Pipeline
All compression/decompression points implemented
"""

import hashlib
import re
import time
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from collections import defaultdict
import numpy as np
import tiktoken

from core.aggressive_compressor import AggressiveCompressor
from core.pattern_extractor_v2 import PatternExtractorV2
from core.enhanced_dynamic_system import EnhancedDynamicSystem
from storage.hierarchical_memory import HierarchicalMemorySystem

@dataclass
class CompressionPoint:
    """Track compression operations"""
    point_id: str
    operation: str  # 'compress' or 'decompress'
    input_size: int
    output_size: int
    ratio: float
    timestamp: float

class CompleteHydraCompressPipeline:
    """
    Complete compression/decompression pipeline with all points
    """
    
    def __init__(self):
        # Compression engines
        self.aggressive = AggressiveCompressor()
        self.pattern_v2 = PatternExtractorV2()
        self.dynamic = EnhancedDynamicSystem()
        
        # Memory system
        self.memory = HierarchicalMemorySystem()
        
        # Pattern dictionary (global, persistent)
        self.pattern_dictionary = {}
        self.meta_patterns = {}  # Patterns of patterns
        
        # Compression tracking
        self.compression_points = []
        
        # Token counter
        try:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
        except:
            self.tokenizer = None
    
    # ==========================================
    # POINT 1: Initial Ingestion Compression
    # ==========================================
    
    def ingest_file(self, file_path: str) -> Dict:
        """
        First compression point - storage optimization
        """
        print(f"\n📥 INGESTION: {file_path}")
        
        # Read raw file
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            raw_content = f.read()
        
        original_size = len(raw_content)
        print(f"   Raw size: {original_size:,} bytes")
        
        # COMPRESSION POINT 1A: Pattern extraction
        patterns = self._extract_patterns(raw_content)
        pattern_compressed = self._replace_with_patterns(raw_content, patterns)
        self._log_compression("1A_pattern_extraction", original_size, len(pattern_compressed))
        
        # COMPRESSION POINT 1B: Deduplication
        deduplicated, dedup_patterns = self._deduplicate_blocks(pattern_compressed)
        self._log_compression("1B_deduplication", len(pattern_compressed), len(deduplicated))
        
        # COMPRESSION POINT 1C: Store compressed
        stored_version = {
            'compressed': deduplicated,
            'patterns': {**patterns, **dedup_patterns},
            'original_hash': hashlib.sha256(raw_content.encode()).hexdigest(),
            'compression_ratio': original_size / max(1, len(deduplicated)),
            'file_path': file_path,
            'timestamp': time.time()
        }
        
        # CRITICAL: Store decompression dictionary
        self.pattern_dictionary.update(patterns)
        self.pattern_dictionary.update(dedup_patterns)
        
        print(f"   ✅ Compressed to {len(deduplicated):,} bytes ({stored_version['compression_ratio']:.1f}x)")
        
        return stored_version
    
    # ==========================================
    # POINT 2: Embedding Generation
    # ==========================================
    
    def create_embeddings(self, compressed_content: Dict) -> Dict:
        """
        Second compression point - embedding optimization
        """
        print(f"\n🧬 EMBEDDING GENERATION")
        
        # DECOMPRESSION POINT 2A: Partial decompress for semantics
        semantic_content = self._decompress_for_semantics(
            compressed_content['compressed'],
            compressed_content['patterns']
        )
        self._log_decompression("2A_semantic_decompress", 
                                len(compressed_content['compressed']), 
                                len(semantic_content))
        
        # Generate embeddings (simulated)
        chunks = self._chunk_content(semantic_content)
        embeddings = self._generate_embeddings(chunks)
        
        # COMPRESSION POINT 2B: Compress embeddings
        compressed_embeddings = self._quantize_embeddings(embeddings)
        self._log_compression("2B_embedding_quantization", 
                            len(str(embeddings)), 
                            len(str(compressed_embeddings)))
        
        # COMPRESSION POINT 2C: Meta-embeddings
        meta_embeddings = self._create_meta_embeddings(compressed_embeddings)
        self._log_compression("2C_meta_embeddings", 
                            len(compressed_embeddings), 
                            len(meta_embeddings))
        
        print(f"   ✅ Created {len(meta_embeddings)} meta-embeddings from {len(chunks)} chunks")
        
        return {
            'embeddings': compressed_embeddings,
            'meta': meta_embeddings,
            'chunk_map': {i: chunk[:50] for i, chunk in enumerate(chunks)}
        }
    
    # ==========================================
    # POINT 3: Retrieval Time
    # ==========================================
    
    def retrieve_relevant(self, query: str, stored_chunks: List[Dict]) -> List[Dict]:
        """
        Third set of compression points - retrieval optimization
        """
        print(f"\n🔍 RETRIEVAL: '{query[:50]}...'")
        
        # COMPRESSION POINT 3A: Compress query for matching
        query_compressed = self._light_compress(query)
        self._log_compression("3A_query_compression", len(query), len(query_compressed))
        
        # Search against compressed embeddings (simulated)
        matches = self._search_compressed_space(query_compressed, stored_chunks)
        
        # DECOMPRESSION POINT 3B: Retrieve compressed chunks
        compressed_chunks = []
        for match in matches[:10]:  # Top 10
            compressed_chunks.append(match)
        
        # DECOMPRESSION POINT 3C: Decompress for relevance scoring
        scored_chunks = []
        for chunk in compressed_chunks:
            partial_decompressed = self._partial_decompress(chunk)
            self._log_decompression("3C_relevance_decompress", 
                                  len(chunk.get('compressed', '')), 
                                  len(partial_decompressed))
            
            score = self._score_relevance(partial_decompressed, query)
            chunk['relevance'] = score
            chunk['partial_decompressed'] = partial_decompressed
            scored_chunks.append(chunk)
        
        # COMPRESSION POINT 3D: Recompress for context
        final_compressed = []
        for chunk in scored_chunks:
            if chunk['relevance'] > 0.8:
                # Light compression for important content
                recompressed = self._light_compress(chunk['partial_decompressed'])
                compression_level = 'light'
            elif chunk['relevance'] > 0.5:
                # Medium compression
                recompressed = self._medium_compress(chunk['partial_decompressed'])
                compression_level = 'medium'
            else:
                # Heavy compression for context
                recompressed = self._heavy_compress(chunk['partial_decompressed'])
                compression_level = 'heavy'
            
            self._log_compression(f"3D_recompress_{compression_level}", 
                                len(chunk['partial_decompressed']), 
                                len(recompressed))
            
            final_compressed.append({
                'compressed': recompressed,
                'relevance': chunk['relevance'],
                'compression_level': compression_level
            })
        
        print(f"   ✅ Retrieved {len(final_compressed)} chunks")
        
        return final_compressed
    
    # ==========================================
    # POINT 4: Context Window Packing
    # ==========================================
    
    def pack_for_llm(self, retrieved_chunks: List[Dict], max_tokens: int = 8000) -> str:
        """
        Fourth compression point - fitting in context
        """
        print(f"\n📦 CONTEXT PACKING (max: {max_tokens} tokens)")
        
        # Calculate current size
        current_size = sum(len(chunk['compressed']) for chunk in retrieved_chunks)
        print(f"   Current size: {current_size:,} chars")
        
        if self._estimate_tokens(current_size) <= max_tokens:
            # Fits already
            print(f"   ✅ Fits without additional compression")
            return self._combine_chunks(retrieved_chunks)
        
        # COMPRESSION POINT 4A: Progressive compression
        compression_levels = [10, 20, 50, 100]
        
        for level in compression_levels:
            print(f"   Trying {level}x compression...")
            
            # DECOMPRESSION POINT 4B: Decompress current
            decompressed_chunks = []
            for chunk in retrieved_chunks:
                decompressed = self._decompress(chunk['compressed'])
                self._log_decompression("4B_progressive_decompress", 
                                      len(chunk['compressed']), 
                                      len(decompressed))
                decompressed_chunks.append(decompressed)
            
            # COMPRESSION POINT 4C: Recompress at new level
            recompressed_chunks = []
            for chunk in decompressed_chunks:
                recompressed = self._compress_at_level(chunk, level)
                self._log_compression(f"4C_recompress_level_{level}", 
                                    len(chunk), 
                                    len(recompressed))
                recompressed_chunks.append(recompressed)
            
            new_size = sum(len(chunk) for chunk in recompressed_chunks)
            
            if self._estimate_tokens(new_size) <= max_tokens:
                print(f"   ✅ Fits with {level}x compression")
                return '\n'.join(recompressed_chunks)
        
        # COMPRESSION POINT 4D: Emergency compression
        print(f"   ⚠️ Emergency trimming required")
        emergency_packed = self._emergency_trim(recompressed_chunks, max_tokens)
        self._log_compression("4D_emergency_trim", new_size, len(emergency_packed))
        
        return emergency_packed
    
    # ==========================================
    # POINT 5: LLM Processing
    # ==========================================
    
    def send_to_llm(self, compressed_context: str, user_query: str) -> str:
        """
        Critical: LLM receives compressed version
        """
        print(f"\n🤖 LLM PROCESSING")
        print(f"   Context size: {len(compressed_context):,} chars")
        print(f"   Estimated tokens: {self._estimate_tokens(len(compressed_context))}")
        
        # LLM receives compressed patterns
        prompt = f"""
Context (compressed with patterns):
{compressed_context[:500]}...

Task: {user_query}

Note: Pattern references like @p1, @func:X represent full implementations.
Generate response understanding these are placeholders for complete code.
"""
        
        # Simulate LLM response with compression artifacts
        llm_response = self._simulate_llm_response(prompt)
        
        print(f"   ✅ Generated response with {len(llm_response):,} chars")
        
        return llm_response
    
    # ==========================================
    # POINT 6: Output Post-Processing
    # ==========================================
    
    def clean_output(self, llm_response: str) -> str:
        """
        Final decompression point - output cleaning
        """
        print(f"\n🧹 OUTPUT CLEANING")
        original_size = len(llm_response)
        
        # DECOMPRESSION POINT 6A: Expand patterns in output
        cleaned = llm_response
        patterns_found = 0
        
        # Find all pattern references
        import re
        pattern_refs = re.findall(r'@[a-zA-Z0-9_:]+', llm_response)
        
        for pattern_id in pattern_refs:
            if pattern_id in self.pattern_dictionary:
                # Replace with original
                pattern_info = self.pattern_dictionary[pattern_id]
                original = pattern_info if isinstance(pattern_info, str) else pattern_info.get('pattern', '')
                if original:
                    cleaned = cleaned.replace(pattern_id, original)
                patterns_found += 1
                self._log_decompression(f"6A_expand_{pattern_id}", 
                                      len(pattern_id), 
                                      len(original))
        
        # DECOMPRESSION POINT 6B: Fix formatting
        cleaned = self._fix_formatting(cleaned)
        
        print(f"   ✅ Expanded {patterns_found} patterns")
        print(f"   Final size: {len(cleaned):,} chars")
        
        return cleaned
    
    # ==========================================
    # POINT 7: Storage Lifecycle
    # ==========================================
    
    def manage_storage_compression(self, content_id: str, age_hours: float):
        """
        Progressive compression over time
        """
        print(f"\n📦 STORAGE LIFECYCLE: {content_id}")
        print(f"   Age: {age_hours:.1f} hours")
        
        # Fresh content - light compression
        if age_hours < 1:
            print(f"   Fresh content - keeping light compression")
            return
        
        # COMPRESSION POINT 7A: Increase after 1 hour
        elif age_hours < 24:
            print(f"   Increasing compression to 20x")
            old_compressed = self._load_content(content_id)
            
            # DECOMPRESS old
            decompressed = self._decompress(old_compressed['compressed'])
            self._log_decompression("7A_lifecycle_decompress", 
                                  len(old_compressed['compressed']), 
                                  len(decompressed))
            
            # RECOMPRESS heavier
            new_compressed, patterns = self._compress_at_level(decompressed, 20)
            self._log_compression("7A_lifecycle_recompress", 
                                len(decompressed), 
                                len(new_compressed))
            
            self._store_content(content_id, new_compressed, patterns)
        
        # COMPRESSION POINT 7B: Maximum after 1 week
        elif age_hours > 168:
            print(f"   Maximum compression for cold storage")
            old_compressed = self._load_content(content_id)
            
            # DECOMPRESS
            decompressed = self._decompress(old_compressed['compressed'])
            
            # RECOMPRESS maximum
            max_compressed, patterns = self._compress_at_level(decompressed, 100)
            self._log_compression("7B_cold_storage", 
                                len(decompressed), 
                                len(max_compressed))
            
            self._store_content(content_id, max_compressed, patterns)
    
    # ==========================================
    # POINT 8: Pattern Dictionary Management
    # ==========================================
    
    def manage_dictionary(self):
        """
        Dictionary compression points
        """
        print(f"\n📚 DICTIONARY MANAGEMENT")
        print(f"   Dictionary size: {len(self.pattern_dictionary)} patterns")
        
        # COMPRESSION POINT 8A: Compress pattern values
        compressed_count = 0
        for pattern_id, pattern_content in list(self.pattern_dictionary.items()):
            if len(pattern_content) > 1000:
                # Long patterns get compressed
                compressed_pattern = self._compress_pattern(pattern_content)
                self.pattern_dictionary[pattern_id] = f"@meta:{compressed_pattern}"
                compressed_count += 1
                self._log_compression(f"8A_pattern_{pattern_id}", 
                                    len(pattern_content), 
                                    len(compressed_pattern))
        
        # COMPRESSION POINT 8B: Meta-patterns (patterns of patterns)
        meta_patterns = self._find_pattern_patterns()
        self.meta_patterns.update(meta_patterns)
        
        print(f"   ✅ Compressed {compressed_count} large patterns")
        print(f"   Found {len(meta_patterns)} meta-patterns")
    
    def get_pattern(self, pattern_id: str) -> str:
        """
        DECOMPRESSION POINT 8C: On pattern lookup
        """
        pattern = self.pattern_dictionary.get(pattern_id, '')
        
        if pattern.startswith('@meta:'):
            # Recursive decompression
            meta_content = pattern[6:]
            decompressed = self._decompress_meta_pattern(meta_content)
            self._log_decompression("8C_pattern_lookup", 
                                  len(pattern), 
                                  len(decompressed))
            return decompressed
        
        return pattern
    
    # ==========================================
    # COMPLETE FLOW
    # ==========================================
    
    def complete_pipeline(self, file_path: str, user_query: str) -> Dict:
        """
        Every compression point in sequence
        """
        print("\n" + "="*60)
        print("🚀 COMPLETE HYDRACOMPRESS PIPELINE")
        print("="*60)
        
        # 1. INGEST
        stored = self.ingest_file(file_path)
        
        # 2. INDEX
        embeddings = self.create_embeddings(stored)
        
        # 3. RETRIEVE
        retrieved = self.retrieve_relevant(user_query, [stored])
        
        # 4. PACK
        packed = self.pack_for_llm(retrieved)
        
        # 5. LLM
        response = self.send_to_llm(packed, user_query)
        
        # 6. CLEAN
        cleaned = self.clean_output(response)
        
        # 7. STORAGE LIFECYCLE (simulate)
        self.manage_storage_compression("test_content", 2.5)
        
        # 8. DICTIONARY MANAGEMENT
        self.manage_dictionary()
        
        # Summary
        self._print_compression_summary()
        
        return {
            'input_file': file_path,
            'query': user_query,
            'response': cleaned,
            'compression_points': len([p for p in self.compression_points if p.operation == 'compress']),
            'decompression_points': len([p for p in self.compression_points if p.operation == 'decompress']),
            'total_operations': len(self.compression_points)
        }
    
    # ==========================================
    # HELPER METHODS
    # ==========================================
    
    def _extract_patterns(self, content: str) -> Dict:
        """Extract patterns from content"""
        compressed, patterns, _ = self.pattern_v2.extract_patterns(content)
        return patterns
    
    def _replace_with_patterns(self, content: str, patterns: Dict) -> str:
        """Replace content with pattern references"""
        result = content
        for ref, pattern_info in patterns.items():
            if isinstance(pattern_info, dict):
                pattern = pattern_info.get('pattern', '')
            else:
                pattern = pattern_info
            result = result.replace(pattern, ref)
        return result
    
    def _deduplicate_blocks(self, content: str) -> Tuple[str, Dict]:
        """Deduplicate content blocks"""
        compressed, patterns, _ = self.aggressive.aggressive_dedup(content)
        return compressed, patterns
    
    def _decompress_for_semantics(self, compressed: str, patterns: Dict) -> str:
        """Partial decompression for semantic understanding"""
        # Only decompress enough for meaning
        result = compressed
        for ref, pattern in list(patterns.items())[:10]:  # First 10 patterns
            if isinstance(pattern, dict):
                pattern = pattern.get('pattern', '')
            result = result.replace(ref, pattern[:100])  # Partial pattern
        return result
    
    def _chunk_content(self, content: str, chunk_size: int = 500) -> List[str]:
        """Chunk content for embedding"""
        return [content[i:i+chunk_size] for i in range(0, len(content), chunk_size)]
    
    def _generate_embeddings(self, chunks: List[str]) -> List[List[float]]:
        """Generate embeddings (simulated)"""
        return [[np.random.random() for _ in range(768)] for _ in chunks]
    
    def _quantize_embeddings(self, embeddings: List[List[float]]) -> List[List[int]]:
        """Quantize embeddings from float32 to int8"""
        return [[int(v * 127) for v in emb] for emb in embeddings]
    
    def _create_meta_embeddings(self, embeddings: List) -> List:
        """Create meta-embeddings by clustering"""
        # Simulate clustering - group every 10 embeddings
        meta = []
        for i in range(0, len(embeddings), 10):
            group = embeddings[i:i+10]
            meta.append(f"meta_{i//10}")
        return meta
    
    def _light_compress(self, content: str) -> str:
        """Light compression (2-5x)"""
        if len(content) < 100:
            return content
        return content[::2]  # Simple simulation
    
    def _medium_compress(self, content: str) -> str:
        """Medium compression (10-20x)"""
        if len(content) < 100:
            return content
        return content[::10]
    
    def _heavy_compress(self, content: str) -> str:
        """Heavy compression (50-100x)"""
        if len(content) < 100:
            return content
        return content[::50]
    
    def _compress_at_level(self, content: str, level: int) -> Tuple[str, Dict]:
        """Compress at specific level"""
        if level <= 5:
            return self._light_compress(content), {}
        elif level <= 20:
            return self._medium_compress(content), {}
        else:
            return self._heavy_compress(content), {}
    
    def _decompress(self, compressed: str) -> str:
        """Decompress content"""
        # In real implementation, would use pattern dictionary
        return compressed * 2  # Simulation
    
    def _partial_decompress(self, chunk: Dict) -> str:
        """Partial decompression for scoring"""
        compressed = chunk.get('compressed', '')
        # Decompress first part only
        return compressed[:100] * 5  # Simulation
    
    def _search_compressed_space(self, query: str, chunks: List[Dict]) -> List[Dict]:
        """Search in compressed space"""
        # Return all chunks for simulation
        return chunks
    
    def _score_relevance(self, content: str, query: str) -> float:
        """Score relevance between content and query"""
        query_words = set(query.lower().split())
        content_words = set(content.lower().split())
        if not query_words:
            return 0.0
        overlap = len(query_words & content_words)
        return min(1.0, overlap / len(query_words))
    
    def _estimate_tokens(self, char_count: int) -> int:
        """Estimate token count from characters"""
        return char_count // 4
    
    def _combine_chunks(self, chunks: List[Dict]) -> str:
        """Combine chunks into single context"""
        return '\n'.join(chunk['compressed'] for chunk in chunks)
    
    def _emergency_trim(self, chunks: List[str], max_tokens: int) -> str:
        """Emergency trimming to fit context"""
        result = []
        current_size = 0
        max_chars = max_tokens * 4
        
        for chunk in chunks:
            if current_size + len(chunk) <= max_chars:
                result.append(chunk)
                current_size += len(chunk)
            else:
                remaining = max_chars - current_size
                if remaining > 100:
                    result.append(chunk[:remaining])
                break
        
        return '\n'.join(result)
    
    def _simulate_llm_response(self, prompt: str) -> str:
        """Simulate LLM response with compression artifacts"""
        return f"""
Based on the compressed context, I can see that @p1 implements the main authentication logic.
The function @func:auth_handler processes user credentials and returns @pattern:session_token.

The error occurs in @p3 where the validation fails. To fix this, modify @pattern:validate_user
to properly handle the edge case.

Here's the corrected implementation:
@code:fixed_auth

This references @meta:security_patterns for best practices.
"""
    
    def _fix_formatting(self, content: str) -> str:
        """Fix formatting issues after decompression"""
        # Simple cleanup
        return content.replace('  ', ' ').replace('\n\n\n', '\n\n')
    
    def _compress_pattern(self, pattern: str) -> str:
        """Compress a single pattern"""
        return hashlib.md5(pattern.encode()).hexdigest()[:8]
    
    def _find_pattern_patterns(self) -> Dict:
        """Find patterns within patterns"""
        meta = {}
        pattern_values = list(self.pattern_dictionary.values())
        
        # Look for common substrings in patterns
        for i, p1 in enumerate(pattern_values):
            for j, p2 in enumerate(pattern_values[i+1:], i+1):
                if len(p1) > 50 and len(p2) > 50:
                    # Find common substring
                    common = self._find_common_substring(p1, p2)
                    if len(common) > 30:
                        meta_id = f"meta_{len(meta)}"
                        meta[meta_id] = common
        
        return meta
    
    def _find_common_substring(self, s1: str, s2: str) -> str:
        """Find longest common substring"""
        # Simple implementation
        for length in range(min(len(s1), len(s2)), 10, -1):
            for i in range(len(s1) - length + 1):
                substring = s1[i:i+length]
                if substring in s2:
                    return substring
        return ""
    
    def _decompress_meta_pattern(self, meta_content: str) -> str:
        """Decompress meta-pattern recursively"""
        # In real implementation, would recursively decompress
        return meta_content * 10  # Simulation
    
    def _load_content(self, content_id: str) -> Dict:
        """Load content from storage"""
        # Simulation
        return {
            'compressed': f"compressed_content_{content_id}",
            'patterns': {}
        }
    
    def _store_content(self, content_id: str, compressed: str, patterns: Dict):
        """Store compressed content"""
        # Simulation - would store in memory system
        pass
    
    def _log_compression(self, point_id: str, input_size: int, output_size: int):
        """Log compression operation"""
        self.compression_points.append(CompressionPoint(
            point_id=point_id,
            operation='compress',
            input_size=input_size,
            output_size=output_size,
            ratio=input_size / max(1, output_size),
            timestamp=time.time()
        ))
    
    def _log_decompression(self, point_id: str, input_size: int, output_size: int):
        """Log decompression operation"""
        self.compression_points.append(CompressionPoint(
            point_id=point_id,
            operation='decompress',
            input_size=input_size,
            output_size=output_size,
            ratio=output_size / max(1, input_size),
            timestamp=time.time()
        ))
    
    def _print_compression_summary(self):
        """Print summary of all compression operations"""
        print("\n" + "="*60)
        print("📊 COMPRESSION/DECOMPRESSION SUMMARY")
        print("="*60)
        
        compressions = [p for p in self.compression_points if p.operation == 'compress']
        decompressions = [p for p in self.compression_points if p.operation == 'decompress']
        
        print(f"\n🗜️ COMPRESSION POINTS: {len(compressions)}")
        for cp in compressions[:5]:  # Show first 5
            print(f"   {cp.point_id}: {cp.input_size:,} → {cp.output_size:,} ({cp.ratio:.1f}x)")
        
        print(f"\n📤 DECOMPRESSION POINTS: {len(decompressions)}")
        for dp in decompressions[:5]:  # Show first 5
            print(f"   {dp.point_id}: {dp.input_size:,} → {dp.output_size:,} ({dp.ratio:.1f}x)")
        
        total_compressed = sum(p.input_size - p.output_size for p in compressions)
        total_decompressed = sum(p.output_size - p.input_size for p in decompressions)
        
        print(f"\n📈 TOTALS:")
        print(f"   Total space saved by compression: {total_compressed:,} bytes")
        print(f"   Total expansion by decompression: {total_decompressed:,} bytes")
        print(f"   Net compression: {total_compressed - total_decompressed:,} bytes")
    
    def get_critical_decompression_points(self) -> Dict:
        """
        Return critical points where decompression MUST happen
        """
        return {
            'must_decompress': {
                'for_embeddings': 'Need semantic meaning for vector generation',
                'for_relevance_scoring': 'Need to understand content to score',
                'for_user_display': 'Need readable output for users',
                'for_code_execution': 'Need valid syntax to run',
                'for_testing': 'Need actual code to test'
            },
            'never_decompress': {
                'for_llm_context': 'Send compressed to maximize content',
                'for_storage': 'Keep compressed to save space',
                'for_retrieval_index': 'Search compressed space directly'
            },
            'partial_decompress': {
                'for_preview': 'Show first 100 chars only',
                'for_summary': 'Extract key points only',
                'for_validation': 'Check structure only'
            }
        }