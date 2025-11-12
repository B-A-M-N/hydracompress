"""
Dynamic Cross-Document Pattern Extractor for HydraCompress
Scales extraction based on content characteristics
"""

import re
from typing import Dict, List, Tuple, Set, Optional
from collections import Counter
import hashlib
import logging
import math

class DynamicCrossDocumentExtractor:
    """
    Dynamically scales pattern extraction based on:
    - File count and sizes
    - Content similarity
    - Code complexity
    - Pattern density
    """
    
    def __init__(self):
        self.logger = logging.getLogger('DynamicCrossDoc')
        self.pattern_registry = {}
        
        # Base thresholds (will be adjusted dynamically)
        self.base_thresholds = {
            'min_pattern_length': 20,
            'min_occurrences': 2,
            'min_documents': 2,
            'similarity_threshold': 0.8,
        }
        
        # Dynamic scaling factors
        self.scaling_factors = {
            'file_count_factor': 1.0,
            'content_similarity_factor': 1.0,
            'complexity_factor': 1.0,
            'size_factor': 1.0,
        }
    
    def extract_patterns_dynamic(self, documents: List[Tuple[str, str]]) -> Tuple[Dict, Dict]:
        """
        Extract patterns with dynamic scaling based on content
        
        Returns:
            (patterns, extraction_metadata)
        """
        
        self.logger.info(f"Dynamic extraction for {len(documents)} documents")
        
        # 1. Analyze content characteristics
        characteristics = self._analyze_content_characteristics(documents)
        
        # 2. Calculate dynamic thresholds
        dynamic_thresholds = self._calculate_dynamic_thresholds(characteristics)
        
        # 3. Extract patterns with dynamic thresholds
        patterns = self._extract_with_dynamic_thresholds(documents, dynamic_thresholds)
        
        # 4. Apply adaptive filtering
        filtered_patterns = self._adaptive_pattern_filtering(patterns, characteristics)
        
        # 5. Optimize pattern selection
        optimized_patterns = self._optimize_pattern_selection(filtered_patterns, characteristics)
        
        metadata = {
            'documents_analyzed': len(documents),
            'total_size': characteristics['total_size'],
            'avg_similarity': characteristics['avg_similarity'],
            'thresholds_used': dynamic_thresholds,
            'patterns_found': len(optimized_patterns),
            'compression_potential': self._estimate_compression_potential(optimized_patterns)
        }
        
        self.logger.info(f"✅ Dynamic extraction found {len(optimized_patterns)} patterns")
        self.logger.info(f"   Compression potential: {metadata['compression_potential']:.1f}x")
        
        return optimized_patterns, metadata
    
    def _analyze_content_characteristics(self, documents: List[Tuple[str, str]]) -> Dict:
        """Analyze characteristics of the document set"""
        
        total_size = sum(len(content) for _, content in documents)
        sizes = [len(content) for _, content in documents]
        
        # Calculate size variance
        avg_size = total_size / len(documents) if documents else 0
        size_variance = math.sqrt(sum((s - avg_size) ** 2 for s in sizes) / len(sizes)) if sizes else 0
        
        # Analyze code complexity
        complexity_scores = []
        for _, content in documents:
            complexity = self._calculate_complexity(content)
            complexity_scores.append(complexity)
        
        avg_complexity = sum(complexity_scores) / len(complexity_scores) if complexity_scores else 0
        
        # Calculate content similarity
        similarity_scores = self._calculate_similarity_matrix(documents)
        avg_similarity = sum(similarity_scores) / len(similarity_scores) if similarity_scores else 0
        
        # Detect file types
        file_types = self._detect_file_types(documents)
        
        # Pattern density estimation
        pattern_density = self._estimate_pattern_density(documents)
        
        return {
            'total_size': total_size,
            'avg_size': avg_size,
            'size_variance': size_variance,
            'size_ratio': max(sizes) / min(sizes) if sizes and min(sizes) > 0 else 1,
            'avg_complexity': avg_complexity,
            'avg_similarity': avg_similarity,
            'file_types': file_types,
            'pattern_density': pattern_density,
            'document_count': len(documents),
            'is_homogeneous': size_variance < avg_size * 0.3,  # Files are similar in size
            'is_similar': avg_similarity > 0.6,  # Files are similar in content
        }
    
    def _calculate_complexity(self, content: str) -> float:
        """Calculate code complexity score"""
        
        lines = content.split('\n')
        
        # Factors that increase complexity
        complexity = 0.0
        
        # Nesting depth
        max_indent = 0
        for line in lines:
            if line.strip():
                indent = len(line) - len(line.lstrip())
                max_indent = max(max_indent, indent)
        
        complexity += max_indent / 4  # Assume 4-space indents
        
        # Control flow complexity
        control_flow = ['if', 'for', 'while', 'try', 'except', 'elif', 'else']
        for keyword in control_flow:
            complexity += content.count(f' {keyword} ') * 0.5
        
        # Function/class count
        complexity += content.count('def ') * 2
        complexity += content.count('class ') * 3
        
        # Line count factor
        complexity += len(lines) / 100
        
        # Normalize to 0-10 scale
        return min(10, complexity / 10)
    
    def _calculate_similarity_matrix(self, documents: List[Tuple[str, str]]) -> List[float]:
        """Calculate pairwise similarity between documents"""
        
        if len(documents) < 2:
            return [1.0]
        
        similarities = []
        
        # Enhanced similarity detection for code files
        for i in range(len(documents)):
            for j in range(i + 1, len(documents)):
                _, content1 = documents[i]
                _, content2 = documents[j]
                
                # Multiple similarity metrics
                
                # 1. Token-based similarity (words)
                tokens1 = set(content1.split())
                tokens2 = set(content2.split())
                token_sim = len(tokens1 & tokens2) / len(tokens1 | tokens2) if tokens1 | tokens2 else 0
                
                # 2. Line-based similarity (more accurate for code)
                lines1 = set(line.strip() for line in content1.split('\n') if line.strip())
                lines2 = set(line.strip() for line in content2.split('\n') if line.strip())
                line_sim = len(lines1 & lines2) / len(lines1 | lines2) if lines1 | lines2 else 0
                
                # 3. Structure similarity (imports, functions, classes)
                imports1 = set(re.findall(r'^(?:import|from)\s+.+$', content1, re.MULTILINE))
                imports2 = set(re.findall(r'^(?:import|from)\s+.+$', content2, re.MULTILINE))
                import_sim = len(imports1 & imports2) / max(1, len(imports1 | imports2))
                
                funcs1 = set(re.findall(r'def\s+(\w+)', content1))
                funcs2 = set(re.findall(r'def\s+(\w+)', content2))
                func_sim = len(funcs1 & funcs2) / max(1, len(funcs1 | funcs2))
                
                # Weighted average (line similarity is most important for code)
                similarity = (
                    token_sim * 0.2 +
                    line_sim * 0.5 +
                    import_sim * 0.15 +
                    func_sim * 0.15
                )
                
                similarities.append(similarity)
        
        return similarities
    
    def _detect_file_types(self, documents: List[Tuple[str, str]]) -> Dict:
        """Detect types of files (test, config, main code, etc.)"""
        
        types = {
            'test_files': 0,
            'config_files': 0,
            'main_files': 0,
            'utility_files': 0,
            'class_files': 0,
        }
        
        for filename, content in documents:
            filename_lower = filename.lower()
            
            if 'test' in filename_lower:
                types['test_files'] += 1
            elif 'config' in filename_lower or 'settings' in filename_lower:
                types['config_files'] += 1
            elif 'main' in filename_lower or '__main__' in content:
                types['main_files'] += 1
            elif 'util' in filename_lower or 'helper' in filename_lower:
                types['utility_files'] += 1
            elif content.count('class ') > 3:
                types['class_files'] += 1
        
        return types
    
    def _estimate_pattern_density(self, documents: List[Tuple[str, str]]) -> float:
        """Estimate how pattern-rich the content is"""
        
        # Quick sampling approach
        sample_patterns = 0
        sample_size = 0
        
        for _, content in documents[:5]:  # Sample first 5 files
            lines = content.split('\n')
            
            # Count potential patterns
            for i in range(len(lines) - 1):
                line = lines[i].strip()
                if len(line) > 20:
                    # Check if this line appears elsewhere
                    if content.count(line) > 1:
                        sample_patterns += 1
            
            sample_size += len(lines)
        
        # Return patterns per 100 lines
        return (sample_patterns / sample_size * 100) if sample_size > 0 else 0
    
    def _calculate_dynamic_thresholds(self, characteristics: Dict) -> Dict:
        """Calculate dynamic thresholds based on content characteristics"""
        
        thresholds = self.base_thresholds.copy()
        
        # Adjust based on document count
        doc_count = characteristics['document_count']
        if doc_count > 20:
            # More files = can be more selective
            thresholds['min_occurrences'] = 4
            thresholds['min_documents'] = max(3, doc_count // 7)
        elif doc_count > 10:
            thresholds['min_occurrences'] = 3
            thresholds['min_documents'] = max(2, doc_count // 10)
        elif doc_count < 5:
            # Few files = be less selective
            thresholds['min_occurrences'] = 2
            thresholds['min_documents'] = 2
        
        # STRONGER similarity-based adjustment
        avg_similarity = characteristics.get('avg_similarity', 0)
        if avg_similarity > 0.7:  # Very similar
            # Much lower thresholds for similar content
            thresholds['min_pattern_length'] = 12
            thresholds['similarity_threshold'] = 0.6
            thresholds['min_occurrences'] = max(2, thresholds['min_occurrences'] - 1)
        elif avg_similarity > 0.4:  # Moderately similar
            thresholds['min_pattern_length'] = 15
            thresholds['similarity_threshold'] = 0.7
        elif characteristics['is_similar']:  # Somewhat similar
            thresholds['min_pattern_length'] = 18
            thresholds['similarity_threshold'] = 0.75
        else:
            # Diverse files = patterns less likely
            thresholds['min_pattern_length'] = 25
            thresholds['similarity_threshold'] = 0.85
        
        # Adjust based on complexity
        avg_complexity = characteristics['avg_complexity']
        if avg_complexity > 7:
            # Complex code = longer patterns needed
            thresholds['min_pattern_length'] = min(30, thresholds['min_pattern_length'] + 5)
        elif avg_complexity < 3:
            # Simple code = shorter patterns OK
            thresholds['min_pattern_length'] = max(10, thresholds['min_pattern_length'] - 5)
        
        # Adjust based on size
        avg_size = characteristics['avg_size']
        if avg_size > 10000:
            # Large files = can afford to be selective
            thresholds['min_occurrences'] = min(4, thresholds['min_occurrences'] + 1)
            thresholds['min_pattern_length'] = min(30, thresholds['min_pattern_length'] + 3)
        elif avg_size < 1000:
            # Small files = need to capture more
            thresholds['min_occurrences'] = max(2, thresholds['min_occurrences'] - 1)
            thresholds['min_pattern_length'] = max(10, thresholds['min_pattern_length'] - 3)
        
        # Adjust based on pattern density
        if characteristics['pattern_density'] > 5:
            # High pattern density = be selective
            thresholds['min_occurrences'] = 3
        elif characteristics['pattern_density'] < 1:
            # Low pattern density = capture more
            thresholds['min_occurrences'] = 2
            thresholds['min_pattern_length'] = 15
        
        self.logger.info(f"Dynamic thresholds: {thresholds}")
        
        return thresholds
    
    def _extract_with_dynamic_thresholds(self, documents: List[Tuple[str, str]], 
                                        thresholds: Dict) -> Dict:
        """Extract patterns using dynamic thresholds"""
        
        patterns = {}
        
        # Build pattern candidates
        pattern_candidates = Counter()
        pattern_docs = {}
        
        for filename, content in documents:
            # Extract lines
            lines = content.split('\n')
            
            # Single lines
            for line in lines:
                line = line.strip()
                if len(line) >= thresholds['min_pattern_length']:
                    pattern_candidates[line] += 1
                    if line not in pattern_docs:
                        pattern_docs[line] = set()
                    pattern_docs[line].add(filename)
            
            # 2-line blocks
            for i in range(len(lines) - 1):
                block = '\n'.join(lines[i:i+2])
                if len(block) >= thresholds['min_pattern_length'] * 1.5:
                    pattern_candidates[block] += 1
                    if block not in pattern_docs:
                        pattern_docs[block] = set()
                    pattern_docs[block].add(filename)
            
            # 3-line blocks
            for i in range(len(lines) - 2):
                block = '\n'.join(lines[i:i+3])
                if len(block) >= thresholds['min_pattern_length'] * 2:
                    pattern_candidates[block] += 1
                    if block not in pattern_docs:
                        pattern_docs[block] = set()
                    pattern_docs[block].add(filename)
        
        # Filter by thresholds
        pattern_id = 0
        for pattern_text, count in pattern_candidates.items():
            if (count >= thresholds['min_occurrences'] and 
                len(pattern_docs.get(pattern_text, [])) >= thresholds['min_documents']):
                
                pattern_hash = hashlib.md5(pattern_text.encode()).hexdigest()[:6]
                pattern_key = f"@dyn_{pattern_hash}"
                
                patterns[pattern_key] = {
                    'pattern': pattern_text,
                    'count': count,
                    'documents': len(pattern_docs[pattern_text]),
                    'doc_list': list(pattern_docs[pattern_text])[:5],
                    'length': len(pattern_text),
                    'type': self._classify_pattern(pattern_text)
                }
                pattern_id += 1
        
        return patterns
    
    def _classify_pattern(self, pattern_text: str) -> str:
        """Classify the type of pattern"""
        
        if 'import' in pattern_text:
            return 'import'
        elif 'def ' in pattern_text:
            return 'function'
        elif 'class ' in pattern_text:
            return 'class'
        elif 'try:' in pattern_text or 'except' in pattern_text:
            return 'error_handling'
        elif 'if ' in pattern_text:
            return 'conditional'
        elif 'for ' in pattern_text or 'while ' in pattern_text:
            return 'loop'
        elif '"""' in pattern_text or "'''" in pattern_text:
            return 'docstring'
        elif '#' in pattern_text:
            return 'comment'
        else:
            return 'code_block'
    
    def _adaptive_pattern_filtering(self, patterns: Dict, characteristics: Dict) -> Dict:
        """Apply adaptive filtering based on content characteristics"""
        
        filtered = {}
        
        # Calculate value score for each pattern
        for pattern_key, pattern_info in patterns.items():
            # Base score
            score = 0
            
            # Frequency score
            score += pattern_info['count'] * 10
            
            # Document spread score
            score += pattern_info['documents'] * 20
            
            # Length score (longer patterns save more)
            score += pattern_info['length'] / 10
            
            # Type-based scoring
            type_scores = {
                'import': 30,  # High value - common across files
                'function': 25,
                'class': 25,
                'error_handling': 20,
                'loop': 15,
                'conditional': 15,
                'docstring': 10,
                'comment': 5,
                'code_block': 15
            }
            score += type_scores.get(pattern_info['type'], 10)
            
            # Adjust based on characteristics
            if characteristics['is_similar']:
                # Similar files = patterns more valuable
                score *= 1.2
            
            if characteristics['avg_complexity'] > 5:
                # Complex code = structural patterns more valuable
                if pattern_info['type'] in ['function', 'class', 'error_handling']:
                    score *= 1.5
            
            pattern_info['value_score'] = score
            
            # Filter based on adaptive threshold
            min_score = 50  # Base threshold
            
            # Adjust threshold based on pattern density
            if characteristics['pattern_density'] > 5:
                min_score = 75  # Be more selective
            elif characteristics['pattern_density'] < 2:
                min_score = 30  # Be less selective
            
            if score >= min_score:
                filtered[pattern_key] = pattern_info
        
        return filtered
    
    def _optimize_pattern_selection(self, patterns: Dict, characteristics: Dict) -> Dict:
        """Optimize pattern selection for maximum compression benefit"""
        
        # Sort by value score
        sorted_patterns = sorted(
            patterns.items(),
            key=lambda x: x[1]['value_score'],
            reverse=True
        )
        
        optimized = {}
        total_savings = 0
        pattern_budget = self._calculate_pattern_budget(characteristics)
        
        for pattern_key, pattern_info in sorted_patterns:
            # Calculate savings
            savings = (pattern_info['length'] * (pattern_info['count'] - 1) - 
                      len(pattern_key) * pattern_info['count'])
            
            if savings > 0 and len(optimized) < pattern_budget:
                optimized[pattern_key] = pattern_info
                optimized[pattern_key]['savings'] = savings
                total_savings += savings
        
        self.logger.info(f"Optimized to {len(optimized)} patterns, saving {total_savings:,} chars")
        
        return optimized
    
    def _calculate_pattern_budget(self, characteristics: Dict) -> int:
        """Calculate how many patterns to keep based on content"""
        
        base_budget = 100
        
        # Adjust based on document count
        doc_factor = min(3, characteristics['document_count'] / 10)
        budget = int(base_budget * doc_factor)
        
        # Adjust based on total size
        size_mb = characteristics['total_size'] / (1024 * 1024)
        if size_mb > 1:
            budget = int(budget * 1.5)
        elif size_mb < 0.1:
            budget = int(budget * 0.7)
        
        # Adjust based on pattern density
        if characteristics['pattern_density'] > 5:
            budget = int(budget * 1.3)
        
        # Cap at reasonable limits
        return min(500, max(50, budget))
    
    def _estimate_compression_potential(self, patterns: Dict) -> float:
        """Estimate the compression ratio achievable with these patterns"""
        
        if not patterns:
            return 1.0
        
        total_original = sum(p['length'] * p['count'] for p in patterns.values())
        total_compressed = sum(len(k) * p['count'] + p['length'] for k, p in patterns.items())
        
        if total_compressed == 0:
            return 1.0
        
        return total_original / total_compressed