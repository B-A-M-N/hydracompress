#!/usr/bin/env python3
"""
Dynamic Context Manager - The Heart of HydraCompress
Manages context window optimization dynamically based on query relevance
"""

import hashlib
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import numpy as np
from collections import Counter

@dataclass
class ContentItem:
    """Represents a piece of content with relevance scoring"""
    filename: str
    content: str
    relevance: float
    size: int
    compression_level: str
    compressed: Optional[str] = None
    
class DynamicContextManager:
    """
    Manages context window optimization dynamically
    Compresses based on relevance to maximize effective context
    """
    
    def __init__(self, max_context: int = 128000):
        self.max_context = max_context
        self.compression_levels = {
            'critical': 1.5,     # Minimal compression for highly relevant
            'important': 5,      # Moderate compression
            'relevant': 20,      # Heavy compression
            'background': 100    # Maximum compression for context
        }
        
        # Track what's in context for debugging
        self.context_map = []
        
    def calculate_relevance(self, query: str, content: str) -> float:
        """
        Calculate relevance score between query and content
        """
        query_lower = query.lower()
        content_lower = content.lower()
        
        # Multiple scoring strategies
        scores = []
        
        # 1. Keyword matching
        query_words = set(query_lower.split())
        content_words = set(content_lower.split())
        if query_words:
            keyword_score = len(query_words & content_words) / len(query_words)
            scores.append(keyword_score)
        
        # 2. Exact phrase matching
        phrase_score = 0
        for phrase_len in [3, 2]:  # Check 3-word and 2-word phrases
            query_phrases = self._get_ngrams(query_lower, phrase_len)
            for phrase in query_phrases:
                if phrase in content_lower:
                    phrase_score = 1.0
                    break
            if phrase_score > 0:
                break
        scores.append(phrase_score)
        
        # 3. Function/class name matching
        if 'def ' in content or 'class ' in content:
            # Extract function and class names
            func_names = re.findall(r'def\s+(\w+)', content)
            class_names = re.findall(r'class\s+(\w+)', content)
            all_names = func_names + class_names
            
            name_score = 0
            for name in all_names:
                if name.lower() in query_lower:
                    name_score = 1.0
                    break
            scores.append(name_score)
        
        # 4. Import relevance (for Python)
        if 'import' in query_lower:
            import_score = 1.0 if 'import' in content_lower else 0.0
            scores.append(import_score)
        
        # 5. Comment/docstring relevance
        comments = re.findall(r'#.*|""".*?"""|\'\'\'.*?\'\'\'', content, re.DOTALL)
        comment_text = ' '.join(comments).lower()
        if comment_text and query_words:
            comment_score = len(set(comment_text.split()) & query_words) / len(query_words)
            scores.append(comment_score)
        
        # Combine scores with weights
        if scores:
            return sum(scores) / len(scores)
        return 0.0
    
    def _get_ngrams(self, text: str, n: int) -> List[str]:
        """Get n-grams from text"""
        words = text.split()
        return [' '.join(words[i:i+n]) for i in range(len(words)-n+1)]
    
    def compress_with_level(self, content: str, compression_ratio: float) -> str:
        """
        Compress content to achieve target compression ratio
        """
        if compression_ratio <= 1.5:
            # Minimal compression - just remove extra whitespace
            compressed = re.sub(r'\s+', ' ', content)
            compressed = re.sub(r'\n\s*\n', '\n', compressed)
            return compressed
        
        elif compression_ratio <= 5:
            # Moderate - remove comments and docstrings
            compressed = re.sub(r'#.*$', '', content, flags=re.MULTILINE)
            compressed = re.sub(r'""".*?"""', '"""..."""', compressed, flags=re.DOTALL)
            compressed = re.sub(r"'''.*?'''", "'''...'''", compressed, flags=re.DOTALL)
            compressed = re.sub(r'\s+', ' ', compressed)
            return compressed
        
        elif compression_ratio <= 20:
            # Heavy - extract signatures only
            lines = []
            for line in content.split('\n'):
                if any(keyword in line for keyword in ['def ', 'class ', 'import ', 'from ']):
                    lines.append(line.strip())
                elif line.strip().startswith('@'):  # Decorators
                    lines.append(line.strip())
            return '\n'.join(lines)
        
        else:
            # Maximum - just file structure
            structure = []
            
            # Get imports
            imports = re.findall(r'^(?:import|from)\s+[\w.]+', content, re.MULTILINE)
            if imports:
                structure.append(f"[{len(imports)} imports]")
            
            # Get classes
            classes = re.findall(r'^class\s+(\w+)', content, re.MULTILINE)
            if classes:
                structure.append(f"Classes: {', '.join(classes[:5])}")
                if len(classes) > 5:
                    structure.append(f"  ...and {len(classes)-5} more")
            
            # Get functions
            functions = re.findall(r'^def\s+(\w+)', content, re.MULTILINE)
            if functions:
                structure.append(f"Functions: {', '.join(functions[:5])}")
                if len(functions) > 5:
                    structure.append(f"  ...and {len(functions)-5} more")
            
            return '\n'.join(structure)
    
    def build_dynamic_context(self, query: str, files: Dict[str, str]) -> Tuple[str, Dict]:
        """
        Build context with dynamic compression based on relevance
        Returns: (context_string, metadata)
        """
        print(f"\n🎯 BUILDING DYNAMIC CONTEXT FOR QUERY: '{query[:50]}...'")
        print("=" * 60)
        
        # Score all content for relevance
        scored_items = []
        for filename, content in files.items():
            relevance = self.calculate_relevance(query, content)
            scored_items.append(ContentItem(
                filename=filename,
                content=content,
                relevance=relevance,
                size=len(content),
                compression_level='unknown'
            ))
        
        # Sort by relevance
        scored_items.sort(key=lambda x: x.relevance, reverse=True)
        
        # Build context with dynamic compression
        context_parts = []
        total_size = 0
        files_included = 0
        compression_stats = {
            'critical': 0,
            'important': 0,
            'relevant': 0,
            'background': 0
        }
        
        for item in scored_items:
            # Determine compression level based on relevance
            if item.relevance > 0.8:
                compression_level = 'critical'
            elif item.relevance > 0.6:
                compression_level = 'important'
            elif item.relevance > 0.4:
                compression_level = 'relevant'
            else:
                compression_level = 'background'
            
            item.compression_level = compression_level
            compression_ratio = self.compression_levels[compression_level]
            
            # Compress content
            compressed = self.compress_with_level(item.content, compression_ratio)
            item.compressed = compressed
            
            # Check if fits
            if total_size + len(compressed) <= self.max_context:
                context_parts.append(f"\n{'='*60}")
                context_parts.append(f"File: {item.filename}")
                context_parts.append(f"Relevance: {item.relevance:.2f} | Compression: {compression_level} ({compression_ratio}x)")
                context_parts.append(f"Original: {item.size} chars → Compressed: {len(compressed)} chars")
                context_parts.append('='*60)
                context_parts.append(compressed)
                
                total_size += len(compressed)
                files_included += 1
                compression_stats[compression_level] += 1
                
                # Track in context map
                self.context_map.append({
                    'filename': item.filename,
                    'relevance': item.relevance,
                    'compression_level': compression_level,
                    'original_size': item.size,
                    'compressed_size': len(compressed)
                })
            else:
                # Try more aggressive compression
                compressed = self.compress_with_level(item.content, 
                                                     self.compression_levels['background'])
                if total_size + len(compressed) <= self.max_context:
                    context_parts.append(f"\n{'='*60}")
                    context_parts.append(f"File: {item.filename} [ULTRA-COMPRESSED]")
                    context_parts.append('='*60)
                    context_parts.append(compressed)
                    
                    total_size += len(compressed)
                    files_included += 1
                    compression_stats['background'] += 1
                else:
                    break  # Context full
        
        # Build final context
        context = '\n'.join(context_parts)
        
        # Calculate amplification
        original_total = sum(item.size for item in scored_items[:files_included])
        amplification = original_total / total_size if total_size > 0 else 1
        
        # Print statistics
        print(f"📊 CONTEXT STATISTICS:")
        print(f"   Files included: {files_included}/{len(files)}")
        print(f"   Original size: {original_total:,} chars")
        print(f"   Compressed size: {total_size:,} chars")
        print(f"   Amplification: {amplification:.1f}x")
        print(f"\n📈 COMPRESSION DISTRIBUTION:")
        for level, count in compression_stats.items():
            if count > 0:
                print(f"   {level}: {count} files")
        
        metadata = {
            'query': query,
            'files_included': files_included,
            'total_files': len(files),
            'original_size': original_total,
            'compressed_size': total_size,
            'amplification': amplification,
            'compression_stats': compression_stats,
            'context_map': self.context_map
        }
        
        return context, metadata
    
    def get_context_summary(self) -> str:
        """Get a summary of what's in the current context"""
        if not self.context_map:
            return "No context built yet"
        
        summary = ["CURRENT CONTEXT MAP:"]
        summary.append("-" * 40)
        
        for item in self.context_map:
            ratio = item['original_size'] / item['compressed_size'] if item['compressed_size'] > 0 else 1
            summary.append(
                f"  {item['filename']}: "
                f"relevance={item['relevance']:.2f}, "
                f"compression={item['compression_level']} ({ratio:.1f}x)"
            )
        
        return '\n'.join(summary)


# Test the dynamic context manager
if __name__ == "__main__":
    # Create test files with varying relevance
    test_files = {
        'compression_engine.py': """
def compress_data(data):
    '''Main compression function'''
    patterns = extract_patterns(data)
    compressed = apply_compression(data, patterns)
    return compressed

def decompress_data(compressed):
    '''Decompression function'''
    return restore_from_compressed(compressed)
""",
        'pattern_extractor.py': """
def extract_patterns(content):
    '''Extract patterns for compression'''
    patterns = []
    # Find repeated sequences
    for line in content.split('\\n'):
        if line in patterns:
            continue
        patterns.append(line)
    return patterns
""",
        'utils.py': """
import os
import sys

def read_file(path):
    with open(path, 'r') as f:
        return f.read()

def write_file(path, content):
    with open(path, 'w') as f:
        f.write(content)
""",
        'unrelated.py': """
def calculate_fibonacci(n):
    if n <= 1:
        return n
    return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)

def print_hello():
    print("Hello World")
"""
    }
    
    # Test with compression-related query
    manager = DynamicContextManager(max_context=1000)  # Small context for testing
    
    query = "how does compression work with pattern extraction"
    context, metadata = manager.build_dynamic_context(query, test_files)
    
    print("\n" + "="*60)
    print("GENERATED CONTEXT:")
    print("="*60)
    print(context[:500] + "..." if len(context) > 500 else context)
    
    print("\n" + manager.get_context_summary())