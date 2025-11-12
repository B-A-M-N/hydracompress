"""
Generation Mode Compressor for HydraCompress
Limits compression to preserve structure for LLM code generation
"""

import re
from typing import Dict, Tuple, List
import logging

class GenerationModeCompressor:
    """
    Special compression mode for when LLM needs to generate code
    Max 2x compression to preserve enough structure
    """
    
    def __init__(self):
        self.logger = logging.getLogger('GenerationMode')
        
        # STRICT limits for generation tasks
        self.generation_limits = {
            'max_compression': 2.0,      # NEVER exceed 2x
            'min_content_remaining': 0.5, # Keep at least 50%
            'max_pattern_refs': 0.1,      # Max 10% can be pattern refs
            'preserve_structure': True,   # Always preserve code structure
            'preserve_signatures': True,  # Keep all function/class signatures
            'preserve_imports': True,     # Keep all imports visible
        }
    
    def compress_for_generation(self, content: str) -> Tuple[str, Dict, float]:
        """
        Compress content specifically for generation tasks
        
        Returns:
            (compressed_content, patterns, compression_ratio)
        """
        
        original_size = len(content)
        self.logger.info(f"Generation mode compression: {original_size:,} chars")
        
        compressed = content
        patterns = {}
        
        # 1. Only compress truly repetitive elements
        compressed, repeat_patterns = self._compress_only_duplicates(compressed)
        patterns.update(repeat_patterns)
        
        # 2. Check compression ratio
        current_ratio = original_size / max(1, len(compressed))
        
        if current_ratio > self.generation_limits['max_compression']:
            # Too compressed! Restore some content
            compressed, patterns = self._reduce_compression(
                content, compressed, patterns, current_ratio
            )
            current_ratio = original_size / max(1, len(compressed))
        
        # 3. Validate pattern reference density
        pattern_refs = sum(1 for p in patterns if p in compressed)
        total_lines = compressed.count('\n') + 1
        ref_density = pattern_refs / total_lines
        
        if ref_density > self.generation_limits['max_pattern_refs']:
            self.logger.warning(f"Pattern ref density {ref_density:.1%} too high, reducing...")
            compressed = self._reduce_pattern_refs(compressed, patterns)
        
        # 4. Final validation
        final_ratio = original_size / max(1, len(compressed))
        if final_ratio > self.generation_limits['max_compression']:
            self.logger.warning(f"Still too compressed ({final_ratio:.1f}x), returning original")
            return content, {}, 1.0
        
        self.logger.info(f"✅ Generation compression: {final_ratio:.1f}x (safe for LLM)")
        return compressed, patterns, final_ratio
    
    def _compress_only_duplicates(self, content: str) -> Tuple[str, Dict]:
        """
        Only compress exact duplicates, nothing unique
        """
        
        patterns = {}
        compressed = content
        pattern_counter = 0
        
        # Find only exact duplicate lines (appear 3+ times)
        lines = content.split('\n')
        line_counts = {}
        
        for line in lines:
            if len(line.strip()) > 30:  # Only meaningful lines
                line_counts[line] = line_counts.get(line, 0) + 1
        
        # Only compress lines that appear 3+ times
        for line, count in line_counts.items():
            if count >= 3:
                ref_id = f"@dup_{pattern_counter}"
                pattern_counter += 1
                
                # Keep first occurrence, replace others
                first_idx = compressed.find(line)
                if first_idx >= 0:
                    after_first = compressed[first_idx + len(line):]
                    after_first = after_first.replace(line, ref_id)
                    compressed = compressed[:first_idx + len(line)] + after_first
                    
                    patterns[ref_id] = {
                        'pattern': line,
                        'type': 'duplicate_line',
                        'count': count - 1
                    }
        
        # Find duplicate imports (can be safely compressed)
        import_pattern = re.compile(r'^(import\s+.+|from\s+.+\s+import\s+.+)$', re.MULTILINE)
        imports = import_pattern.findall(content)
        
        if len(imports) > 5:  # Only if many imports
            import_block = '\n'.join(imports)
            ref_id = f"@imports_gen"
            compressed = compressed.replace(import_block, f"{ref_id}\n# [{len(imports)} imports]")
            patterns[ref_id] = {
                'pattern': import_block,
                'type': 'import_block',
                'count': 1
            }
        
        return compressed, patterns
    
    def _reduce_compression(self, original: str, compressed: str, 
                          patterns: Dict, current_ratio: float) -> Tuple[str, Dict]:
        """
        Reduce compression if it's too aggressive
        """
        
        target_ratio = self.generation_limits['max_compression']
        
        # Calculate how much content to restore
        current_size = len(compressed)
        target_size = int(len(original) / target_ratio)
        size_to_restore = target_size - current_size
        
        if size_to_restore <= 0:
            return compressed, patterns
        
        # Restore patterns starting with most important
        restored = compressed
        patterns_to_remove = []
        
        for ref_id, pattern_info in sorted(patterns.items(), 
                                          key=lambda x: len(x[1].get('pattern', '')),
                                          reverse=True):
            if size_to_restore <= 0:
                break
            
            if ref_id in restored:
                pattern_text = pattern_info.get('pattern', '')
                restored = restored.replace(ref_id, pattern_text)
                patterns_to_remove.append(ref_id)
                size_to_restore -= len(pattern_text) - len(ref_id)
        
        # Remove restored patterns
        for ref_id in patterns_to_remove:
            del patterns[ref_id]
        
        return restored, patterns
    
    def _reduce_pattern_refs(self, compressed: str, patterns: Dict) -> str:
        """
        Reduce pattern reference density by expanding some patterns
        """
        
        # Expand short patterns first
        result = compressed
        
        for ref_id, pattern_info in patterns.items():
            pattern_text = pattern_info.get('pattern', '')
            
            # Expand short patterns (they don't save much anyway)
            if len(pattern_text) < 100 and ref_id in result:
                result = result.replace(ref_id, pattern_text)
        
        return result
    
    def validate_for_generation(self, compressed: str, patterns: Dict) -> Dict:
        """
        Validate that compressed content is suitable for generation
        """
        
        # Count pattern references
        pattern_refs = sum(1 for p in patterns if p in compressed)
        
        # Calculate metrics
        total_chars = len(compressed)
        total_lines = compressed.count('\n') + 1
        
        # Check various criteria
        validations = {
            'has_structure': '    def ' in compressed or 'class ' in compressed,
            'has_imports': 'import ' in compressed or '@imports' in compressed,
            'pattern_density_ok': (pattern_refs / total_lines) <= self.generation_limits['max_pattern_refs'],
            'has_enough_content': len(compressed) >= len(compressed) * self.generation_limits['min_content_remaining'],
            'compression_ok': True  # Set by caller based on ratio
        }
        
        is_valid = all(validations.values())
        
        return {
            'valid': is_valid,
            'validations': validations,
            'pattern_refs': pattern_refs,
            'ref_density': pattern_refs / total_lines,
            'recommendations': self._get_recommendations(validations)
        }
    
    def _get_recommendations(self, validations: Dict) -> List[str]:
        """Get recommendations based on validation results"""
        
        recommendations = []
        
        if not validations['has_structure']:
            recommendations.append("No code structure found - may need decompression")
        
        if not validations['pattern_density_ok']:
            recommendations.append("Too many pattern references - decompress before sending to LLM")
        
        if not validations['has_enough_content']:
            recommendations.append("Not enough content preserved - reduce compression")
        
        return recommendations
    
    def prepare_multi_file_context(self, files: List[Tuple[str, str]]) -> str:
        """
        Prepare multiple files for generation with appropriate compression
        
        Args:
            files: List of (filename, content)
        
        Returns:
            Prepared context optimized for generation
        """
        
        prepared_files = []
        total_compression = 0
        
        for filename, content in files:
            # Compress each file appropriately
            compressed, patterns, ratio = self.compress_for_generation(content)
            
            # If patterns exist, include a header explaining them
            if patterns:
                header = f"# File: {filename} (lightly compressed {ratio:.1f}x)\n"
                # Add pattern definitions at the top
                header += "# Patterns:\n"
                for ref_id, pattern_info in list(patterns.items())[:3]:  # Show first 3
                    header += f"#   {ref_id} = {pattern_info.get('type', 'pattern')}\n"
            else:
                header = f"# File: {filename}\n"
            
            prepared_files.append(header + compressed)
            total_compression += ratio
        
        avg_compression = total_compression / len(files) if files else 1.0
        
        self.logger.info(f"Prepared {len(files)} files, avg compression: {avg_compression:.1f}x")
        
        return "\n\n".join(prepared_files)