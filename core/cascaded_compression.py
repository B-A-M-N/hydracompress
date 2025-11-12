"""
Cascaded Compression System
Chains multiple compression techniques for optimal results
"""

import re
import time
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import numpy as np

from core.aggressive_compressor import AggressiveCompressor
from core.pattern_extractor_v2 import PatternExtractorV2
from core.cross_document_patterns import CrossDocumentPatternMiner
from core.learning_system import CompressionLearningSystem

class CompressionStage(Enum):
    """Compression pipeline stages"""
    CROSS_DOCUMENT = "cross_document"
    DEDUPLICATION = "deduplication"
    PATTERN_EXTRACTION = "pattern_extraction"
    SEMANTIC = "semantic"
    STATISTICAL = "statistical"
    TOKEN_LEVEL = "token_level"
    FINAL_OPTIMIZATION = "final_optimization"

@dataclass
class StageResult:
    """Result from a compression stage"""
    stage: CompressionStage
    input_size: int
    output_size: int
    compression_ratio: float
    patterns: Dict
    time_ms: float
    compressed_content: str

class CascadedCompressionPipeline:
    """
    Chains multiple compression techniques in optimal order
    """
    
    def __init__(self):
        # Initialize all compressors
        self.aggressive = AggressiveCompressor()
        self.pattern_v2 = PatternExtractorV2()
        self.cross_doc = CrossDocumentPatternMiner()
        self.learning = CompressionLearningSystem()
        
        # Pipeline configurations
        self.pipelines = {
            'maximum': [
                CompressionStage.CROSS_DOCUMENT,
                CompressionStage.DEDUPLICATION,
                CompressionStage.PATTERN_EXTRACTION,
                CompressionStage.SEMANTIC,
                CompressionStage.TOKEN_LEVEL,
                CompressionStage.FINAL_OPTIMIZATION
            ],
            'balanced': [
                CompressionStage.DEDUPLICATION,
                CompressionStage.PATTERN_EXTRACTION,
                CompressionStage.TOKEN_LEVEL
            ],
            'fast': [
                CompressionStage.PATTERN_EXTRACTION,
                CompressionStage.TOKEN_LEVEL
            ],
            'adaptive': []  # Will be determined dynamically
        }
        
        # Stage execution tracking
        self.stage_results = []
        self.cumulative_patterns = {}
        
    def compress_cascaded(self, content: str, mode: str = 'balanced', 
                         context: Dict = None) -> Dict:
        """
        Apply cascaded compression
        
        Args:
            content: Content to compress
            mode: Compression mode (maximum, balanced, fast, adaptive)
            context: Optional context (file info, document set, etc.)
        
        Returns:
            Compression result with all stage information
        """
        print(f"\n🔄 Starting cascaded compression in {mode.upper()} mode")
        
        # Reset tracking
        self.stage_results = []
        self.cumulative_patterns = {}
        
        # Determine pipeline
        if mode == 'adaptive':
            pipeline = self._determine_adaptive_pipeline(content, context)
        else:
            pipeline = self.pipelines.get(mode, self.pipelines['balanced'])
        
        # Execute pipeline
        current_content = content
        original_size = len(content)
        total_start = time.time()
        
        for stage in pipeline:
            result = self._execute_stage(stage, current_content, context)
            if result:
                self.stage_results.append(result)
                current_content = result.compressed_content
                self.cumulative_patterns.update(result.patterns)
                
                print(f"  ✓ {stage.value}: {result.input_size:,} → {result.output_size:,} ({result.compression_ratio:.1f}x)")
        
        total_time = (time.time() - total_start) * 1000
        
        # Calculate cumulative compression
        final_size = len(current_content)
        cumulative_ratio = original_size / max(1, final_size)
        
        # Record learning
        if context:
            self.learning.record_compression(
                content_features=self._analyze_content(content),
                strategy=f"cascaded_{mode}",
                metrics={
                    'compression_ratio': cumulative_ratio,
                    'processing_time_ms': total_time
                },
                file_info=context.get('file_info')
            )
        
        return {
            'mode': mode,
            'pipeline': [s.value for s in pipeline],
            'original_size': original_size,
            'final_size': final_size,
            'cumulative_ratio': cumulative_ratio,
            'compressed_content': current_content,
            'patterns': self.cumulative_patterns,
            'stage_results': self.stage_results,
            'total_time_ms': total_time,
            'average_stage_time_ms': total_time / len(self.stage_results) if self.stage_results else 0
        }
    
    def _execute_stage(self, stage: CompressionStage, content: str, 
                      context: Dict = None) -> Optional[StageResult]:
        """Execute a single compression stage"""
        start_time = time.time()
        input_size = len(content)
        
        try:
            if stage == CompressionStage.CROSS_DOCUMENT:
                result = self._stage_cross_document(content, context)
            elif stage == CompressionStage.DEDUPLICATION:
                result = self._stage_deduplication(content)
            elif stage == CompressionStage.PATTERN_EXTRACTION:
                result = self._stage_pattern_extraction(content)
            elif stage == CompressionStage.SEMANTIC:
                result = self._stage_semantic(content)
            elif stage == CompressionStage.STATISTICAL:
                result = self._stage_statistical(content)
            elif stage == CompressionStage.TOKEN_LEVEL:
                result = self._stage_token_level(content)
            elif stage == CompressionStage.FINAL_OPTIMIZATION:
                result = self._stage_final_optimization(content)
            else:
                return None
            
            if result:
                compressed, patterns = result
                output_size = len(compressed)
                time_ms = (time.time() - start_time) * 1000
                
                return StageResult(
                    stage=stage,
                    input_size=input_size,
                    output_size=output_size,
                    compression_ratio=input_size / max(1, output_size),
                    patterns=patterns,
                    time_ms=time_ms,
                    compressed_content=compressed
                )
        
        except Exception as e:
            print(f"  ❌ Stage {stage.value} failed: {e}")
            return None
        
        return None
    
    def _stage_cross_document(self, content: str, context: Dict = None) -> Tuple[str, Dict]:
        """Cross-document pattern compression"""
        if not context or 'document_set' not in context:
            # No document set, skip this stage
            return content, {}
        
        # Analyze document set if not already done
        if not self.cross_doc.global_patterns:
            self.cross_doc.analyze_document_set(context['document_set'])
        
        # Apply cross-document patterns
        doc_id = context.get('doc_id', 'unknown')
        compressed, metrics = self.cross_doc.apply_cross_document_compression(content, doc_id)
        
        return compressed, metrics.get('patterns', {})
    
    def _stage_deduplication(self, content: str) -> Tuple[str, Dict]:
        """Deduplication stage"""
        compressed, patterns, metrics = self.aggressive.aggressive_dedup(content)
        return compressed, patterns
    
    def _stage_pattern_extraction(self, content: str) -> Tuple[str, Dict]:
        """Pattern extraction stage"""
        compressed, patterns, metrics = self.pattern_v2.extract_patterns(
            content, min_length=20, min_frequency=2
        )
        return compressed, patterns
    
    def _stage_semantic(self, content: str) -> Tuple[str, Dict]:
        """Semantic compression stage"""
        # Simple semantic clustering (would use embeddings in full implementation)
        chunks = [content[i:i+200] for i in range(0, len(content), 200)]
        clusters = self._cluster_chunks(chunks)
        
        compressed = ""
        patterns = {}
        
        for cluster_id, chunk_indices in clusters.items():
            if len(chunk_indices) > 1:
                # Store representative
                representative = chunks[chunk_indices[0]]
                ref = f"@sem_{cluster_id}"
                patterns[ref] = representative
                
                # Replace similar chunks with reference
                for idx in chunk_indices:
                    compressed += ref + " "
            else:
                compressed += chunks[chunk_indices[0]]
        
        return compressed, patterns
    
    def _stage_statistical(self, content: str) -> Tuple[str, Dict]:
        """Statistical compression stage"""
        import zlib
        
        # Apply zlib compression
        compressed_bytes = zlib.compress(content.encode(), level=9)
        
        # Convert back to string representation
        import base64
        compressed = base64.b64encode(compressed_bytes).decode('ascii')
        
        patterns = {'@stat_zlib': 'zlib_compressed'}
        
        return compressed, patterns
    
    def _stage_token_level(self, content: str) -> Tuple[str, Dict]:
        """Token-level compression stage"""
        # Common token replacements
        replacements = {
            'function': 'ƒ',
            'return': '↵',
            'import': '⟵',
            'export': '⟶',
            'const': '©',
            'class': '¢',
            'async': '⏳',
            'await': '⏸',
            'null': '∅',
            'undefined': '⊥',
            'true': '✓',
            'false': '✗',
            '    ': '→',  # 4 spaces
            '        ': '⇒',  # 8 spaces
        }
        
        compressed = content
        patterns = {}
        
        for token, symbol in replacements.items():
            if token in compressed:
                compressed = compressed.replace(token, symbol)
                patterns[symbol] = token
        
        return compressed, patterns
    
    def _stage_final_optimization(self, content: str) -> Tuple[str, Dict]:
        """Final optimization stage"""
        # Remove redundant whitespace
        import re
        
        compressed = content
        patterns = {}
        
        # Compress whitespace
        compressed = re.sub(r'\s+', ' ', compressed)
        compressed = re.sub(r'\n\s*\n', '\n', compressed)
        
        # Find any remaining patterns
        lines = compressed.split('\n')
        line_counts = {}
        for line in lines:
            if len(line) > 20:
                line_counts[line] = line_counts.get(line, 0) + 1
        
        # Replace duplicate lines
        ref_counter = 0
        for line, count in line_counts.items():
            if count > 2:
                ref = f"@final_{ref_counter}"
                compressed = compressed.replace(line, ref)
                patterns[ref] = line
                ref_counter += 1
        
        return compressed, patterns
    
    def _determine_adaptive_pipeline(self, content: str, context: Dict = None) -> List[CompressionStage]:
        """Determine optimal pipeline based on content analysis"""
        features = self._analyze_content(content)
        
        # Get learning system recommendation
        strategy, confidence = self.learning.predict_best_strategy(features, context.get('file_info'))
        
        pipeline = []
        
        # Always start with cross-document if available
        if context and 'document_set' in context:
            pipeline.append(CompressionStage.CROSS_DOCUMENT)
        
        # High repetition -> deduplication
        if features['repetition_score'] > 0.3:
            pipeline.append(CompressionStage.DEDUPLICATION)
        
        # Pattern density -> pattern extraction
        if features['pattern_density'] > 0.2:
            pipeline.append(CompressionStage.PATTERN_EXTRACTION)
        
        # Semantic similarity -> semantic compression
        if features.get('semantic_similarity', 0) > 0.5:
            pipeline.append(CompressionStage.SEMANTIC)
        
        # Always apply token-level for code
        if features['content_type'] == 'code':
            pipeline.append(CompressionStage.TOKEN_LEVEL)
        
        # Final optimization if we have room
        if len(pipeline) < 6:
            pipeline.append(CompressionStage.FINAL_OPTIMIZATION)
        
        # Fallback to balanced if empty
        if not pipeline:
            pipeline = self.pipelines['balanced']
        
        print(f"  📊 Adaptive pipeline selected: {[s.value for s in pipeline]}")
        print(f"  Confidence: {confidence:.1%}")
        
        return pipeline
    
    def _analyze_content(self, content: str) -> Dict:
        """Analyze content characteristics"""
        lines = content.split('\n')
        unique_lines = len(set(lines))
        
        return {
            'repetition_score': 1 - (unique_lines / max(1, len(lines))),
            'pattern_density': self._calculate_pattern_density(content),
            'content_type': self._detect_content_type(content),
            'size': len(content),
            'lines': len(lines)
        }
    
    def _calculate_pattern_density(self, content: str) -> float:
        """Calculate pattern density in content"""
        patterns = 0
        for length in [50, 30, 20]:
            for i in range(len(content) - length):
                substring = content[i:i+length]
                if content.count(substring) >= 2:
                    patterns += 1
        
        return min(1.0, patterns / max(1, len(content) // 20))
    
    def _detect_content_type(self, content: str) -> str:
        """Detect content type"""
        code_indicators = ['def ', 'class ', 'import ', 'function ', 'const ', 'let ']
        code_score = sum(1 for ind in code_indicators if ind in content)
        
        if code_score > 3:
            return 'code'
        return 'text'
    
    def _cluster_chunks(self, chunks: List[str]) -> Dict[int, List[int]]:
        """Simple chunk clustering"""
        clusters = {}
        cluster_id = 0
        used = set()
        
        for i, chunk1 in enumerate(chunks):
            if i in used:
                continue
            
            clusters[cluster_id] = [i]
            used.add(i)
            
            # Find similar chunks
            for j, chunk2 in enumerate(chunks[i+1:], i+1):
                if j not in used:
                    similarity = self._calculate_similarity(chunk1, chunk2)
                    if similarity > 0.7:
                        clusters[cluster_id].append(j)
                        used.add(j)
            
            cluster_id += 1
        
        return clusters
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def decompress_cascaded(self, compressed: str, patterns: Dict, 
                           pipeline: List[str]) -> str:
        """
        Decompress cascaded compression
        
        Args:
            compressed: Compressed content
            patterns: Combined patterns dictionary
            pipeline: Pipeline stages used (for reverse order)
        
        Returns:
            Decompressed content
        """
        # Reverse the pipeline
        reverse_pipeline = list(reversed(pipeline))
        
        current = compressed
        
        for stage_name in reverse_pipeline:
            stage = CompressionStage(stage_name)
            
            # Apply appropriate decompression
            if stage == CompressionStage.FINAL_OPTIMIZATION:
                current = self._decompress_final(current, patterns)
            elif stage == CompressionStage.TOKEN_LEVEL:
                current = self._decompress_tokens(current, patterns)
            elif stage == CompressionStage.SEMANTIC:
                current = self._decompress_semantic(current, patterns)
            elif stage == CompressionStage.PATTERN_EXTRACTION:
                current = self._decompress_patterns(current, patterns)
            elif stage == CompressionStage.DEDUPLICATION:
                current = self._decompress_dedup(current, patterns)
            elif stage == CompressionStage.CROSS_DOCUMENT:
                current = self._decompress_cross_doc(current, patterns)
        
        return current
    
    def _decompress_final(self, content: str, patterns: Dict) -> str:
        """Decompress final optimization"""
        result = content
        for ref, pattern_info in patterns.items():
            if ref.startswith('@final_'):
                original = pattern_info if isinstance(pattern_info, str) else pattern_info.get('pattern', '')
                if original:
                    result = result.replace(ref, original)
        return result
    
    def _decompress_tokens(self, content: str, patterns: Dict) -> str:
        """Decompress token-level compression"""
        result = content
        # Token symbols to expand
        for symbol, token_info in patterns.items():
            if len(symbol) == 1 or symbol in ['→', '⇒', '↵', '⟵', '⟶', 'ƒ', '©', '¢', '⏳', '⏸', '∅', '⊥', '✓', '✗']:
                # Handle both string and dict patterns
                token = token_info if isinstance(token_info, str) else token_info.get('pattern', '')
                if token:
                    result = result.replace(symbol, token)
        return result
    
    def _decompress_semantic(self, content: str, patterns: Dict) -> str:
        """Decompress semantic clusters"""
        result = content
        for ref, pattern_info in patterns.items():
            if ref.startswith('@sem_'):
                original = pattern_info if isinstance(pattern_info, str) else pattern_info.get('pattern', '')
                if original:
                    result = result.replace(ref, original)
        return result
    
    def _decompress_patterns(self, content: str, patterns: Dict) -> str:
        """Decompress extracted patterns"""
        result = content
        for ref, pattern_info in patterns.items():
            if ref.startswith('@p'):
                pattern = pattern_info['pattern'] if isinstance(pattern_info, dict) else pattern_info
                result = result.replace(ref, pattern)
        return result
    
    def _decompress_dedup(self, content: str, patterns: Dict) -> str:
        """Decompress deduplication"""
        return self.aggressive.decompress(content, patterns)
    
    def _decompress_cross_doc(self, content: str, patterns: Dict) -> str:
        """Decompress cross-document patterns"""
        result = content
        for ref, pattern_info in patterns.items():
            if ref.startswith('@cross_'):
                original = pattern_info if isinstance(pattern_info, str) else pattern_info.get('pattern', '')
                if original:
                    result = result.replace(ref, original)
        return result
    
    def get_stage_analysis(self) -> Dict:
        """Analyze stage performance"""
        if not self.stage_results:
            return {'status': 'no_data'}
        
        analysis = {
            'total_stages': len(self.stage_results),
            'stage_performance': {}
        }
        
        for result in self.stage_results:
            analysis['stage_performance'][result.stage.value] = {
                'compression_ratio': result.compression_ratio,
                'time_ms': result.time_ms,
                'size_reduction': result.input_size - result.output_size,
                'efficiency': result.compression_ratio / max(1, result.time_ms) * 1000
            }
        
        # Find most effective stage
        best_stage = max(self.stage_results, key=lambda x: x.compression_ratio)
        analysis['most_effective'] = {
            'stage': best_stage.stage.value,
            'ratio': best_stage.compression_ratio
        }
        
        # Find fastest stage
        fastest_stage = min(self.stage_results, key=lambda x: x.time_ms)
        analysis['fastest'] = {
            'stage': fastest_stage.stage.value,
            'time_ms': fastest_stage.time_ms
        }
        
        return analysis