#!/usr/bin/env python3
"""
Pattern Preloader for HydraCompress
Loads pre-built pattern dictionary on startup for faster compression
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional
from core.unified_pattern_manager import get_pattern_manager, PatternInfo


class PatternPreloader:
    """
    Loads pre-built patterns from JSON file
    Reduces pattern discovery overhead
    """
    
    def __init__(self, pattern_file: str = None):
        """
        Initialize pattern preloader
        
        Args:
            pattern_file: Path to pre-built patterns JSON
                         (None = use default)
        """
        if pattern_file is None:
            # Use default pre-built patterns
            current_dir = Path(__file__).parent
            pattern_file = current_dir / "prebuilt_patterns.json"
        
        self.pattern_file = Path(pattern_file)
        self.patterns_loaded = 0
    
    def load_patterns(self) -> int:
        """
        Load pre-built patterns into global pattern manager
        
        Returns:
            Number of patterns loaded
        """
        if not self.pattern_file.exists():
            print(f"⚠️ Pattern file not found: {self.pattern_file}")
            return 0
        
        try:
            with open(self.pattern_file, 'r') as f:
                data = json.load(f)
            
            patterns = data.get('patterns', {})
            manager = get_pattern_manager()
            
            # Load each pattern
            for pattern_id, original_code in patterns.items():
                if pattern_id not in manager.global_patterns:
                    # Determine pattern type from ID
                    if pattern_id.startswith('@FUNC'):
                        pattern_type = 'FUNC'
                    elif pattern_id.startswith('@BLOCK'):
                        pattern_type = 'BLOCK'
                    elif pattern_id.startswith('@PAT'):
                        pattern_type = 'PAT'
                    elif pattern_id.startswith('@S'):
                        pattern_type = 'S'
                    elif pattern_id.startswith('@E'):
                        pattern_type = 'E'
                    elif pattern_id.startswith('@L'):
                        pattern_type = 'L'
                    elif pattern_id.startswith('@M'):
                        pattern_type = 'M'
                    else:
                        pattern_type = 'PAT'
                    
                    # Add to manager
                    manager.global_patterns[pattern_id] = PatternInfo(
                        pattern_id=pattern_id,
                        original_code=original_code,
                        pattern_type=pattern_type,
                        source_file='prebuilt'
                    )
                    self.patterns_loaded += 1
            
            return self.patterns_loaded
            
        except Exception as e:
            print(f"❌ Error loading patterns: {e}")
            return 0
    
    def verify_patterns(self) -> Dict:
        """
        Verify that patterns were loaded correctly
        
        Returns:
            Verification statistics
        """
        manager = get_pattern_manager()
        
        # Count patterns by source
        prebuilt_count = 0
        other_count = 0
        
        for pattern_id, info in manager.global_patterns.items():
            if info.source_file == 'prebuilt':
                prebuilt_count += 1
            else:
                other_count += 1
        
        # Check for common patterns
        common_patterns = [
            '@PAT100', '@PAT101', '@PAT102',
            '@BLOCK100', '@BLOCK101',
            '@L1', '@L2', '@L3', '@L4',
            '@FUNC0001', '@FUNC0002'
        ]
        
        missing = []
        for pattern in common_patterns:
            if pattern not in manager.global_patterns:
                missing.append(pattern)
        
        return {
            'total_patterns': len(manager.global_patterns),
            'prebuilt_patterns': prebuilt_count,
            'other_patterns': other_count,
            'missing_common': missing,
            'verification': 'PASSED' if len(missing) == 0 else 'FAILED'
        }
    
    def update_prebuilt_patterns(self, new_patterns: Dict[str, str]):
        """
        Update pre-built patterns file with new discoveries
        
        Args:
            new_patterns: Dictionary of new patterns to add
        """
        try:
            # Load existing
            if self.pattern_file.exists():
                with open(self.pattern_file, 'r') as f:
                    data = json.load(f)
            else:
                data = {
                    'version': '1.0',
                    'description': 'Pre-built common patterns for HydraCompress',
                    'patterns': {},
                    'statistics': {}
                }
            
            # Add new patterns
            patterns = data.get('patterns', {})
            added = 0
            
            for pattern_id, original_code in new_patterns.items():
                if pattern_id not in patterns:
                    patterns[pattern_id] = original_code
                    added += 1
            
            # Update statistics
            data['patterns'] = patterns
            data['statistics'] = {
                'total_patterns': len(patterns),
                'last_updated': str(Path.ctime(Path.cwd())),
                'patterns_added': added
            }
            
            # Save updated file
            with open(self.pattern_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"✅ Added {added} new patterns to pre-built dictionary")
            return added
            
        except Exception as e:
            print(f"❌ Error updating patterns: {e}")
            return 0


# Singleton instance
_preloader = None

def get_pattern_preloader() -> PatternPreloader:
    """Get or create the global pattern preloader"""
    global _preloader
    if _preloader is None:
        _preloader = PatternPreloader()
    return _preloader


def initialize_patterns():
    """
    Initialize pattern system with pre-built patterns
    Call this at HydraCompress startup
    """
    preloader = get_pattern_preloader()
    count = preloader.load_patterns()
    
    if count > 0:
        print(f"✅ Loaded {count} pre-built patterns")
        
        # Verify
        stats = preloader.verify_patterns()
        if stats['verification'] == 'PASSED':
            print(f"   Total patterns: {stats['total_patterns']}")
            print(f"   Pre-built: {stats['prebuilt_patterns']}")
        else:
            print(f"   ⚠️ Missing common patterns: {stats['missing_common']}")
    else:
        print("⚠️ No pre-built patterns loaded")
    
    return count


if __name__ == "__main__":
    print("📚 PATTERN PRELOADER TEST")
    print("=" * 60)
    
    # Reset pattern manager for clean test
    from core.unified_pattern_manager import reset_pattern_manager
    reset_pattern_manager()
    
    # Test loading
    print("\n1. Loading pre-built patterns...")
    count = initialize_patterns()
    
    # Verify
    print("\n2. Verifying patterns...")
    preloader = get_pattern_preloader()
    stats = preloader.verify_patterns()
    
    print(f"\n📊 Verification Results:")
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # Test pattern availability
    print("\n3. Testing pattern availability...")
    manager = get_pattern_manager()
    
    test_patterns = ['@PAT100', '@BLOCK100', '@L1', '@FUNC0001']
    for pattern in test_patterns:
        if pattern in manager.global_patterns:
            info = manager.global_patterns[pattern]
            print(f"   ✅ {pattern}: {repr(info.original_code)[:50]}...")
        else:
            print(f"   ❌ {pattern}: Not found")
    
    # Simulate adding new patterns
    print("\n4. Testing pattern updates...")
    new_patterns = {
        '@TEST001': 'def test_new():\n    pass',
        '@TEST002': 'assert True'
    }
    
    added = preloader.update_prebuilt_patterns(new_patterns)
    print(f"   Added {added} new patterns")
    
    print("\n✅ Pattern Preloader Benefits:")
    print("   • Instant pattern availability")
    print("   • No missing pattern errors")
    print("   • Faster compression startup")
    print("   • Learns new patterns over time")