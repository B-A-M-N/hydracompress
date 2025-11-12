#!/usr/bin/env python3
"""
Pre-populate Pattern Dictionary with Common Patterns
Reduces cleanup passes needed during compression
"""

from typing import Dict, List
from dataclasses import dataclass


@dataclass
class CommonPattern:
    """Common code pattern definition"""
    pattern_id: str
    pattern_type: str
    original_code: str
    description: str
    frequency: str  # 'very_common', 'common', 'occasional'


class PatternDictionaryPrepopulator:
    """
    Pre-populates the pattern dictionary with common patterns
    to avoid missing pattern errors during expansion
    """
    
    def __init__(self):
        self.common_patterns = self._define_common_patterns()
    
    def _define_common_patterns(self) -> List[CommonPattern]:
        """Define common patterns found in most codebases"""
        return [
            # Python patterns
            CommonPattern(
                '@PAT100', 'PAT',
                'def __init__(self):\n        pass',
                'Empty init method',
                'very_common'
            ),
            CommonPattern(
                '@PAT101', 'PAT',
                'if __name__ == "__main__":\n    main()',
                'Main entry point',
                'very_common'
            ),
            CommonPattern(
                '@PAT102', 'PAT',
                'import sys\nimport os',
                'Common system imports',
                'very_common'
            ),
            CommonPattern(
                '@PAT103', 'PAT',
                'try:\n    pass\nexcept Exception as e:\n    pass',
                'Basic exception handling',
                'common'
            ),
            CommonPattern(
                '@PAT104', 'PAT',
                'return None',
                'Return None statement',
                'very_common'
            ),
            CommonPattern(
                '@PAT105', 'PAT',
                'self.config = config',
                'Config assignment',
                'common'
            ),
            
            # Block patterns
            CommonPattern(
                '@BLOCK100', 'BLOCK',
                '''for item in items:
    if item:
        result.append(item)''',
                'Filter and append loop',
                'common'
            ),
            CommonPattern(
                '@BLOCK101', 'BLOCK',
                '''if not data:
    return []''',
                'Empty data check',
                'very_common'
            ),
            CommonPattern(
                '@BLOCK102', 'BLOCK',
                '''if value is None:
    value = default_value''',
                'Default value assignment',
                'common'
            ),
            
            # String patterns
            CommonPattern(
                '@S1000', 'S',
                '"utf-8"',
                'UTF-8 encoding',
                'very_common'
            ),
            CommonPattern(
                '@S1001', 'S',
                '"{}"',
                'Format string placeholder',
                'common'
            ),
            CommonPattern(
                '@S1002', 'S',
                '"\\n"',
                'Newline string',
                'very_common'
            ),
            
            # Expression patterns
            CommonPattern(
                '@E1000', 'E',
                'len(data)',
                'Length check',
                'very_common'
            ),
            CommonPattern(
                '@E1001', 'E',
                'range(len(items))',
                'Range of length',
                'common'
            ),
            CommonPattern(
                '@E1002', 'E',
                'not None',
                'Not None check',
                'common'
            ),
            
            # Line patterns (expanded range L1-L10)
            CommonPattern(
                '@L1', 'L',
                '    pass',
                'Pass statement',
                'very_common'
            ),
            CommonPattern(
                '@L2', 'L',
                '        pass',
                'Indented pass statement',
                'very_common'
            ),
            CommonPattern(
                '@L3', 'L',
                '    return',
                'Return statement',
                'very_common'
            ),
            CommonPattern(
                '@L4', 'L',
                '    return result',
                'Return result statement',
                'very_common'
            ),
            CommonPattern(
                '@L5', 'L',
                '    continue',
                'Continue statement',
                'common'
            ),
            CommonPattern(
                '@L6', 'L',
                '    break',
                'Break statement',
                'common'
            ),
            CommonPattern(
                '@L7', 'L',
                '#!/usr/bin/env python3',
                'Python shebang',
                'common'
            ),
            CommonPattern(
                '@L8', 'L',
                '    raise',
                'Raise statement',
                'common'
            ),
            CommonPattern(
                '@L9', 'L',
                '    yield',
                'Yield statement',
                'occasional'
            ),
            CommonPattern(
                '@L10', 'L',
                '    return None',
                'Return None statement',
                'very_common'
            ),
            CommonPattern(
                '@L1000', 'L',
                '        pass',
                'Indented pass statement',
                'common'
            ),
            CommonPattern(
                '@L1001', 'L',
                '    return result',
                'Return result statement',
                'very_common'
            ),
            CommonPattern(
                '@L1002', 'L',
                '#!/usr/bin/env python3',
                'Python shebang',
                'common'
            ),
            
            # Multi-line patterns
            CommonPattern(
                '@M100', 'M',
                '''"""
    Docstring placeholder
    """''',
                'Basic docstring',
                'common'
            ),
            CommonPattern(
                '@M101', 'M',
                '''import logging
logger = logging.getLogger(__name__)''',
                'Logger setup',
                'common'
            ),
            
            # JavaScript patterns
            CommonPattern(
                '@PAT200', 'PAT',
                'console.log()',
                'Console log',
                'very_common'
            ),
            CommonPattern(
                '@PAT201', 'PAT',
                'export default',
                'Default export',
                'common'
            ),
            CommonPattern(
                '@PAT202', 'PAT',
                'const { } = require()',
                'Destructured require',
                'common'
            ),
            
            # Function patterns (new)
            CommonPattern(
                '@FUNC0001', 'FUNC',
                'def __init__(self, *args, **kwargs):\n        super().__init__(*args, **kwargs)',
                'Super init call',
                'very_common'
            ),
            CommonPattern(
                '@FUNC0002', 'FUNC',
                'def __str__(self):\n        return str(self)',
                'String representation',
                'common'
            ),
            CommonPattern(
                '@FUNC0003', 'FUNC',
                'def __repr__(self):\n        return repr(self)',
                'Repr method',
                'common'
            ),
            CommonPattern(
                '@FUNC0004', 'FUNC',
                'def main():\n    pass',
                'Main function',
                'very_common'
            ),
            CommonPattern(
                '@FUNC0005', 'FUNC',
                'def test():\n    pass',
                'Test function',
                'common'
            ),
            
            # Generic patterns
            CommonPattern(
                '@PAT300', 'PAT',
                'TODO:',
                'TODO marker',
                'common'
            ),
            CommonPattern(
                '@PAT301', 'PAT',
                'FIXME:',
                'FIXME marker',
                'occasional'
            ),
            CommonPattern(
                '@PAT302', 'PAT',
                '// Comment',
                'Single line comment',
                'very_common'
            ),
        ]
    
    def get_prepopulated_dictionary(self, 
                                   language: str = 'python',
                                   include_frequency: List[str] = None) -> Dict[str, str]:
        """
        Get pre-populated pattern dictionary
        
        Args:
            language: Target language ('python', 'javascript', 'all')
            include_frequency: List of frequencies to include 
                              ['very_common', 'common', 'occasional']
        
        Returns:
            Dictionary of pattern_id -> original_code
        """
        if include_frequency is None:
            include_frequency = ['very_common', 'common']
        
        pattern_dict = {}
        
        for pattern in self.common_patterns:
            # Filter by frequency
            if pattern.frequency not in include_frequency:
                continue
            
            # Filter by language
            if language == 'python':
                if pattern.pattern_id.startswith('@PAT2'):  # Skip JS patterns
                    continue
            elif language == 'javascript':
                if pattern.pattern_id.startswith('@PAT1'):  # Skip Python patterns
                    continue
            # 'all' includes everything
            
            pattern_dict[pattern.pattern_id] = pattern.original_code
        
        return pattern_dict
    
    def prepopulate_manager(self, pattern_manager):
        """
        Prepopulate a UnifiedPatternManager with common patterns
        
        Args:
            pattern_manager: UnifiedPatternManager instance
        """
        from core.unified_pattern_manager import PatternInfo
        
        # Get all common patterns
        pattern_dict = self.get_prepopulated_dictionary('all', ['very_common', 'common'])
        
        for pattern_id, original_code in pattern_dict.items():
            if pattern_id not in pattern_manager.global_patterns:
                # Extract pattern type from ID
                if pattern_id.startswith('@BLOCK'):
                    pattern_type = 'BLOCK'
                elif pattern_id.startswith('@PAT'):
                    pattern_type = 'PAT'
                else:
                    pattern_type = pattern_id[1:2] if len(pattern_id) > 1 else 'PAT'
                
                # Add to manager
                pattern_manager.global_patterns[pattern_id] = PatternInfo(
                    pattern_id=pattern_id,
                    original_code=original_code,
                    pattern_type=pattern_type,
                    source_file='prepopulated'
                )
        
        return len(pattern_dict)
    
    def get_pattern_stats(self) -> Dict:
        """Get statistics about pre-populated patterns"""
        stats = {
            'total': len(self.common_patterns),
            'by_type': {},
            'by_frequency': {},
            'by_language': {
                'python': 0,
                'javascript': 0,
                'generic': 0
            }
        }
        
        for pattern in self.common_patterns:
            # By type
            ptype = pattern.pattern_type
            stats['by_type'][ptype] = stats['by_type'].get(ptype, 0) + 1
            
            # By frequency
            freq = pattern.frequency
            stats['by_frequency'][freq] = stats['by_frequency'].get(freq, 0) + 1
            
            # By language
            if '@PAT1' in pattern.pattern_id or '@BLOCK1' in pattern.pattern_id:
                stats['by_language']['python'] += 1
            elif '@PAT2' in pattern.pattern_id:
                stats['by_language']['javascript'] += 1
            else:
                stats['by_language']['generic'] += 1
        
        return stats


# Integration helper
def prepopulate_global_patterns():
    """
    Helper function to prepopulate the global pattern manager
    Call this at HydraCompress initialization
    """
    from core.unified_pattern_manager import get_pattern_manager
    
    prepopulator = PatternDictionaryPrepopulator()
    manager = get_pattern_manager()
    
    # Prepopulate with common patterns
    count = prepopulator.prepopulate_manager(manager)
    
    return count


if __name__ == "__main__":
    print("📚 PATTERN DICTIONARY PREPOPULATOR")
    print("=" * 60)
    
    prepopulator = PatternDictionaryPrepopulator()
    
    # Show stats
    stats = prepopulator.get_pattern_stats()
    print(f"\n📊 Pattern Statistics:")
    print(f"   Total patterns: {stats['total']}")
    
    print(f"\n   By Type:")
    for ptype, count in stats['by_type'].items():
        print(f"     {ptype}: {count}")
    
    print(f"\n   By Frequency:")
    for freq, count in stats['by_frequency'].items():
        print(f"     {freq}: {count}")
    
    print(f"\n   By Language:")
    for lang, count in stats['by_language'].items():
        print(f"     {lang}: {count}")
    
    # Test prepopulation
    print(f"\n🔧 Testing Prepopulation:")
    
    # Python patterns
    py_patterns = prepopulator.get_prepopulated_dictionary('python')
    print(f"   Python patterns: {len(py_patterns)}")
    
    # JavaScript patterns
    js_patterns = prepopulator.get_prepopulated_dictionary('javascript')
    print(f"   JavaScript patterns: {len(js_patterns)}")
    
    # All patterns including occasional
    all_patterns = prepopulator.get_prepopulated_dictionary(
        'all', 
        ['very_common', 'common', 'occasional']
    )
    print(f"   All patterns: {len(all_patterns)}")
    
    # Show sample patterns
    print(f"\n📝 Sample Patterns:")
    for i, pattern in enumerate(list(prepopulator.common_patterns)[:5]):
        print(f"\n   {pattern.pattern_id} ({pattern.description}):")
        print(f"     Frequency: {pattern.frequency}")
        print(f"     Code: {repr(pattern.original_code)[:50]}...")
    
    print(f"\n✅ Benefits of Prepopulation:")
    print(f"   • Reduces 'missing pattern' errors")
    print(f"   • Fewer cleanup passes needed")
    print(f"   • Faster compression")
    print(f"   • More predictable output")