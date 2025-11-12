#!/usr/bin/env python3
"""
Hybrid Compression + Retrieval System
Compression-first with smart retrieval for overflow
NOT full RAG - maintains HydraCompress identity
"""

import re
import hashlib
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from collections import defaultdict


@dataclass
class FileRelevance:
    """Track relevance scores for files"""
    filename: str
    keyword_score: float = 0.0
    structural_score: float = 0.0
    dependency_score: float = 0.0
    
    @property
    def total_score(self) -> float:
        return self.keyword_score + self.structural_score + self.dependency_score


class SignatureCompressor:
    """Compress to signatures only (ultra-light compression)"""
    
    def compress_to_signatures(self, files: Dict[str, str]) -> str:
        """Extract only signatures, no implementation"""
        
        signatures = []
        
        for filename, content in files.items():
            # Extract file signature
            file_sig = f"# === {filename} ==="
            
            # Extract imports (critical for understanding)
            imports = []
            for line in content.split('\n'):
                if line.strip().startswith(('import ', 'from ')):
                    imports.append(line.strip())
            
            # Extract class signatures only
            classes = re.findall(r'^class\s+(\w+)[^:]*:', content, re.MULTILINE)
            
            # Extract function signatures only  
            functions = re.findall(r'^def\s+(\w+)\([^)]*\)', content, re.MULTILINE)
            
            # Build compressed signature
            sig_parts = [file_sig]
            
            if imports:
                sig_parts.append("# Imports: " + ", ".join(imports[:3]))  # Top 3 imports
            
            if classes:
                sig_parts.append("# Classes: " + ", ".join(classes))
            
            if functions:
                sig_parts.append("# Functions: " + ", ".join(functions[:5]))  # Top 5 functions
            
            signatures.append('\n'.join(sig_parts))
        
        return '\n\n'.join(signatures)
    
    def calculate_signature_size(self, files: Dict[str, str]) -> int:
        """Calculate compressed signature size"""
        sig = self.compress_to_signatures(files)
        return len(sig)


class MinimalRetrieval:
    """Lightweight retrieval without embeddings"""
    
    def __init__(self):
        self.keyword_cache = {}
        self.structure_cache = {}
    
    def identify_relevant(self, query: str, files: Dict[str, str], 
                         max_files: int = 20) -> List[str]:
        """
        Identify relevant files based on query
        No embeddings, just smart heuristics
        """
        
        relevance_map = {}
        
        for filename, content in files.items():
            relevance = FileRelevance(filename)
            
            # 1. Keyword matching (fast)
            relevance.keyword_score = self._keyword_relevance(query, filename, content)
            
            # 2. Structural relevance (based on query type)
            relevance.structural_score = self._structural_relevance(query, filename, content)
            
            # 3. Dependency relevance (import graph)
            relevance.dependency_score = self._dependency_relevance(query, filename, content, files)
            
            relevance_map[filename] = relevance
        
        # Sort by total relevance
        sorted_files = sorted(
            relevance_map.items(),
            key=lambda x: x[1].total_score,
            reverse=True
        )
        
        # Return top N files
        return [f[0] for f in sorted_files[:max_files]]
    
    def _keyword_relevance(self, query: str, filename: str, content: str) -> float:
        """Score based on keyword matching"""
        
        # Extract keywords from query
        keywords = set(re.findall(r'\w+', query.lower()))
        
        # Remove common words
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}
        keywords -= stopwords
        
        score = 0.0
        
        # Filename match (highest weight)
        filename_lower = filename.lower()
        for keyword in keywords:
            if keyword in filename_lower:
                score += 10.0
        
        # Content match
        content_lower = content.lower()
        for keyword in keywords:
            # Count occurrences (capped)
            occurrences = min(content_lower.count(keyword), 10)
            score += occurrences * 0.5
        
        return score
    
    def _structural_relevance(self, query: str, filename: str, content: str) -> float:
        """Score based on structural patterns in query"""
        
        score = 0.0
        query_lower = query.lower()
        
        # Debug/Error queries
        if any(word in query_lower for word in ['debug', 'error', 'exception', 'bug', 'fix']):
            if 'try:' in content or 'except' in content:
                score += 5.0
            if 'raise ' in content or 'assert ' in content:
                score += 3.0
            if 'logging' in content or 'print(' in content:
                score += 2.0
        
        # Generation/Creation queries
        if any(word in query_lower for word in ['generate', 'create', 'build', 'make', 'new']):
            if 'def generate' in content or 'def create' in content:
                score += 5.0
            if '__init__' in content:
                score += 3.0
            if 'class ' in content:
                score += 2.0
        
        # Optimization queries
        if any(word in query_lower for word in ['optimize', 'performance', 'fast', 'speed']):
            if 'cache' in content.lower():
                score += 5.0
            if '@lru_cache' in content or 'memoize' in content:
                score += 3.0
        
        # Test queries
        if 'test' in query_lower:
            if 'test_' in filename.lower() or '/test' in filename:
                score += 10.0
            if 'assert' in content or 'unittest' in content:
                score += 5.0
        
        return score
    
    def _dependency_relevance(self, query: str, filename: str, content: str, 
                             all_files: Dict[str, str]) -> float:
        """Score based on import relationships"""
        
        score = 0.0
        
        # Extract what this file imports
        imports = re.findall(r'from\s+(\S+)|import\s+(\S+)', content)
        imported_modules = {imp[0] or imp[1] for imp in imports}
        
        # Check if query mentions any imported modules
        query_words = set(query.lower().split())
        for module in imported_modules:
            if any(word in module.lower() for word in query_words):
                score += 3.0
        
        # Check who imports this file (reverse dependency)
        module_name = filename.replace('.py', '').replace('/', '.')
        for other_file, other_content in all_files.items():
            if other_file != filename:
                if module_name in other_content or filename in other_content:
                    score += 1.0
        
        return score


class HydraCompressWithRetrieval:
    """
    Main hybrid system - compression first, retrieval for overflow
    """
    
    def __init__(self, token_budget: int = 30000):
        self.token_budget = token_budget
        self.compression_threshold = 50  # files
        self.detail_budget_ratio = 0.7  # 70% for detailed files
        self.overview_budget_ratio = 0.3  # 30% for overview
        
        # Import here to avoid circular dependency
        from core.compression_manifest import ManifestAwareCompressor
        self.compressor = ManifestAwareCompressor()
        self.signature_compressor = SignatureCompressor()
        self.retriever = MinimalRetrieval()
    
    def process_codebase(self, query: str, files: Dict[str, str]) -> Tuple[str, Dict]:
        """
        Process large codebase with hybrid approach
        
        Returns:
            Tuple of (formatted_output, metadata)
        """
        
        # Calculate budgets
        detail_budget = int(self.token_budget * self.detail_budget_ratio)
        overview_budget = int(self.token_budget * self.overview_budget_ratio)
        
        # Step 1: Create compressed overview of ALL files
        overview = self.signature_compressor.compress_to_signatures(files)
        overview_tokens = len(overview) / 4  # Rough estimate
        
        # Step 2: Identify relevant files for detailed inclusion
        relevant_files = self.retriever.identify_relevant(query, files)
        
        # Step 3: Calculate how many files we can include in detail
        files_for_detail = self._calculate_detail_capacity(
            files, relevant_files, detail_budget
        )
        
        # Step 4: Build the output
        output_parts = []
        
        # Add overview section
        output_parts.append(f"""# ===== CODEBASE OVERVIEW =====
# All {len(files)} files - signatures only
# Compressed to {overview_tokens:.0f} tokens

{overview}
""")
        
        # Add detailed section for relevant files
        if files_for_detail:
            detailed_dict = {f: files[f] for f in files_for_detail if f in files}
            
            # Use standard compression for detailed files
            detailed_compressed, manifest = self.compressor.compress_with_manifest(detailed_dict)
            
            output_parts.append(f"""
# ===== DETAILED IMPLEMENTATION =====
# {len(files_for_detail)} most relevant files for query: "{query}"
# Files included: {', '.join(files_for_detail)}

{detailed_compressed}
""")
        
        # Combine output
        final_output = '\n'.join(output_parts)
        
        # Metadata for debugging
        metadata = {
            'total_files': len(files),
            'overview_tokens': overview_tokens,
            'detailed_files': len(files_for_detail),
            'relevant_identified': len(relevant_files),
            'compression_ratio': len(str(files)) / len(final_output),
            'query': query
        }
        
        return final_output, metadata
    
    def _calculate_detail_capacity(self, all_files: Dict[str, str], 
                                  relevant_files: List[str],
                                  budget: int) -> List[str]:
        """Calculate how many relevant files fit in detail budget"""
        
        files_to_include = []
        current_size = 0
        
        for filename in relevant_files:
            if filename in all_files:
                file_size = len(all_files[filename])
                estimated_tokens = file_size / 4
                
                if current_size + estimated_tokens <= budget:
                    files_to_include.append(filename)
                    current_size += estimated_tokens
                else:
                    break  # Budget exhausted
        
        return files_to_include
    
    def process_with_categories(self, queries: List[str], files: Dict[str, str]) -> str:
        """
        Process with multiple query categories
        Useful for complex tasks
        """
        
        all_relevant = set()
        
        # Gather relevant files for all queries
        for query in queries:
            relevant = self.retriever.identify_relevant(query, files, max_files=10)
            all_relevant.update(relevant)
        
        # Build categorized output
        output = f"""# ===== MULTI-QUERY CODEBASE ANALYSIS =====
# Queries: {', '.join(queries)}
# Total files: {len(files)}
# Relevant files identified: {len(all_relevant)}

"""
        
        # Add overview
        overview = self.signature_compressor.compress_to_signatures(files)
        output += f"""# === OVERVIEW (All Files) ===
{overview}

"""
        
        # Add detailed sections per query
        for query in queries:
            relevant = self.retriever.identify_relevant(query, files, max_files=5)
            output += f"""# === DETAILED: {query} ===
# Most relevant files: {', '.join(relevant[:3])}

"""
            for filename in relevant[:3]:
                if filename in files:
                    output += f"# {filename}\n"
                    output += files[filename][:500] + "...\n\n"  # First 500 chars
        
        return output


def demo_hybrid_system():
    """Demonstrate the hybrid compression + retrieval system"""
    
    print("🚀 HYBRID COMPRESSION + RETRIEVAL DEMO")
    print("=" * 70)
    
    # Create test codebase
    test_files = {
        'models/user.py': """class User:
    def __init__(self, name):
        self.name = name
    
    def validate(self):
        return len(self.name) > 0
""",
        'models/product.py': """class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price
""",
        'services/auth.py': """import hashlib
from models.user import User

def authenticate(username, password):
    try:
        user = User(username)
        if user.validate():
            return True
    except Exception as e:
        print(f"Auth error: {e}")
    return False
""",
        'utils/cache.py': """from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_data(key):
    return expensive_operation(key)
""",
        'tests/test_auth.py': """import unittest
from services.auth import authenticate

class TestAuth(unittest.TestCase):
    def test_authenticate(self):
        assert authenticate('user', 'pass')
"""
    }
    
    # Test queries
    queries = [
        "debug authentication error",
        "optimize cache performance",
        "test user validation"
    ]
    
    hybrid = HydraCompressWithRetrieval(token_budget=1000)
    
    for query in queries:
        print(f"\n📝 Query: '{query}'")
        print("-" * 50)
        
        output, metadata = hybrid.process_codebase(query, test_files)
        
        print(f"Files identified as relevant: {metadata['detailed_files']}")
        print(f"Compression ratio: {metadata['compression_ratio']:.2f}x")
        print(f"Overview tokens: {metadata['overview_tokens']:.0f}")
        
        # Show first part of output
        print("\nOutput preview:")
        print(output[:500] + "...")
    
    print("\n✅ Hybrid system successfully combines compression with retrieval!")


if __name__ == "__main__":
    demo_hybrid_system()