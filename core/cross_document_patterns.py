"""
Cross-Document Pattern Mining
Finds patterns across multiple files for enhanced compression
"""

import hashlib
from typing import Dict, List, Tuple, Set, Optional
from collections import defaultdict, Counter
import re
import time
import pickle
import os

class CrossDocumentPatternMiner:
    """
    Mines patterns across multiple documents for superior compression
    """
    
    def __init__(self, cache_dir: str = "./pattern_cache"):
        self.global_patterns = {}  # Patterns found across documents
        self.document_patterns = defaultdict(set)  # Patterns per document
        self.pattern_documents = defaultdict(set)  # Documents per pattern
        self.pattern_frequency = Counter()  # Global frequency
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        
        # Pattern categories
        self.pattern_categories = {
            'imports': [],
            'functions': [],
            'classes': [],
            'error_handling': [],
            'logging': [],
            'validation': [],
            'api_endpoints': [],
            'test_patterns': [],
            'config_patterns': []
        }
        
        self.load_cache()
    
    def analyze_document_set(self, documents: Dict[str, str]) -> Dict:
        """
        Analyze a set of documents for cross-document patterns
        
        Args:
            documents: Dict of {filename: content}
        
        Returns:
            Analysis results with global patterns
        """
        print(f"\n🔍 Analyzing {len(documents)} documents for cross-document patterns...")
        
        # Step 1: Extract patterns from each document
        all_patterns = defaultdict(lambda: {'docs': set(), 'count': 0, 'size': 0})
        
        for doc_id, content in documents.items():
            doc_patterns = self._extract_document_patterns(content)
            
            for pattern, info in doc_patterns.items():
                all_patterns[pattern]['docs'].add(doc_id)
                all_patterns[pattern]['count'] += info['count']
                all_patterns[pattern]['size'] = len(pattern)
        
        # Step 2: Find patterns that appear in multiple documents
        cross_doc_patterns = {}
        for pattern, info in all_patterns.items():
            if len(info['docs']) >= 2:  # Pattern appears in 2+ documents
                pattern_id = self._generate_pattern_id(pattern)
                cross_doc_patterns[pattern_id] = {
                    'pattern': pattern,
                    'documents': list(info['docs']),
                    'total_occurrences': info['count'],
                    'document_count': len(info['docs']),
                    'size': info['size'],
                    'compression_value': info['size'] * info['count']
                }
                
                # Update global tracking
                self.global_patterns[pattern_id] = pattern
                for doc in info['docs']:
                    self.document_patterns[doc].add(pattern_id)
                    self.pattern_documents[pattern_id].add(doc)
                self.pattern_frequency[pattern_id] = info['count']
        
        # Step 3: Categorize patterns
        categorized = self._categorize_patterns(cross_doc_patterns)
        
        # Step 4: Calculate compression potential
        compression_stats = self._calculate_compression_potential(
            documents, cross_doc_patterns
        )
        
        # Save to cache
        self.save_cache()
        
        return {
            'cross_document_patterns': cross_doc_patterns,
            'pattern_categories': categorized,
            'compression_stats': compression_stats,
            'top_patterns': self._get_top_patterns(cross_doc_patterns, 10)
        }
    
    def _extract_document_patterns(self, content: str) -> Dict:
        """Extract patterns from a single document"""
        patterns = {}
        
        # Extract different pattern types
        extractors = [
            self._extract_imports,
            self._extract_functions,
            self._extract_classes,
            self._extract_error_handling,
            self._extract_api_patterns,
            self._extract_test_patterns
        ]
        
        for extractor in extractors:
            extracted = extractor(content)
            for pattern, count in extracted.items():
                if len(pattern) > 20:  # Minimum pattern size
                    patterns[pattern] = {'count': count, 'size': len(pattern)}
        
        return patterns
    
    def _extract_imports(self, content: str) -> Dict[str, int]:
        """Extract import patterns"""
        patterns = {}
        
        # Python imports
        import_blocks = re.findall(
            r'(?:^import .*$|^from .* import .*$)+', 
            content, 
            re.MULTILINE
        )
        
        for block in import_blocks:
            if block:
                patterns[block] = content.count(block)
        
        # JavaScript/TypeScript imports
        js_imports = re.findall(
            r"(?:import .* from ['\"].*['\"];?)+",
            content
        )
        
        for imp in js_imports:
            patterns[imp] = content.count(imp)
        
        return patterns
    
    def _extract_functions(self, content: str) -> Dict[str, int]:
        """Extract function patterns"""
        patterns = {}
        
        # Python functions
        func_pattern = r'def \w+\([^)]*\):[^\n]*\n(?:\s+.*\n)+'
        functions = re.findall(func_pattern, content)
        
        for func in functions:
            # Normalize whitespace for better matching
            normalized = re.sub(r'\s+', ' ', func)
            patterns[normalized] = content.count(func)
        
        # JavaScript/TypeScript functions
        js_func_pattern = r'(?:function \w+\([^)]*\)|const \w+ = \([^)]*\) =>)[^}]+}'
        js_functions = re.findall(js_func_pattern, content)
        
        for func in js_functions:
            normalized = re.sub(r'\s+', ' ', func)
            patterns[normalized] = content.count(func)
        
        return patterns
    
    def _extract_classes(self, content: str) -> Dict[str, int]:
        """Extract class patterns"""
        patterns = {}
        
        # Python classes
        class_pattern = r'class \w+[^:]*:\n(?:\s+.*\n)+'
        classes = re.findall(class_pattern, content)
        
        for cls in classes:
            normalized = re.sub(r'\s+', ' ', cls)
            patterns[normalized] = content.count(cls)
        
        # JavaScript/TypeScript classes
        js_class_pattern = r'class \w+[^{]*{[^}]+}'
        js_classes = re.findall(js_class_pattern, content)
        
        for cls in js_classes:
            normalized = re.sub(r'\s+', ' ', cls)
            patterns[normalized] = content.count(cls)
        
        return patterns
    
    def _extract_error_handling(self, content: str) -> Dict[str, int]:
        """Extract error handling patterns"""
        patterns = {}
        
        # Try-except/catch blocks
        try_patterns = [
            r'try:\n(?:\s+.*\n)+except[^:]*:\n(?:\s+.*\n)+',  # Python
            r'try\s*{[^}]+}\s*catch[^{]*{[^}]+}',  # JavaScript
        ]
        
        for pattern in try_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                normalized = re.sub(r'\s+', ' ', match)
                patterns[normalized] = content.count(match)
        
        # Error logging patterns
        error_logs = re.findall(
            r'(?:logger\.error|console\.error|log\.error)\([^)]+\)',
            content
        )
        
        for log in error_logs:
            patterns[log] = content.count(log)
        
        return patterns
    
    def _extract_api_patterns(self, content: str) -> Dict[str, int]:
        """Extract API endpoint patterns"""
        patterns = {}
        
        # REST API patterns
        api_patterns = [
            r'@app\.route\([^)]+\)[^{]+',  # Flask
            r'@router\.\w+\([^)]+\)[^{]+',  # FastAPI
            r'app\.\w+\([^)]+,[^)]+\)',  # Express
        ]
        
        for pattern in api_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                normalized = re.sub(r'\s+', ' ', match)
                patterns[normalized] = content.count(match)
        
        return patterns
    
    def _extract_test_patterns(self, content: str) -> Dict[str, int]:
        """Extract test patterns"""
        patterns = {}
        
        # Test patterns
        test_patterns = [
            r'def test_\w+\([^)]*\):[^\n]*\n(?:\s+.*\n)+',  # Python
            r'(?:test|it|describe)\([^)]+,[^}]+}\)',  # JavaScript
            r'assert\w*\([^)]+\)',  # Assertions
        ]
        
        for pattern in test_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                normalized = re.sub(r'\s+', ' ', match)
                patterns[normalized] = content.count(match)
        
        return patterns
    
    def _generate_pattern_id(self, pattern: str) -> str:
        """Generate unique ID for pattern"""
        return f"@cross_{hashlib.md5(pattern.encode()).hexdigest()[:8]}"
    
    def _categorize_patterns(self, patterns: Dict) -> Dict:
        """Categorize patterns by type"""
        categorized = defaultdict(list)
        
        for pattern_id, info in patterns.items():
            pattern = info['pattern']
            
            # Categorize based on content
            if 'import' in pattern or 'from' in pattern:
                categorized['imports'].append(pattern_id)
            elif 'def ' in pattern or 'function ' in pattern:
                categorized['functions'].append(pattern_id)
            elif 'class ' in pattern:
                categorized['classes'].append(pattern_id)
            elif 'try' in pattern or 'except' in pattern or 'catch' in pattern:
                categorized['error_handling'].append(pattern_id)
            elif 'logger' in pattern or 'console.' in pattern:
                categorized['logging'].append(pattern_id)
            elif '@app.route' in pattern or '@router' in pattern:
                categorized['api_endpoints'].append(pattern_id)
            elif 'test_' in pattern or 'assert' in pattern:
                categorized['test_patterns'].append(pattern_id)
            else:
                categorized['other'].append(pattern_id)
        
        return dict(categorized)
    
    def _calculate_compression_potential(self, documents: Dict[str, str], 
                                        patterns: Dict) -> Dict:
        """Calculate compression potential from cross-document patterns"""
        total_original = sum(len(content) for content in documents.values())
        
        # Calculate space saved by cross-document patterns
        space_saved = 0
        for pattern_id, info in patterns.items():
            # Save: (pattern_size * total_occurrences) - (ref_size * occurrences + pattern_size)
            pattern_size = info['size']
            occurrences = info['total_occurrences']
            ref_size = len(pattern_id)
            
            saved = (pattern_size * occurrences) - (ref_size * occurrences + pattern_size)
            space_saved += max(0, saved)
        
        compression_ratio = total_original / max(1, total_original - space_saved)
        
        return {
            'total_original_size': total_original,
            'space_saved': space_saved,
            'compression_ratio': compression_ratio,
            'pattern_count': len(patterns),
            'average_pattern_size': sum(p['size'] for p in patterns.values()) / max(1, len(patterns)),
            'average_pattern_frequency': sum(p['total_occurrences'] for p in patterns.values()) / max(1, len(patterns))
        }
    
    def _get_top_patterns(self, patterns: Dict, n: int = 10) -> List[Dict]:
        """Get top N patterns by compression value"""
        sorted_patterns = sorted(
            patterns.items(),
            key=lambda x: x[1]['compression_value'],
            reverse=True
        )
        
        return [
            {
                'id': pid,
                'preview': info['pattern'][:100] + '...' if len(info['pattern']) > 100 else info['pattern'],
                'documents': info['document_count'],
                'occurrences': info['total_occurrences'],
                'size': info['size'],
                'value': info['compression_value']
            }
            for pid, info in sorted_patterns[:n]
        ]
    
    def apply_cross_document_compression(self, content: str, doc_id: str) -> Tuple[str, Dict]:
        """
        Apply cross-document patterns to compress content
        
        Returns:
            Compressed content and pattern mappings
        """
        compressed = content
        applied_patterns = {}
        
        # Get patterns relevant to this document
        relevant_patterns = self.document_patterns.get(doc_id, set())
        
        # Apply global patterns
        for pattern_id in relevant_patterns:
            if pattern_id in self.global_patterns:
                pattern = self.global_patterns[pattern_id]
                if pattern in compressed:
                    compressed = compressed.replace(pattern, pattern_id)
                    applied_patterns[pattern_id] = pattern
        
        # Calculate compression
        original_size = len(content)
        compressed_size = len(compressed)
        dict_size = sum(len(p) for p in applied_patterns.values())
        
        return compressed, {
            'patterns': applied_patterns,
            'original_size': original_size,
            'compressed_size': compressed_size,
            'dictionary_size': dict_size,
            'compression_ratio': original_size / max(1, compressed_size + dict_size // len(self.pattern_documents.get(doc_id, [None])))
        }
    
    def merge_pattern_libraries(self, other_library: Dict) -> int:
        """Merge another pattern library into this one"""
        new_patterns = 0
        
        for pattern_id, pattern in other_library.items():
            if pattern_id not in self.global_patterns:
                self.global_patterns[pattern_id] = pattern
                new_patterns += 1
        
        return new_patterns
    
    def get_pattern_statistics(self) -> Dict:
        """Get statistics about cross-document patterns"""
        return {
            'total_patterns': len(self.global_patterns),
            'total_documents': len(self.document_patterns),
            'patterns_per_document': sum(len(patterns) for patterns in self.document_patterns.values()) / max(1, len(self.document_patterns)),
            'most_common_patterns': self.pattern_frequency.most_common(5),
            'largest_pattern': max((len(p), pid) for pid, p in self.global_patterns.items()) if self.global_patterns else (0, None),
            'categories': {cat: len(patterns) for cat, patterns in self.pattern_categories.items()}
        }
    
    def save_cache(self):
        """Save pattern cache to disk"""
        cache_file = os.path.join(self.cache_dir, 'cross_doc_patterns.pkl')
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump({
                    'global_patterns': self.global_patterns,
                    'document_patterns': dict(self.document_patterns),
                    'pattern_documents': dict(self.pattern_documents),
                    'pattern_frequency': dict(self.pattern_frequency),
                    'pattern_categories': self.pattern_categories
                }, f)
            print(f"✅ Saved {len(self.global_patterns)} cross-document patterns to cache")
        except Exception as e:
            print(f"❌ Failed to save cache: {e}")
    
    def load_cache(self):
        """Load pattern cache from disk"""
        cache_file = os.path.join(self.cache_dir, 'cross_doc_patterns.pkl')
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    data = pickle.load(f)
                    self.global_patterns = data.get('global_patterns', {})
                    self.document_patterns = defaultdict(set, data.get('document_patterns', {}))
                    self.pattern_documents = defaultdict(set, data.get('pattern_documents', {}))
                    self.pattern_frequency = Counter(data.get('pattern_frequency', {}))
                    self.pattern_categories = data.get('pattern_categories', self.pattern_categories)
                print(f"✅ Loaded {len(self.global_patterns)} cross-document patterns from cache")
            except Exception as e:
                print(f"❌ Failed to load cache: {e}")
    
    def optimize_for_codebase(self, root_dir: str, extensions: List[str] = None) -> Dict:
        """
        Optimize patterns for an entire codebase
        
        Args:
            root_dir: Root directory of codebase
            extensions: File extensions to analyze (e.g., ['.py', '.js'])
        """
        if extensions is None:
            extensions = ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs']
        
        documents = {}
        
        # Collect all files
        for root, dirs, files in os.walk(root_dir):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in files:
                if any(file.endswith(ext) for ext in extensions):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            if content:
                                doc_id = file_path.replace(root_dir, '').lstrip('/')
                                documents[doc_id] = content
                    except Exception as e:
                        print(f"Skipping {file_path}: {e}")
        
        print(f"📂 Found {len(documents)} files to analyze")
        
        # Analyze the codebase
        results = self.analyze_document_set(documents)
        
        # Calculate codebase-wide compression
        total_original = sum(len(content) for content in documents.values())
        total_compressed = 0
        
        for doc_id, content in documents.items():
            compressed, _ = self.apply_cross_document_compression(content, doc_id)
            total_compressed += len(compressed)
        
        results['codebase_stats'] = {
            'total_files': len(documents),
            'total_size': total_original,
            'compressed_size': total_compressed,
            'compression_ratio': total_original / max(1, total_compressed),
            'patterns_found': len(self.global_patterns)
        }
        
        return results