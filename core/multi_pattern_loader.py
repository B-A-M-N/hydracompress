import re
#!/usr/bin/env python3
"""
Multi-pattern loader - finds and loads MULTIPLE patterns
Not just 1 pattern!
"""

import os
import json
import pickle
from typing import Dict, List, Set
from pathlib import Path

class MultiPatternLoader:
    """
    Load and manage multiple patterns for compression
    """
    
    def __init__(self, cache_dir: str = "pattern_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.patterns = {}
        self.pattern_stats = {}
        
    def scan_for_patterns(self, directory: str = ".") -> Dict[str, Dict]:
        """
        Scan directory for Python files and extract patterns
        """
        patterns = {
            'imports': {},
            'functions': {},
            'classes': {},
            'comments': {},
            'strings': {},
            'variables': {},
            'loops': {},
            'conditions': {}
        }
        
        py_files = list(Path(directory).rglob("*.py"))
        print(f"📂 Scanning {len(py_files)} Python files for patterns...")
        
        for py_file in py_files[:100]:  # Limit to 100 files for speed
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract different pattern types
                self._extract_imports(content, patterns['imports'])
                self._extract_functions(content, patterns['functions'])
                self._extract_classes(content, patterns['classes'])
                self._extract_comments(content, patterns['comments'])
                self._extract_loops(content, patterns['loops'])
                
            except Exception as e:
                continue
        
        # Count patterns
        total_patterns = sum(len(p) for p in patterns.values())
        print(f"✅ Found {total_patterns} total patterns:")
        for ptype, pdict in patterns.items():
            if pdict:
                print(f"   • {ptype}: {len(pdict)} unique patterns")
        
        return patterns
    
    def _extract_imports(self, content: str, pattern_dict: Dict):
        """Extract import patterns"""
        import re
        imports = re.findall(r'^(import\s+[^\n]+|from\s+[^\n]+import\s+[^\n]+)$', content, re.MULTILINE)
        for imp in imports:
            pattern_dict[imp] = pattern_dict.get(imp, 0) + 1
    
    def _extract_functions(self, content: str, pattern_dict: Dict):
        """Extract function signatures"""
        import re
        functions = re.findall(r'^(def\s+\w+\s*\([^)]*\):)$', content, re.MULTILINE)
        for func in functions:
            pattern_dict[func] = pattern_dict.get(func, 0) + 1
    
    def _extract_classes(self, content: str, pattern_dict: Dict):
        """Extract class definitions"""
        import re
        classes = re.findall(r'^(class\s+\w+[^:]*:)$', content, re.MULTILINE)
        for cls in classes:
            pattern_dict[cls] = pattern_dict.get(cls, 0) + 1
    
    def _extract_comments(self, content: str, pattern_dict: Dict):
        """Extract comment patterns"""
        import re
        comments = re.findall(r'^(\s*#[^\n]+)$', content, re.MULTILINE)
        for comment in comments:
            # Normalize common comments
            if any(x in comment.lower() for x in ['todo', 'fixme', 'hack', 'note']):
                pattern_dict[comment.strip()] = pattern_dict.get(comment.strip(), 0) + 1
    
    def _extract_loops(self, content: str, pattern_dict: Dict):
        """Extract loop patterns"""
        import re
        loops = re.findall(r'^(\s*for\s+\w+\s+in\s+[^:]+:)$', content, re.MULTILINE)
        for loop in loops:
            pattern_dict[loop.strip()] = pattern_dict.get(loop.strip(), 0) + 1
    
    def get_top_patterns(self, patterns: Dict[str, Dict], top_n: int = 100) -> List[tuple]:
        """
        Get the most frequent patterns across all categories
        """
        all_patterns = []
        
        for category, pattern_dict in patterns.items():
            for pattern, count in pattern_dict.items():
                if count >= 2:  # Only patterns that appear 2+ times
                    all_patterns.append((pattern, count, category))
        
        # Sort by frequency
        all_patterns.sort(key=lambda x: x[1], reverse=True)
        
        return all_patterns[:top_n]
    
    def save_patterns(self, patterns: Dict, filename: str = "patterns.json"):
        """Save patterns to cache"""
        cache_file = self.cache_dir / filename
        
        # Convert to serializable format
        serializable = {}
        for category, pattern_dict in patterns.items():
            # Only save patterns that appear 2+ times
            serializable[category] = {
                p: c for p, c in pattern_dict.items() 
                if c >= 2
            }
        
        with open(cache_file, 'w') as f:
            json.dump(serializable, f, indent=2)
        
        print(f"💾 Saved patterns to {cache_file}")
    
    def load_patterns(self, filename: str = "patterns.json") -> Dict:
        """Load patterns from cache"""
        cache_file = self.cache_dir / filename
        
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                patterns = json.load(f)
            
            total = sum(len(p) for p in patterns.values())
            print(f"📦 Loaded {total} patterns from cache")
            return patterns
        else:
            print(f"⚠️ No pattern cache found at {cache_file}")
            return {}
    
    def build_pattern_index(self, patterns: Dict) -> Dict[str, str]:
        """
        Build pattern index for compression
        Returns: pattern_id -> pattern_text mapping
        """
        pattern_index = {}
        pattern_id = 0
        
        # Get top patterns
        top_patterns = self.get_top_patterns(patterns, top_n=1000)
        
        for pattern_text, count, category in top_patterns:
            pattern_id += 1
            pattern_key = f"@{category.upper()[:3]}{pattern_id:04d}"
            pattern_index[pattern_key] = pattern_text
        
        print(f"📑 Built index with {len(pattern_index)} patterns")
        return pattern_index


# Test the multi-pattern loader
if __name__ == "__main__":
    loader = MultiPatternLoader()
    
    print("MULTI-PATTERN LOADER TEST")
    print("=" * 60)
    
    # Scan current directory
    patterns = loader.scan_for_patterns(".")
    
    # Get top patterns
    top_patterns = loader.get_top_patterns(patterns, top_n=20)
    
    print(f"\n📊 Top 20 Most Frequent Patterns:")
    print("-" * 60)
    for i, (pattern, count, category) in enumerate(top_patterns, 1):
        # Truncate long patterns for display
        display_pattern = pattern[:60] + "..." if len(pattern) > 60 else pattern
        print(f"{i:2}. [{category:10s}] ({count:3d}x) {display_pattern}")
    
    # Save patterns
    loader.save_patterns(patterns)
    
    # Build index
    pattern_index = loader.build_pattern_index(patterns)
    
    print(f"\n✅ Pattern loading complete!")
    print(f"   Total categories: {len(patterns)}")
    print(f"   Total unique patterns: {sum(len(p) for p in patterns.values())}")
    print(f"   Patterns in index: {len(pattern_index)}")