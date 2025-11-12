#!/usr/bin/env python3
"""
Macro-based compression that NEVER expands patterns inline
Keeps patterns as macro references for the LLM
"""

import re
import ast
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import Counter

@dataclass
class Macro:
    """A macro definition"""
    id: str           # @L1, @M1, etc
    pattern: str      # The actual code pattern
    count: int        # Occurrences
    tokens_saved: int # Tokens saved by using macro
    category: str     # 'line', 'method', 'block', etc

class MacroCompressor:
    """
    Compress using macros that are NEVER expanded inline
    """
    
    def __init__(self):
        self.macro_counter = 0
        self.macros = {}
        self.macro_map = {}  # pattern -> macro_id
        
    def extract_macros(self, content: str, min_occurrences: int = 2) -> Dict[str, Macro]:
        """
        Extract patterns and create macros
        Returns macro dictionary (NOT expanded content)
        """
        macros = {}
        
        # 1. Extract common lines
        lines = content.split('\n')
        line_counts = Counter(lines)
        
        for line, count in line_counts.items():
            if count >= min_occurrences and len(line) > 20:
                # Skip imports and comments
                if line.strip().startswith(('import ', 'from ', '#')):
                    continue
                    
                macro_id = f"@L{self.macro_counter}"
                self.macro_counter += 1
                
                # Calculate tokens saved (macro ref is ~2 tokens)
                tokens_saved = (len(line) // 4) * count - 2 * count
                
                if tokens_saved > 5:  # Worth it
                    macros[macro_id] = Macro(
                        id=macro_id,
                        pattern=line,
                        count=count,
                        tokens_saved=tokens_saved,
                        category='line'
                    )
                    self.macro_map[line] = macro_id
        
        # 2. Extract method patterns
        try:
            tree = ast.parse(content)
            method_bodies = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Get method body as string
                    body_lines = content.split('\n')[node.lineno-1:node.end_lineno]
                    body = '\n'.join(body_lines)
                    method_bodies.append(body)
            
            # Find duplicate methods
            method_counts = Counter(method_bodies)
            for method, count in method_counts.items():
                if count >= 2 and len(method) > 50:
                    macro_id = f"@M{self.macro_counter}"
                    self.macro_counter += 1
                    
                    tokens_saved = (len(method) // 4) * count - 2 * count
                    
                    if tokens_saved > 10:
                        macros[macro_id] = Macro(
                            id=macro_id,
                            pattern=method,
                            count=count,
                            tokens_saved=tokens_saved,
                            category='method'
                        )
                        self.macro_map[method] = macro_id
        except:
            pass  # Not Python or parsing failed
        
        return macros
    
    def apply_macros(self, content: str, macros: Dict[str, Macro]) -> str:
        """
        Replace patterns with macro references
        Returns content with @L1, @M1 references (NOT expanded)
        """
        result = content
        
        # Apply macros from longest to shortest (avoid nested replacement)
        sorted_macros = sorted(macros.values(), 
                              key=lambda m: len(m.pattern), 
                              reverse=True)
        
        for macro in sorted_macros:
            # Replace pattern with macro reference
            result = result.replace(macro.pattern, macro.id)
        
        return result
    
    def build_macro_dict_header(self, macros: Dict[str, Macro], 
                               max_size: int = 2000) -> str:
        """
        Build compact macro dictionary header
        Does NOT include full definitions (those are for decompression only)
        """
        header = ["# Macro Dictionary"]
        
        # Sort by tokens saved
        sorted_macros = sorted(macros.values(), 
                              key=lambda m: m.tokens_saved, 
                              reverse=True)
        
        current_size = 50  # Header size
        included = 0
        
        for macro in sorted_macros:
            # Just list the macro ID, not the full pattern
            line = f"# {macro.id}: {macro.category}, {macro.count}x, saves {macro.tokens_saved}t"
            
            if current_size + len(line) > max_size:
                break
                
            header.append(line)
            current_size += len(line)
            included += 1
        
        header.append(f"# Total: {len(macros)} macros, {included} shown")
        header.append("")
        
        return '\n'.join(header)
    
    def compress_file(self, content: str, file_id: str) -> Tuple[str, Dict[str, Macro]]:
        """
        Compress a single file with macros
        Returns (compressed_content, macro_dict)
        """
        # Extract macros from this file
        macros = self.extract_macros(content)
        
        if not macros:
            return content, {}
        
        # Apply macros
        compressed = self.apply_macros(content, macros)
        
        # Report compression
        original_tokens = len(content) // 4
        compressed_tokens = len(compressed) // 4
        saved = sum(m.tokens_saved for m in macros.values())
        
        print(f"  {file_id}: {original_tokens}t → {compressed_tokens}t "
              f"({len(macros)} macros save {saved}t)")
        
        return compressed, macros
    
    def merge_macro_dicts(self, all_macros: List[Dict[str, Macro]]) -> Dict[str, Macro]:
        """
        Merge macro dictionaries from multiple files
        Handles conflicts by renumbering
        """
        merged = {}
        
        for macro_dict in all_macros:
            for macro_id, macro in macro_dict.items():
                # Check for conflicts
                if macro_id in merged:
                    # Renumber this macro
                    new_id = f"@X{self.macro_counter}"
                    self.macro_counter += 1
                    macro.id = new_id
                    merged[new_id] = macro
                else:
                    merged[macro_id] = macro
        
        return merged


def test_macro_compression():
    """Test macro compression without expansion"""
    
    print("🔍 MACRO COMPRESSION TEST (NO EXPANSION)")
    print("=" * 60)
    
    # Test content with patterns
    test_content = """
import os
import sys

class DataProcessor:
    def __init__(self):
        self.data = []
        self.config = {}
    
    def process(self, items):
        results = []
        for item in items:
            result = item * 2
            results.append(result)
        return results
    
    def validate(self, data):
        if not data:
            raise ValueError("Empty data")
        return True

class DataAnalyzer:
    def __init__(self):
        self.data = []
        self.config = {}
    
    def analyze(self, items):
        results = []
        for item in items:
            result = item * 3
            results.append(result)
        return results
    
    def validate(self, data):
        if not data:
            raise ValueError("Empty data")
        return True
"""
    
    compressor = MacroCompressor()
    
    # Extract macros
    macros = compressor.extract_macros(test_content)
    
    print(f"\n📦 Extracted {len(macros)} macros:")
    for macro_id, macro in macros.items():
        print(f"  {macro_id}: {macro.category}, {macro.count}x, "
              f"saves {macro.tokens_saved} tokens")
        print(f"    Pattern: {macro.pattern[:50]}...")
    
    # Apply macros
    compressed = compressor.apply_macros(test_content, macros)
    
    print(f"\n📊 Compression Results:")
    print(f"  Original: {len(test_content)} chars")
    print(f"  Compressed: {len(compressed)} chars")
    print(f"  Ratio: {len(test_content)/len(compressed):.1f}x")
    
    # Check for macro references
    macro_refs = re.findall(r'@[LM]\d+', compressed)
    print(f"  Macro references: {len(macro_refs)}")
    print(f"  Unique macros used: {len(set(macro_refs))}")
    
    # Build header
    header = compressor.build_macro_dict_header(macros)
    print(f"\n📄 Macro Dictionary Header:")
    print(header)
    
    # Verify NO expansion
    print(f"\n✅ Verification:")
    print(f"  Original has 'def __init__': {test_content.count('def __init__')}")
    print(f"  Compressed has 'def __init__': {compressed.count('def __init__')}")
    print(f"  Compressed has macro refs: {len(macro_refs) > 0}")
    
    return len(macro_refs) > 0  # Should have macros


if __name__ == "__main__":
    import sys
    success = test_macro_compression()
    sys.exit(0 if success else 1)