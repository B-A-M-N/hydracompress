#!/usr/bin/env python3
"""
Dynamic Retrieval System
Multi-strategy retrieval with intelligent ranking
"""

import re
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import asyncio
from collections import Counter
import numpy as np

@dataclass
class RetrievalResult:
    """Result from a retrieval strategy"""
    id: str
    content: str
    score: float
    strategy: str
    metadata: Dict[str, Any]

class DynamicRetrievalSystem:
    """
    Retrieves and ranks content based on query needs
    Uses multiple strategies and combines scores intelligently
    """
    
    def __init__(self):
        self.retrieval_history = []
        self.embedding_cache = {}
        
        # Strategy weights (can be adjusted based on query type)
        self.default_weights = {
            'semantic': 0.4,
            'keyword': 0.2,
            'structural': 0.2,
            'historical': 0.2
        }
    
    async def semantic_retrieval(self, query: str, corpus: Dict[str, str]) -> List[RetrievalResult]:
        """
        Semantic similarity based retrieval
        """
        results = []
        
        # Simple semantic scoring (in production, use embeddings)
        query_words = set(query.lower().split())
        
        for doc_id, content in corpus.items():
            # Extract meaningful tokens
            content_words = set(content.lower().split())
            
            # Calculate Jaccard similarity
            intersection = query_words & content_words
            union = query_words | content_words
            
            if union:
                similarity = len(intersection) / len(union)
            else:
                similarity = 0
            
            # Boost for semantic patterns
            if 'compress' in query.lower() and 'compress' in content.lower():
                similarity *= 1.5
            if 'pattern' in query.lower() and 'pattern' in content.lower():
                similarity *= 1.5
            
            results.append(RetrievalResult(
                id=doc_id,
                content=content,
                score=min(similarity, 1.0),
                strategy='semantic',
                metadata={'word_overlap': len(intersection)}
            ))
        
        # Return ALL results - weighted distribution will handle space allocation
        return sorted(results, key=lambda x: x.score, reverse=True)
    
    async def keyword_retrieval(self, query: str, corpus: Dict[str, str]) -> List[RetrievalResult]:
        """
        Exact keyword matching retrieval
        """
        results = []
        
        # Extract keywords from query
        keywords = re.findall(r'\b\w+\b', query.lower())
        keyword_counts = Counter(keywords)
        
        for doc_id, content in corpus.items():
            content_lower = content.lower()
            score = 0
            
            # Score based on keyword frequency
            for keyword, query_count in keyword_counts.items():
                content_count = content_lower.count(keyword)
                if content_count > 0:
                    # Normalize by document length
                    score += min(content_count / query_count, 2.0) / len(keywords)
            
            # Boost for exact phrase matches
            if query.lower() in content_lower:
                score *= 2.0
            
            results.append(RetrievalResult(
                id=doc_id,
                content=content,
                score=min(score, 1.0),
                strategy='keyword',
                metadata={'keywords_found': sum(1 for k in keywords if k in content_lower)}
            ))
        
        # Return ALL results - weighted distribution will handle space allocation
        return sorted(results, key=lambda x: x.score, reverse=True)
    
    async def structural_retrieval(self, query: str, corpus: Dict[str, str]) -> List[RetrievalResult]:
        """
        Structure-based retrieval (functions, classes, imports)
        """
        results = []
        
        # Determine what structures to look for
        looking_for = {
            'functions': 'function' in query.lower() or 'def' in query.lower(),
            'classes': 'class' in query.lower(),
            'imports': 'import' in query.lower(),
            'comments': 'comment' in query.lower() or 'documentation' in query.lower()
        }
        
        for doc_id, content in corpus.items():
            score = 0
            metadata = {}
            
            if looking_for['functions']:
                functions = re.findall(r'def\s+(\w+)', content)
                if functions:
                    score += 0.3
                    metadata['functions'] = functions[:5]
                    # Check if any function name is in query
                    for func in functions:
                        if func.lower() in query.lower():
                            score += 0.2
            
            if looking_for['classes']:
                classes = re.findall(r'class\s+(\w+)', content)
                if classes:
                    score += 0.3
                    metadata['classes'] = classes[:5]
                    # Check if any class name is in query
                    for cls in classes:
                        if cls.lower() in query.lower():
                            score += 0.2
            
            if looking_for['imports']:
                imports = re.findall(r'^(?:import|from)\s+[\w.]+', content, re.MULTILINE)
                if imports:
                    score += 0.2
                    metadata['imports'] = len(imports)
            
            if looking_for['comments']:
                comments = re.findall(r'#.*|""".*?"""|\'\'\'.*?\'\'\'', content, re.DOTALL)
                if comments:
                    score += 0.2
                    metadata['comments'] = len(comments)
            
            # General structure score
            if not any(looking_for.values()):
                # Look for general code structure
                structure_score = 0
                structure_score += len(re.findall(r'^def\s+', content, re.MULTILINE)) * 0.05
                structure_score += len(re.findall(r'^class\s+', content, re.MULTILINE)) * 0.05
                structure_score += len(re.findall(r'^import\s+', content, re.MULTILINE)) * 0.02
                score = min(structure_score, 1.0)
            
            results.append(RetrievalResult(
                id=doc_id,
                content=content,
                score=min(score, 1.0),
                strategy='structural',
                metadata=metadata
            ))
        
        # Return ALL results - weighted distribution will handle space allocation
        return sorted(results, key=lambda x: x.score, reverse=True)
    
    async def historical_retrieval(self, query: str, corpus: Dict[str, str]) -> List[RetrievalResult]:
        """
        Retrieval based on access history and patterns
        """
        results = []
        
        # Score based on access history (simulate with document properties)
        for doc_id, content in corpus.items():
            score = 0
            
            # Files that were recently accessed together
            if doc_id in self.retrieval_history:
                score += 0.3
            
            # Common file patterns (compression-related files score higher)
            if any(term in doc_id.lower() for term in ['compress', 'pattern', 'extract', 'dedupe']):
                score += 0.2
            
            # File size relevance (medium-sized files often most relevant)
            size = len(content)
            if 1000 < size < 10000:
                score += 0.2
            elif 500 < size < 1000:
                score += 0.1
            
            # Recent modifications (simulate with content hash)
            content_hash = hashlib.md5(content.encode()).hexdigest()
            if content_hash[0] in '0123':  # Simulate "recent" files
                score += 0.1
            
            results.append(RetrievalResult(
                id=doc_id,
                content=content,
                score=min(score, 1.0),
                strategy='historical',
                metadata={'size': size, 'in_history': doc_id in self.retrieval_history}
            ))
        
        # Return ALL results - weighted distribution will handle space allocation
        return sorted(results, key=lambda x: x.score, reverse=True)
    
    async def retrieve_relevant_context(self, query: str, corpus: Dict[str, str]) -> List[Dict]:
        """
        Multi-strategy retrieval with ranking
        Returns compressed results based on relevance
        """
        print(f"\n🔍 DYNAMIC RETRIEVAL FOR: '{query[:50]}...'")
        print("=" * 60)
        
        # Phase 1: Cast wide net with multiple strategies
        all_results = await asyncio.gather(
            self.semantic_retrieval(query, corpus),
            self.keyword_retrieval(query, corpus),
            self.structural_retrieval(query, corpus),
            self.historical_retrieval(query, corpus)
        )
        
        # Phase 2: Combine results
        candidates = {}
        
        for strategy_results in all_results:
            for result in strategy_results:
                if result.id not in candidates:
                    candidates[result.id] = {
                        'content': result.content,
                        'scores': {},
                        'metadata': {}
                    }
                candidates[result.id]['scores'][result.strategy] = result.score
                candidates[result.id]['metadata'][result.strategy] = result.metadata
        
        # Phase 3: Calculate combined scores
        for candidate_id, candidate in candidates.items():
            combined_score = 0
            for strategy, score in candidate['scores'].items():
                weight = self.default_weights.get(strategy, 0.1)
                combined_score += score * weight
            candidate['final_score'] = combined_score
            candidate['id'] = candidate_id
        
        # Phase 4: Rank and filter
        ranked = sorted(
            candidates.values(),
            key=lambda x: x['final_score'],
            reverse=True
        )
        
        # Phase 5: Adaptive compression based on rank - INCLUDE ALL ITEMS!
        compressed_results = []
        
        # Process ALL ranked items, not just top 50!
        for rank, item in enumerate(ranked):  # ALL ITEMS, not just [:50]
            # More aggressive compression for lower-ranked items
            if rank < 5:
                # Top 5: minimal compression (1.5x)
                compression_ratio = 1.5
                compression_type = 'minimal'
            elif rank < 15:
                # Top 15: light compression (3x)
                compression_ratio = 3
                compression_type = 'light'
            elif rank < 30:
                # Top 30: moderate compression (10x)
                compression_ratio = 10
                compression_type = 'moderate'
            elif rank < 60:
                # Top 60: heavy compression (25x)
                compression_ratio = 25
                compression_type = 'heavy'
            else:
                # Rest: ultra compression (100x) but STILL INCLUDED!
                compression_ratio = 100
                compression_type = 'ultra'
            
            # Apply compression (simplified)
            compressed = self.adaptive_compress(item['content'], compression_ratio)
            
            compressed_results.append({
                'id': item['id'],
                'compressed': compressed,
                'original_size': len(item['content']),
                'compressed_size': len(compressed),
                'compression_ratio': compression_ratio,
                'compression_type': compression_type,
                'score': item['final_score'],
                'scores': item['scores'],
                'metadata': item['metadata']
            })
        
        # Update retrieval history
        for result in compressed_results[:10]:
            if result['id'] not in self.retrieval_history:
                self.retrieval_history.append(result['id'])
        
        # Keep history limited
        self.retrieval_history = self.retrieval_history[-100:]
        
        # Print statistics
        print(f"📊 RETRIEVAL STATISTICS:")
        print(f"   Total candidates: {len(candidates)}")
        print(f"   Results returned: {len(compressed_results)}")
        
        if compressed_results:
            total_original = sum(r['original_size'] for r in compressed_results)
            total_compressed = sum(r['compressed_size'] for r in compressed_results)
            print(f"   Original size: {total_original:,} chars")
            print(f"   Compressed size: {total_compressed:,} chars")
            print(f"   Amplification: {total_original/total_compressed:.1f}x")
        
        return compressed_results
    
    def adaptive_compress(self, content: str, target_ratio: float) -> str:
        """
        Compress content to achieve target compression ratio
        """
        if target_ratio <= 1.5:
            # Minimal - just clean whitespace
            return re.sub(r'\s+', ' ', content).strip()
        
        elif target_ratio <= 10:
            # Moderate - keep structure
            lines = []
            for line in content.split('\n'):
                line = line.strip()
                if any(kw in line for kw in ['def ', 'class ', 'import ', 'return']):
                    lines.append(line)
            return '\n'.join(lines) if lines else content[:int(len(content)/target_ratio)]
        
        elif target_ratio <= 50:
            # Heavy - just signatures and key elements
            sigs = []
            sigs.extend(re.findall(r'^(?:def|class)\s+\w+[^\n]*', content, re.MULTILINE))
            if sigs:
                return '\n'.join(sigs[:10])
            return content[:max(50, int(len(content)/target_ratio))]
        
        else:
            # Ultra heavy (100x+) - minimal representation
            functions = re.findall(r'def\s+(\w+)', content)
            classes = re.findall(r'class\s+(\w+)', content)
            imports = len(re.findall(r'import |from ', content))
            
            summary_parts = []
            if imports > 0:
                summary_parts.append(f"{imports} imports")
            if classes:
                summary_parts.append(f"classes: {', '.join(classes[:5])}")
            if functions:
                summary_parts.append(f"functions: {', '.join(functions[:10])}")
            if not summary_parts:
                # Fallback for non-code files
                words = content.split()[:20]
                summary_parts.append(f"content: {' '.join(words)}")
            
            return "[" + "; ".join(summary_parts) + f"; {len(content)} chars total]"


# Test the retrieval system
if __name__ == "__main__":
    # Create test corpus
    test_corpus = {
        'compression.py': """
def compress_data(data):
    patterns = extract_patterns(data)
    return apply_compression(data, patterns)

def extract_patterns(data):
    # Find repeated sequences
    patterns = []
    for line in data:
        patterns.append(line)
    return patterns
""",
        'decompression.py': """
def decompress_data(compressed):
    patterns = load_patterns()
    return restore_original(compressed, patterns)
""",
        'utils.py': """
import os
import sys

def read_file(path):
    return open(path).read()
""",
        'main.py': """
from compression import compress_data
from decompression import decompress_data

def main():
    data = read_input()
    compressed = compress_data(data)
    print(f"Compressed to {len(compressed)} bytes")
"""
    }
    
    # Test retrieval
    retriever = DynamicRetrievalSystem()
    
    # Run async test
    async def test():
        query = "how to compress data with patterns"
        results = await retriever.retrieve_relevant_context(query, test_corpus)
        
        print("\n📋 TOP RESULTS:")
        print("-" * 40)
        for i, result in enumerate(results[:5], 1):
            print(f"\n{i}. {result['id']}")
            print(f"   Score: {result['score']:.3f}")
            print(f"   Compression: {result['compression_type']} ({result['compression_ratio']}x)")
            print(f"   Size: {result['original_size']} → {result['compressed_size']} chars")
            print(f"   Strategy scores: {result['scores']}")
    
    asyncio.run(test())