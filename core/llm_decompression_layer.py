"""
LLM Decompression Layer for HydraCompress
CRITICAL: Always decompress before sending to LLM for generation
"""

import re
import logging
from typing import Dict, List, Tuple, Optional

class LLMDecompressionLayer:
    """
    Ensures LLM receives actual code, not compression markers
    Fixes the critical issue of LLM outputting @doc_9 style markers
    """
    
    def __init__(self):
        self.logger = logging.getLogger('LLMDecompression')
        
        # Pattern matching for compression markers
        self.marker_patterns = {
            'doc': re.compile(r'@doc_\d+'),
            'pattern': re.compile(r'@\w+_\d+'),
            'ref': re.compile(r'@ref_\w+'),
            'block': re.compile(r'@block_\w+'),
            'import': re.compile(r'@imports_\d+'),
            'func': re.compile(r'@func_\d+'),
            'class': re.compile(r'@class_\w+'),
            'try': re.compile(r'@try_\d+'),
            'log': re.compile(r'@log_\d+'),
            'comment': re.compile(r'@comment_\d+'),
            'cmt': re.compile(r'@cmt_\d+'),
            'bp': re.compile(r'@bp_\w+'),
            'assign': re.compile(r'@assign_\d+'),
            'rep': re.compile(r'@rep_\d+'),
            'cross': re.compile(r'@cross_\w+')
        }
    
    def prepare_for_llm(self, 
                        compressed_content: str, 
                        patterns: Dict,
                        task_type: str = "generation") -> Tuple[str, Dict]:
        """
        Prepare content for LLM by decompressing appropriately
        
        Args:
            compressed_content: The compressed content with markers
            patterns: Dictionary mapping markers to original content
            task_type: Type of task (generation, analysis, etc.)
        
        Returns:
            (prepared_content, metadata)
        """
        
        # Check compression level
        marker_count = self.count_markers(compressed_content)
        total_chars = len(compressed_content)
        marker_ratio = marker_count / max(1, total_chars // 10)  # Rough estimate
        
        self.logger.info(f"Preparing for LLM: {marker_count} markers found, ratio: {marker_ratio:.2%}")
        
        if task_type == "generation":
            # For generation, FULLY decompress
            decompressed = self.full_decompress(compressed_content, patterns)
            self.logger.info(f"✅ Full decompression for generation: {len(compressed_content)} → {len(decompressed)} chars")
            
            return decompressed, {
                'decompression_type': 'full',
                'original_markers': marker_count,
                'expansion_ratio': len(decompressed) / max(1, len(compressed_content))
            }
        
        elif task_type == "analysis":
            # For analysis, light decompression (keep some structure)
            decompressed = self.light_decompress(compressed_content, patterns)
            self.logger.info(f"📊 Light decompression for analysis")
            
            return decompressed, {
                'decompression_type': 'light',
                'original_markers': marker_count,
                'remaining_markers': self.count_markers(decompressed)
            }
        
        else:
            # Default: moderate decompression
            decompressed = self.moderate_decompress(compressed_content, patterns)
            return decompressed, {
                'decompression_type': 'moderate',
                'original_markers': marker_count
            }
    
    def full_decompress(self, content: str, patterns: Dict) -> str:
        """
        Fully decompress ALL markers back to original content
        This is CRITICAL for code generation tasks
        """
        
        decompressed = content
        replacements_made = 0
        
        # Sort patterns by length (longest first) to avoid partial replacements
        sorted_patterns = sorted(patterns.items(), 
                                key=lambda x: len(x[0]), 
                                reverse=True)
        
        for marker, pattern_info in sorted_patterns:
            if marker in decompressed:
                # Get the actual pattern text
                if isinstance(pattern_info, dict):
                    pattern_text = pattern_info.get('pattern', pattern_info.get('text', ''))
                else:
                    pattern_text = str(pattern_info)
                
                if pattern_text:
                    # Replace all occurrences
                    occurrences = decompressed.count(marker)
                    decompressed = decompressed.replace(marker, pattern_text)
                    replacements_made += occurrences
                    
                    if occurrences > 0:
                        self.logger.debug(f"Replaced {marker} ({occurrences}x)")
        
        self.logger.info(f"Full decompression: {replacements_made} replacements made")
        
        # Verify no markers remain
        remaining = self.count_markers(decompressed)
        if remaining > 0:
            self.logger.warning(f"⚠️ {remaining} markers still present after decompression!")
            # Try to remove orphan markers
            decompressed = self.remove_orphan_markers(decompressed)
        
        return decompressed
    
    def light_decompress(self, content: str, patterns: Dict) -> str:
        """
        Light decompression - expand critical patterns only
        Keeps some compression for efficiency
        """
        
        decompressed = content
        
        # Only decompress critical patterns
        critical_types = ['func', 'class', 'imports', 'try']
        
        for marker, pattern_info in patterns.items():
            # Check if this is a critical type
            is_critical = any(marker.startswith(f'@{t}') for t in critical_types)
            
            if is_critical and marker in decompressed:
                if isinstance(pattern_info, dict):
                    pattern_text = pattern_info.get('pattern', '')
                else:
                    pattern_text = str(pattern_info)
                
                if pattern_text:
                    decompressed = decompressed.replace(marker, pattern_text)
        
        return decompressed
    
    def moderate_decompress(self, content: str, patterns: Dict) -> str:
        """
        Moderate decompression - balance between size and clarity
        """
        
        decompressed = content
        
        # Decompress patterns that are likely needed for understanding
        important_types = ['func', 'class', 'imports', 'try', 'doc', 'comment']
        
        for marker, pattern_info in patterns.items():
            is_important = any(marker.startswith(f'@{t}') for t in important_types)
            
            if is_important and marker in decompressed:
                if isinstance(pattern_info, dict):
                    pattern_text = pattern_info.get('pattern', '')
                else:
                    pattern_text = str(pattern_info)
                
                if pattern_text and len(pattern_text) < 500:  # Don't expand huge blocks
                    decompressed = decompressed.replace(marker, pattern_text)
        
        return decompressed
    
    def count_markers(self, content: str) -> int:
        """Count total compression markers in content"""
        
        total = 0
        for pattern in self.marker_patterns.values():
            matches = pattern.findall(content)
            total += len(matches)
        
        return total
    
    def remove_orphan_markers(self, content: str) -> str:
        """
        Remove markers that couldn't be decompressed
        Replace with comments explaining what was there
        """
        
        cleaned = content
        
        for marker_type, pattern in self.marker_patterns.items():
            cleaned = pattern.sub(f'# [compressed {marker_type} removed]', cleaned)
        
        return cleaned
    
    def validate_for_generation(self, content: str) -> Tuple[bool, str]:
        """
        Validate that content is suitable for code generation
        
        Returns:
            (is_valid, reason)
        """
        
        marker_count = self.count_markers(content)
        total_lines = content.count('\n')
        
        # Check marker density
        if total_lines > 0:
            markers_per_line = marker_count / total_lines
            if markers_per_line > 0.1:  # More than 10% lines have markers
                return False, f"Too many markers: {markers_per_line:.1%} of lines contain compression markers"
        
        # Check for specific problematic patterns
        if '@doc_' in content or '@pattern_' in content:
            marker_ratio = marker_count / max(1, len(content) // 20)
            if marker_ratio > 0.05:  # More than 5% estimated marker content
                return False, f"High marker density: ~{marker_ratio:.1%} of content is markers"
        
        return True, "Content suitable for generation"
    
    def prepare_cross_file_context(self, 
                                  files: List[Tuple[str, str, Dict]],
                                  max_compression: float = 2.0) -> str:
        """
        Prepare multiple files for LLM with appropriate compression
        
        Args:
            files: List of (filename, compressed_content, patterns)
            max_compression: Maximum allowed compression ratio
        
        Returns:
            Prepared context for LLM
        """
        
        prepared_files = []
        
        for filename, compressed_content, patterns in files:
            # Calculate current compression
            if patterns:
                original_size_estimate = len(compressed_content)
                for p in patterns.values():
                    if isinstance(p, dict):
                        original_size_estimate += len(p.get('pattern', '')) * p.get('frequency', 1)
                
                current_ratio = original_size_estimate / max(1, len(compressed_content))
                
                if current_ratio > max_compression:
                    # Too compressed, fully decompress
                    content = self.full_decompress(compressed_content, patterns)
                    self.logger.info(f"✅ Fully decompressed {filename} (was {current_ratio:.1f}x)")
                else:
                    # Acceptable compression, light decompress
                    content = self.light_decompress(compressed_content, patterns)
                    self.logger.info(f"📊 Light decompressed {filename}")
            else:
                content = compressed_content
            
            prepared_files.append(f"# File: {filename}\n{content}\n")
        
        return "\n".join(prepared_files)
    
    def get_decompression_stats(self, 
                               original: str,
                               compressed: str,
                               decompressed: str) -> Dict:
        """Get statistics about decompression effectiveness"""
        
        return {
            'original_size': len(original),
            'compressed_size': len(compressed),
            'decompressed_size': len(decompressed),
            'compression_ratio': len(original) / max(1, len(compressed)),
            'recovery_ratio': len(decompressed) / max(1, len(original)),
            'markers_in_compressed': self.count_markers(compressed),
            'markers_in_decompressed': self.count_markers(decompressed),
            'marker_removal_rate': 1 - (self.count_markers(decompressed) / max(1, self.count_markers(compressed)))
        }