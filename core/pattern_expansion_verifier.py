#!/usr/bin/env python3
"""
Pattern Expansion Verifier for HydraCompress
Ensures all pattern tokens are expanded before sending to LLM
"""

import re
from typing import Dict, List, Tuple, Set

class PatternExpansionVerifier:
    """
    Verifies that pattern tokens are fully expanded in the final output
    """
    
    def __init__(self):
        # Common pattern token formats across different codebases
        self.pattern_regexes = [
            r'@[A-Z]+\d+',           # @B1021, @L1, @S123
            r'@[A-Za-z_]+\d+',       # @pattern_1, @code_42
            r'@P[A-Z]+_\d+',         # @PAT_001, @PATTERN_123
            r'@[A-Z]{1,3}\d{1,4}',   # @B1, @SP12, @ABC1234
            r'<<<[A-Z]+_\d+>>>',     # <<<PATTERN_1>>>
            r'\$\{[A-Z]+_\d+\}',     # ${PATTERN_1}
            r'#REF:[A-Z]+\d+',       # #REF:PATTERN1
        ]
        
        self.expansion_stats = {
            'total_patterns_found': 0,
            'patterns_expanded': 0,
            'patterns_remaining': 0,
            'verification_passed': False
        }
    
    def find_pattern_tokens(self, content: str) -> List[Tuple[str, int, str]]:
        """
        Find all pattern tokens in the content
        Returns: List of (token, line_number, line_content)
        """
        pattern_tokens = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for regex in self.pattern_regexes:
                matches = re.findall(regex, line)
                for match in matches:
                    # Skip if it's in a comment explaining patterns
                    if not any(skip in line for skip in [
                        '# Pattern dictionary:',
                        '# Patterns detected:',
                        '# Meta-sampling patterns:',
                        '# Example pattern:',
                        '#   @',  # Pattern definitions in comments
                        '# @METHOD',  # Method pattern comments
                        '// Pattern:',
                        '/* Pattern'
                    ]):
                        pattern_tokens.append((match, line_num, line.strip()))
        
        return pattern_tokens
    
    def verify_expansion(self, content: str, pattern_dict: Dict[str, str] = None) -> Dict:
        """
        Verify that all patterns have been expanded
        Returns verification results with details
        """
        # Find any remaining pattern tokens
        remaining_patterns = self.find_pattern_tokens(content)
        
        # Filter out false positives (like @property decorators in Python)
        filtered_patterns = []
        for token, line_num, line_content in remaining_patterns:
            # Skip Python decorators
            if token.startswith('@') and not any(char.isdigit() for char in token):
                continue
            # Skip if it's a variable name or string content
            if f'"{token}"' in line_content or f"'{token}'" in line_content:
                continue
            # Skip if it's part of a larger word
            if re.search(rf'\w{re.escape(token)}\w', line_content):
                continue
            
            filtered_patterns.append((token, line_num, line_content))
        
        # Update stats
        self.expansion_stats['patterns_remaining'] = len(filtered_patterns)
        self.expansion_stats['verification_passed'] = len(filtered_patterns) == 0
        
        # Build detailed report
        report = {
            'passed': len(filtered_patterns) == 0,
            'remaining_count': len(filtered_patterns),
            'remaining_patterns': filtered_patterns[:10],  # First 10 for review
            'content_size': len(content),
            'line_count': content.count('\n') + 1
        }
        
        # If pattern_dict provided, check which patterns weren't expanded
        if pattern_dict and filtered_patterns:
            unexpanded = set()
            for token, _, _ in filtered_patterns:
                if token in pattern_dict:
                    unexpanded.add(token)
            report['unexpanded_from_dict'] = list(unexpanded)
        
        return report
    
    def verify_and_fix(self, content: str, pattern_dict: Dict[str, str]) -> Tuple[str, Dict]:
        """
        Verify expansion and fix any remaining patterns
        Returns: (fixed_content, verification_report)
        """
        # First verification
        initial_report = self.verify_expansion(content, pattern_dict)
        
        if initial_report['passed']:
            return content, initial_report
        
        # Fix remaining patterns
        fixed_content = content
        patterns_fixed = 0
        
        for token, _, _ in initial_report['remaining_patterns']:
            if token in pattern_dict:
                # Expand this pattern
                original_code = pattern_dict[token]
                fixed_content = fixed_content.replace(token, original_code)
                patterns_fixed += 1
        
        # Verify again
        final_report = self.verify_expansion(fixed_content, pattern_dict)
        final_report['patterns_fixed'] = patterns_fixed
        
        return fixed_content, final_report
    
    def generate_verification_summary(self, report: Dict) -> str:
        """
        Generate a human-readable verification summary
        """
        lines = []
        
        if report['passed']:
            lines.append("✅ PATTERN EXPANSION VERIFIED - Safe for LLM")
            lines.append(f"   Content size: {report['content_size']:,} chars")
            lines.append(f"   Line count: {report['line_count']:,}")
        else:
            lines.append("❌ PATTERN EXPANSION FAILED - Patterns remain!")
            lines.append(f"   Remaining patterns: {report['remaining_count']}")
            lines.append(f"   Content size: {report['content_size']:,} chars")
            
            if report['remaining_patterns']:
                lines.append("\n   First unexpanded patterns:")
                for token, line_num, line_content in report['remaining_patterns'][:5]:
                    lines.append(f"      Line {line_num}: {token} in '{line_content[:60]}...'")
            
            if report.get('unexpanded_from_dict'):
                lines.append(f"\n   Known patterns not expanded: {', '.join(report['unexpanded_from_dict'][:5])}")
        
        if report.get('patterns_fixed'):
            lines.append(f"\n   🔧 Fixed {report['patterns_fixed']} patterns")
        
        return '\n'.join(lines)


def test_verification():
    """Test the pattern expansion verifier"""
    
    # Test content with various pattern tokens
    test_content = """
import os
import sys

class DataProcessor:
    def __init__(self):
        @B1021
        self.config = {}
    
    def process(self):
        @L1
        for item in @S123:
            @PAT_001
            result = self.transform(item)
        return result
    
    @property  # This should NOT be detected as a pattern
    def status(self):
        return "ready"
    
    # Pattern dictionary: @B1021 = self.data = []
"""
    
    # Test pattern dictionary
    test_patterns = {
        '@B1021': 'self.data = []',
        '@L1': 'data = self.load_data()',
        '@S123': 'self.items',
        '@PAT_001': '# Process item'
    }
    
    print("🔍 TESTING PATTERN EXPANSION VERIFIER")
    print("=" * 60)
    
    verifier = PatternExpansionVerifier()
    
    # Test detection
    print("\n1. Testing pattern detection...")
    patterns_found = verifier.find_pattern_tokens(test_content)
    print(f"   Found {len(patterns_found)} potential pattern tokens")
    for token, line_num, _ in patterns_found[:5]:
        print(f"      Line {line_num}: {token}")
    
    # Test verification
    print("\n2. Testing verification...")
    report = verifier.verify_expansion(test_content, test_patterns)
    print(verifier.generate_verification_summary(report))
    
    # Test fix
    print("\n3. Testing auto-fix...")
    fixed_content, fix_report = verifier.verify_and_fix(test_content, test_patterns)
    print(verifier.generate_verification_summary(fix_report))
    
    # Verify fixed content
    print("\n4. Verifying fixed content...")
    if '@B1021' not in fixed_content and 'self.data = []' in fixed_content:
        print("   ✅ Patterns successfully expanded!")
    else:
        print("   ❌ Pattern expansion failed!")
    
    return fix_report['passed']


if __name__ == "__main__":
    success = test_verification()
    if not success:
        import sys
        sys.exit(1)