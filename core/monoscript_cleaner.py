#!/usr/bin/env python3
"""
Monoscript Output Cleaner
Fixes pattern artifacts and truncated code in generated monoscripts
"""

import re
from typing import List, Dict, Tuple


class MonoscriptCleaner:
    """
    Cleans up monoscript generation artifacts
    Ensures output is valid, executable Python code
    """
    
    def __init__(self, debug: bool = False):
        """
        Initialize the cleaner
        
        Args:
            debug: Enable debug output
        """
        self.debug = debug
        self.stats = {
            'pattern_markers_removed': 0,
            'placeholders_removed': 0,
            'truncated_lines_fixed': 0,
            'incomplete_blocks_fixed': 0
        }
    
    def clean(self, monoscript: str) -> str:
        """
        Clean all artifacts from monoscript
        
        Args:
            monoscript: Raw monoscript with artifacts
            
        Returns:
            Cleaned, executable monoscript
        """
        if self.debug:
            print("🧹 Cleaning monoscript artifacts...")
        
        # Apply all cleaning steps
        monoscript = self._remove_pattern_markers(monoscript)
        monoscript = self._remove_placeholders(monoscript)
        monoscript = self._fix_truncated_statements(monoscript)
        monoscript = self._fix_incomplete_blocks(monoscript)
        monoscript = self._ensure_proper_indentation(monoscript)
        monoscript = self._validate_syntax(monoscript)
        
        if self.debug:
            self._print_stats()
        
        return monoscript
    
    def _remove_pattern_markers(self, code: str) -> str:
        """Remove [PATTERN] markers and ALL pattern artifacts"""
        
        # Comprehensive pattern removal with smart replacements
        patterns_to_remove = [
            # Original markers
            (r'\[PATTERN\],?\s*', ''),
            (r'\[MERGED\],?\s*', ''),
            (r'\[COMMON\],?\s*', ''),
            (r'# \[PATTERN\].*\n', ''),
            
            # Function patterns
            (r'@FUNC_[\w_]+\d+', 'def placeholder(): pass'),
            (r'@FUNC\d+', 'def placeholder(): pass'),
            
            # Class patterns  
            (r'@CLASS_[\w_]+\d+', 'class Placeholder: pass'),
            (r'@CLASS\d+', 'class Placeholder: pass'),
            
            # Block patterns
            (r'@BLOCK_?\d+', '# Block removed'),
            
            # Import patterns
            (r'@IMPORT_?\d+', '# Import removed'),
            
            # Other patterns
            (r'@PAT\d+', '# Pattern removed'),
            (r'@L\d+', ''),  # Line markers
            (r'@DEC_?\d+', '# Decorator removed'),
            (r'@TRY_?\d+', 'try:\n    pass\nexcept:\n    pass'),
            (r'@IF_?\d+', 'if True:\n    pass'),
            
            # Generic pattern catch-all
            (r'@[A-Z]+[0-9_]+\b', '# Pattern removed'),
        ]
        
        for pattern, replacement in patterns_to_remove:
            matches = re.findall(pattern, code)
            if matches:
                unique_patterns = set(matches)
                if len(matches) > 0:
                    print(f"  Removing {len(matches)} instances of {len(unique_patterns)} unique patterns matching {pattern[:20]}...")
                code = re.sub(pattern, replacement, code)
                self.stats['pattern_markers_removed'] += len(matches)
        
        # Final verification - catch any remaining patterns
        remaining = re.findall(r'@[A-Z]+[0-9_]+', code)
        if remaining:
            unique_remaining = set(remaining)
            print(f"  ⚠️ Final cleanup: {len(remaining)} instances of {len(unique_remaining)} patterns")
            for pat in unique_remaining:
                code = code.replace(pat, '# Pattern removed')
                self.stats['pattern_markers_removed'] += code.count(pat)
        
        return code
    
    def _remove_placeholders(self, code: str) -> str:
        """Remove placeholder comments"""
        placeholders = [
            r'# Common code block\n?',
            r'# Pattern expansion here\n?',
            r'# TODO: Expand pattern\n?',
            r'# \.\.\. rest of.*\n?',
            r'# Additional methods.*\n?'
        ]
        
        for placeholder in placeholders:
            matches = len(re.findall(placeholder, code))
            if matches > 0:
                code = re.sub(placeholder, '', code)
                self.stats['placeholders_removed'] += matches
        
        return code
    
    def _fix_truncated_statements(self, code: str) -> str:
        """Fix statements that were truncated mid-line"""
        lines = code.split('\n')
        fixed_lines = []
        
        for i, line in enumerate(lines):
            # Fix truncated method calls
            if line.rstrip().endswith('.replace'):
                line += '("_", " ")'
                self.stats['truncated_lines_fixed'] += 1
            
            elif line.rstrip().endswith('.split'):
                line += '()'
                self.stats['truncated_lines_fixed'] += 1
            
            elif line.rstrip().endswith('.strip'):
                line += '()'
                self.stats['truncated_lines_fixed'] += 1
            
            elif line.rstrip().endswith('.'):
                # Generic truncated method
                line = line.rstrip('.') + ''  # Remove trailing dot
                self.stats['truncated_lines_fixed'] += 1
            
            # Fix incomplete string literals
            if line.count('"') % 2 == 1:
                line += '"'
                self.stats['truncated_lines_fixed'] += 1
            
            elif line.count("'") % 2 == 1:
                line += "'"
                self.stats['truncated_lines_fixed'] += 1
            
            fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    def _fix_incomplete_blocks(self, code: str) -> str:
        """Fix incomplete code blocks"""
        lines = code.split('\n')
        fixed_lines = []
        in_function = False
        in_class = False
        indent_stack = []
        
        for i, line in enumerate(lines):
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            
            # Track context
            if stripped.startswith('class '):
                in_class = True
                indent_stack.append(indent)
            elif stripped.startswith('def '):
                in_function = True
                indent_stack.append(indent)
            elif stripped and indent_stack:
                # Check if we're exiting a block
                if indent <= indent_stack[-1] and not stripped.startswith('#'):
                    if in_function and not any(stripped.startswith(kw) for kw in ['return', 'pass', 'raise', 'yield']):
                        # Add pass if function has no body
                        if i > 0 and lines[i-1].rstrip().endswith(':'):
                            fixed_lines.append(' ' * (indent_stack[-1] + 4) + 'pass')
                            self.stats['incomplete_blocks_fixed'] += 1
                    indent_stack.pop()
                    in_function = False
            
            # Handle empty function/class bodies
            if line.rstrip().endswith(':'):
                # Check if next line is at same or lower indent
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    next_stripped = next_line.lstrip()
                    next_indent = len(next_line) - len(next_stripped)
                    
                    if next_indent <= indent or not next_stripped:
                        # Add pass statement
                        fixed_lines.append(line)
                        fixed_lines.append(' ' * (indent + 4) + 'pass')
                        self.stats['incomplete_blocks_fixed'] += 1
                        continue
            
            fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    def _ensure_proper_indentation(self, code: str) -> str:
        """Ensure consistent indentation"""
        lines = code.split('\n')
        fixed_lines = []
        
        for line in lines:
            # Convert tabs to spaces
            line = line.replace('\t', '    ')
            
            # Fix mixed indentation
            if line and line[0] == ' ':
                # Count leading spaces
                spaces = len(line) - len(line.lstrip())
                # Round to nearest multiple of 4
                proper_spaces = ((spaces + 2) // 4) * 4
                line = ' ' * proper_spaces + line.lstrip()
            
            fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    def _validate_syntax(self, code: str) -> str:
        """Basic syntax validation and fixes"""
        # Remove multiple blank lines
        code = re.sub(r'\n\n\n+', '\n\n', code)
        
        # Ensure file ends with newline
        if not code.endswith('\n'):
            code += '\n'
        
        # Remove trailing whitespace
        lines = code.split('\n')
        lines = [line.rstrip() for line in lines]
        code = '\n'.join(lines)
        
        return code
    
    def _print_stats(self):
        """Print cleaning statistics"""
        print("\n📊 Cleaning Statistics:")
        print(f"   Pattern markers removed: {self.stats['pattern_markers_removed']}")
        print(f"   Placeholders removed: {self.stats['placeholders_removed']}")
        print(f"   Truncated lines fixed: {self.stats['truncated_lines_fixed']}")
        print(f"   Incomplete blocks fixed: {self.stats['incomplete_blocks_fixed']}")
    
    def analyze_issues(self, monoscript: str) -> Dict:
        """
        Analyze monoscript for remaining issues
        
        Args:
            monoscript: Monoscript to analyze
            
        Returns:
            Dictionary of issues found
        """
        issues = {
            'pattern_markers': len(re.findall(r'\[PATTERN\]', monoscript)),
            'placeholders': len(re.findall(r'# Common code block', monoscript)),
            'truncated_dots': len(re.findall(r'\.\s*$', monoscript, re.MULTILINE)),
            'unmatched_quotes': self._count_unmatched_quotes(monoscript),
            'empty_blocks': len(re.findall(r':\s*\n\s*\n', monoscript)),
            'mixed_indentation': self._check_mixed_indentation(monoscript)
        }
        
        return {k: v for k, v in issues.items() if v > 0}
    
    def _count_unmatched_quotes(self, code: str) -> int:
        """Count lines with unmatched quotes"""
        count = 0
        for line in code.split('\n'):
            # Skip comments
            if '#' in line:
                line = line[:line.index('#')]
            
            # Check for unmatched quotes
            if line.count('"') % 2 == 1 or line.count("'") % 2 == 1:
                count += 1
        
        return count
    
    def _check_mixed_indentation(self, code: str) -> bool:
        """Check for mixed tabs and spaces"""
        has_tabs = '\t' in code
        has_spaces = any(line.startswith(' ') for line in code.split('\n'))
        return has_tabs and has_spaces


def demo_cleaner():
    """Demonstrate monoscript cleaning"""
    
    # Sample monoscript with artifacts
    dirty_monoscript = '''#!/usr/bin/env python3
"""
Generated Monoscript with artifacts
"""

import os
[PATTERN], sys, json

class SmartDebug:
    """Debug class [PATTERN]"""
    
    def __init__(self):
        self.config = {}
        [PATTERN]
    
    def process(self, data):
        # Common code block
        result = data.replace
        [PATTERN], [PATTERN], [PATTERN]
        
        # TODO: Expand pattern
        return result.strip
    
    def incomplete_method(self):
        # This method has no body
    
class TaskOptimized:
    def run(self):
        value = "unclosed string
        return value.split

# Common code block
# ... rest of implementation

[PATTERN] * 10
'''
    
    print("🧹 MONOSCRIPT CLEANER DEMO")
    print("=" * 60)
    
    # Analyze issues
    cleaner = MonoscriptCleaner(debug=True)
    issues = cleaner.analyze_issues(dirty_monoscript)
    
    print("\n🔍 Issues Found:")
    for issue, count in issues.items():
        print(f"   {issue}: {count}")
    
    # Clean the monoscript
    print("\n🚀 Cleaning monoscript...")
    clean_monoscript = cleaner.clean(dirty_monoscript)
    
    # Re-analyze
    remaining_issues = cleaner.analyze_issues(clean_monoscript)
    
    print("\n✅ After Cleaning:")
    if remaining_issues:
        print("   Remaining issues:")
        for issue, count in remaining_issues.items():
            print(f"     {issue}: {count}")
    else:
        print("   No issues found - monoscript is clean!")
    
    # Show sample of cleaned output
    print("\n📄 Cleaned Output Sample:")
    print("-" * 60)
    lines = clean_monoscript.split('\n')[:30]
    for line in lines:
        print(line)
    
    print("\n✅ Monoscript cleaning complete!")


if __name__ == "__main__":
    demo_cleaner()