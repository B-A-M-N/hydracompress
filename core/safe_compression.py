#!/usr/bin/env python3
"""
Safe compression mode for code generation - preserves content
Maximum 2x compression to ensure LLMs receive actual code, not empty patterns
"""

import logging
from typing import Dict, Any, Optional

class SafeCompressionForGeneration:
    """
    Safe compression that preserves content for LLM generation
    
    Previous issue: 298x compression left only 0.3% of content!
    Solution: Max 2x compression with content preservation
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # HARD LIMITS - DO NOT CHANGE
        self.MAX_COMPRESSION = 2.0  # Absolute maximum
        self.SAFE_COMPRESSION = 1.5  # Recommended for generation
        self.MIN_CONTENT_RETENTION = 0.7  # Keep 70% minimum
        
    def compress_for_generation(self, content: str, filename: str = "unknown") -> Dict[str, Any]:
        """
        Safe compression for code generation tasks
        
        Returns original or lightly compressed content that LLMs can actually use
        """
        original_size = len(content)
        
        # For code generation, prefer NO compression
        if self._is_code_file(filename):
            self.logger.info(f"📝 Code generation mode for {filename} - minimal compression")
            
            # Try very light compression only
            compressed = self._light_compress(content)
            ratio = original_size / len(compressed) if compressed else 1.0
            
            # If compression exceeds safety limit, use original
            if ratio > self.SAFE_COMPRESSION:
                self.logger.warning(f"⚠️ Compression {ratio:.1f}x exceeds safe limit {self.SAFE_COMPRESSION}x")
                self.logger.info("   Using original content for generation")
                compressed = content
                ratio = 1.0
                
            return {
                'compressed': compressed,
                'original_size': original_size,
                'compressed_size': len(compressed),
                'compression_ratio': ratio,
                'mode': 'safe_generation',
                'content_retained': len(compressed) / original_size
            }
        
        # For non-code, allow slightly more compression
        compressed = self._moderate_compress(content)
        ratio = original_size / len(compressed) if compressed else 1.0
        
        # Safety check
        if ratio > self.MAX_COMPRESSION:
            self.logger.warning(f"⚠️ Compression {ratio:.1f}x exceeds max {self.MAX_COMPRESSION}x")
            compressed = content
            ratio = 1.0
            
        return {
            'compressed': compressed,
            'original_size': original_size,
            'compressed_size': len(compressed),
            'compression_ratio': ratio,
            'mode': 'safe',
            'content_retained': len(compressed) / original_size
        }
    
    def _is_code_file(self, filename: str) -> bool:
        """Check if file is code that needs preservation"""
        code_extensions = {'.py', '.js', '.java', '.cpp', '.c', '.h', '.go', '.rs', '.ts', '.jsx', '.tsx'}
        return any(filename.endswith(ext) for ext in code_extensions)
    
    def _light_compress(self, content: str) -> str:
        """
        Very light compression - remove only obvious redundancy
        Max 1.5x compression to preserve structure
        """
        # Remove only excessive whitespace
        lines = content.split('\n')
        compressed_lines = []
        
        for line in lines:
            # Keep indentation, just trim trailing spaces
            compressed_lines.append(line.rstrip())
        
        compressed = '\n'.join(compressed_lines)
        
        # Remove multiple blank lines (keep single blanks for readability)
        while '\n\n\n' in compressed:
            compressed = compressed.replace('\n\n\n', '\n\n')
            
        # Safety check - ensure we kept most content
        if len(compressed) < len(content) * self.MIN_CONTENT_RETENTION:
            return content  # Too much removed, use original
            
        return compressed
    
    def _moderate_compress(self, content: str) -> str:
        """
        Moderate compression for non-code content
        Max 2x compression
        """
        compressed = self._light_compress(content)
        
        # Could do slightly more for non-code, but still preserve structure
        # For now, keep it safe
        
        return compressed
    
    def validate_compression(self, original: str, compressed: str) -> bool:
        """
        Validate that compression hasn't destroyed content
        
        Returns True if compression is safe, False if too aggressive
        """
        if not compressed:
            return False
            
        ratio = len(original) / len(compressed)
        retention = len(compressed) / len(original)
        
        # Check hard limits
        if ratio > self.MAX_COMPRESSION:
            self.logger.error(f"❌ Compression {ratio:.1f}x exceeds max {self.MAX_COMPRESSION}x")
            return False
            
        if retention < self.MIN_CONTENT_RETENTION:
            self.logger.error(f"❌ Only {retention:.1%} content retained (min {self.MIN_CONTENT_RETENTION:.0%})")
            return False
            
        # For code, be even stricter
        if any(keyword in original for keyword in ['def ', 'class ', 'function ', 'import ']):
            if ratio > self.SAFE_COMPRESSION:
                self.logger.warning(f"⚠️ Code compression {ratio:.1f}x exceeds safe limit {self.SAFE_COMPRESSION}x")
                return False
                
        return True
    
    def get_safe_settings(self) -> Dict[str, Any]:
        """Get safe compression settings for configuration"""
        return {
            'max_compression': self.MAX_COMPRESSION,
            'safe_compression': self.SAFE_COMPRESSION,
            'min_content_retention': self.MIN_CONTENT_RETENTION,
            'pattern_extraction': False,  # Disable for safety
            'multi_modal': False,  # Disable - was causing 100x compression
            'meta_embeddings': False,  # Not for generation
            'preserve_structure': True,
            'preserve_syntax': True,
            'preserve_keywords': True,
            'decompression_before_llm': True  # CRITICAL
        }


# Global instance for easy access
safe_compressor = SafeCompressionForGeneration()

def compress_safely(content: str, filename: str = "unknown") -> Dict[str, Any]:
    """
    Safe compression wrapper - use this instead of aggressive compression
    """
    return safe_compressor.compress_for_generation(content, filename)