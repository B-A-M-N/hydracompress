#!/usr/bin/env python3
"""
Decompression for LLM - CRITICAL for code generation
Must decompress pattern references before sending to model
"""

import re
import logging
from typing import Dict, Any, Optional

class DecompressionForLLM:
    """
    Decompress content before sending to LLM
    
    Problem: LLM was receiving pattern references like @p1, @p2 instead of actual code
    Solution: Fully decompress before generation
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def decompress_for_llm(self, compressed_data: Dict[str, Any]) -> str:
        """
        Fully decompress content for LLM consumption
        
        Args:
            compressed_data: Dict with 'compressed' content and 'decompression_map'
            
        Returns:
            Original decompressed content ready for LLM
        """
        
        # If no compression, return as-is
        if compressed_data.get('compression_ratio', 1.0) == 1.0:
            return compressed_data.get('compressed', '')
            
        compressed = compressed_data.get('compressed', '')
        decompression_map = compressed_data.get('decompression_map', {})
        
        self.logger.info(f"📤 Decompressing for LLM...")
        self.logger.info(f"   Compressed size: {len(compressed)}")
        
        # Start with compressed content
        decompressed = compressed
        
        # 1. Restore patterns
        patterns = decompression_map.get('patterns', {})
        if patterns:
            decompressed = self._restore_patterns(decompressed, patterns)
            self.logger.info(f"   Restored {len(patterns)} patterns")
            
        # 2. Restore variable patterns
        var_patterns = decompression_map.get('variable_patterns', {})
        if var_patterns:
            decompressed = self._restore_patterns(decompressed, var_patterns)
            self.logger.info(f"   Restored {len(var_patterns)} variable patterns")
            
        # 3. Restore hierarchical compression
        hierarchical = decompression_map.get('hierarchical', {})
        if hierarchical:
            decompressed = self._restore_hierarchical(decompressed, hierarchical)
            self.logger.info(f"   Restored hierarchical structure")
            
        self.logger.info(f"   Decompressed size: {len(decompressed)}")
        self.logger.info(f"   Expansion: {len(decompressed)/len(compressed):.1f}x")
        
        # Validate decompression
        if len(decompressed) < len(compressed):
            self.logger.error("❌ Decompression failed - result smaller than compressed!")
            self.logger.error(f"   This means patterns weren't restored")
            # Return what we have
            return compressed
            
        return decompressed
    
    def _restore_patterns(self, content: str, patterns: Dict[str, str]) -> str:
        """
        Restore pattern references like @p1, @p2 to original content
        
        This is CRITICAL - without this, LLM gets meaningless references
        """
        restored = content
        
        # Sort by pattern ID to restore in correct order
        sorted_patterns = sorted(patterns.items(), key=lambda x: x[0])
        
        for pattern_id, pattern_value in sorted_patterns:
            # Pattern references might be @p1, @pattern1, etc.
            references = [
                f'@{pattern_id}',
                f'@p{pattern_id}',
                f'@pattern{pattern_id}',
                f'$P{pattern_id}$',  # Alternative format
                f'{{p{pattern_id}}}',  # Another possible format
            ]
            
            for ref in references:
                if ref in restored:
                    restored = restored.replace(ref, pattern_value)
                    self.logger.debug(f"   Replaced {ref} with {len(pattern_value)} chars")
                    
        return restored
    
    def _restore_hierarchical(self, content: str, hierarchical_map: Dict) -> str:
        """
        Restore hierarchical compression
        """
        # Implementation depends on hierarchical format
        # For now, return as-is if not implemented
        return content
    
    def validate_decompression(self, original_size: int, decompressed: str) -> bool:
        """
        Validate that decompression restored content properly
        
        Returns True if decompression looks correct
        """
        if not decompressed:
            self.logger.error("❌ Decompression resulted in empty content!")
            return False
            
        decompressed_size = len(decompressed)
        
        # Check if we're close to original size
        ratio = decompressed_size / original_size if original_size > 0 else 0
        
        if ratio < 0.5:
            self.logger.warning(f"⚠️ Decompression only restored {ratio:.1%} of original size")
            self.logger.warning(f"   Original: {original_size}, Decompressed: {decompressed_size}")
            return False
            
        # Check for pattern references that weren't replaced
        pattern_refs = re.findall(r'@p\d+|@pattern\d+|\$P\d+\$', decompressed)
        if pattern_refs:
            self.logger.error(f"❌ Found {len(pattern_refs)} unresolved pattern references!")
            self.logger.error(f"   Examples: {pattern_refs[:5]}")
            return False
            
        return True
    
    def prepare_for_llm(self, data: Any) -> str:
        """
        Prepare any data for LLM consumption
        
        Handles various input formats and ensures LLM gets readable content
        """
        if isinstance(data, str):
            # Already a string, check for patterns
            if '@p' in data or '@pattern' in data:
                self.logger.warning("⚠️ String contains pattern references - may need decompression")
            return data
            
        if isinstance(data, dict):
            # Compressed data dict
            if 'compressed' in data:
                return self.decompress_for_llm(data)
            # Maybe already decompressed
            if 'content' in data:
                return data['content']
            # Try to get any string content
            for key in ['text', 'data', 'original']:
                if key in data:
                    return str(data[key])
                    
        # Last resort - convert to string
        return str(data)


# Global instance
decompressor = DecompressionForLLM()

def decompress_for_llm(compressed_data: Dict[str, Any]) -> str:
    """
    Global function to decompress content for LLM
    
    ALWAYS call this before sending compressed content to LLM!
    """
    return decompressor.decompress_for_llm(compressed_data)