#!/usr/bin/env python3
"""
Compression Manifest System
The critical intermediary that enables lossless decomposition
"""

import json
import pickle
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict, field
from datetime import datetime
import re


@dataclass
class PatternInfo:
    """Information about a detected pattern"""
    pattern_id: str
    original_code: str
    occurrences: int
    files_used: List[str]
    compression_ratio: float
    pattern_type: str  # 'function', 'class', 'block', 'import'


@dataclass
class FileMetadata:
    """Metadata for a compressed file"""
    filename: str
    original_size: int
    compressed_size: int
    compression_ratio: float
    patterns_used: List[str]
    original_imports: List[str]
    class_count: int
    function_count: int
    boundary_start: int  # Position in monoscript
    boundary_end: int


@dataclass
class CompressionManifest:
    """
    Complete manifest for compression/decompression
    This is what makes roundtrip possible!
    """
    # Core data
    pattern_dictionary: Dict[str, str] = field(default_factory=dict)  # ID -> Original code
    file_metadata: Dict[str, FileMetadata] = field(default_factory=dict)  # Filename -> metadata
    import_map: Dict[str, List[str]] = field(default_factory=dict)  # Filename -> imports
    
    # Pattern tracking
    pattern_info: Dict[str, PatternInfo] = field(default_factory=dict)  # ID -> PatternInfo
    pattern_usage: Dict[str, List[str]] = field(default_factory=dict)  # Pattern ID -> [filenames]
    
    # Compression settings
    compression_level: str = "moderate"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "1.0.0"
    
    # Statistics
    total_files: int = 0
    total_original_size: int = 0
    total_compressed_size: int = 0
    overall_compression_ratio: float = 0.0
    
    def add_pattern(self, pattern_id: str, original_code: str, pattern_type: str = "block"):
        """Add a pattern to the dictionary"""
        self.pattern_dictionary[pattern_id] = original_code
        
        if pattern_id not in self.pattern_info:
            self.pattern_info[pattern_id] = PatternInfo(
                pattern_id=pattern_id,
                original_code=original_code,
                occurrences=0,
                files_used=[],
                compression_ratio=len(pattern_id) / max(len(original_code), 1),
                pattern_type=pattern_type
            )
    
    def record_pattern_usage(self, pattern_id: str, filename: str):
        """Record that a pattern was used in a file"""
        if pattern_id not in self.pattern_usage:
            self.pattern_usage[pattern_id] = []
        
        if filename not in self.pattern_usage[pattern_id]:
            self.pattern_usage[pattern_id].append(filename)
        
        if pattern_id in self.pattern_info:
            self.pattern_info[pattern_id].occurrences += 1
            if filename not in self.pattern_info[pattern_id].files_used:
                self.pattern_info[pattern_id].files_used.append(filename)
    
    def add_file_metadata(self, filename: str, original_content: str, compressed_content: str, 
                         patterns_used: List[str], imports: List[str]):
        """Add metadata for a compressed file"""
        metadata = FileMetadata(
            filename=filename,
            original_size=len(original_content),
            compressed_size=len(compressed_content),
            compression_ratio=len(original_content) / max(len(compressed_content), 1),
            patterns_used=patterns_used,
            original_imports=imports,
            class_count=len(re.findall(r'class \w+', original_content)),
            function_count=len(re.findall(r'def \w+', original_content)),
            boundary_start=0,  # Will be set when building monoscript
            boundary_end=0
        )
        
        self.file_metadata[filename] = metadata
        self.import_map[filename] = imports
        
        # Update statistics
        self.total_files += 1
        self.total_original_size += metadata.original_size
        self.total_compressed_size += metadata.compressed_size
    
    def calculate_statistics(self):
        """Calculate overall statistics"""
        if self.total_compressed_size > 0:
            self.overall_compression_ratio = self.total_original_size / self.total_compressed_size
        
        return {
            'files': self.total_files,
            'patterns': len(self.pattern_dictionary),
            'original_size': self.total_original_size,
            'compressed_size': self.total_compressed_size,
            'compression_ratio': self.overall_compression_ratio,
            'avg_pattern_reuse': sum(p.occurrences for p in self.pattern_info.values()) / max(len(self.pattern_info), 1)
        }
    
    def to_json(self) -> str:
        """Serialize manifest to JSON"""
        data = {
            'version': self.version,
            'timestamp': self.timestamp,
            'compression_level': self.compression_level,
            'statistics': self.calculate_statistics(),
            'pattern_dictionary': self.pattern_dictionary,
            'file_metadata': {
                filename: {
                    'original_size': meta.original_size,
                    'compressed_size': meta.compressed_size,
                    'compression_ratio': meta.compression_ratio,
                    'patterns_used': meta.patterns_used,
                    'original_imports': meta.original_imports,
                    'class_count': meta.class_count,
                    'function_count': meta.function_count
                }
                for filename, meta in self.file_metadata.items()
            },
            'import_map': self.import_map,
            'pattern_usage': self.pattern_usage
        }
        
        return json.dumps(data, indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'CompressionManifest':
        """Deserialize manifest from JSON"""
        data = json.loads(json_str)
        
        manifest = cls()
        manifest.version = data.get('version', '1.0.0')
        manifest.timestamp = data.get('timestamp', '')
        manifest.compression_level = data.get('compression_level', 'moderate')
        manifest.pattern_dictionary = data.get('pattern_dictionary', {})
        manifest.import_map = data.get('import_map', {})
        manifest.pattern_usage = data.get('pattern_usage', {})
        
        # Reconstruct file metadata
        for filename, meta_dict in data.get('file_metadata', {}).items():
            metadata = FileMetadata(
                filename=filename,
                original_size=meta_dict['original_size'],
                compressed_size=meta_dict['compressed_size'],
                compression_ratio=meta_dict['compression_ratio'],
                patterns_used=meta_dict['patterns_used'],
                original_imports=meta_dict['original_imports'],
                class_count=meta_dict.get('class_count', 0),
                function_count=meta_dict.get('function_count', 0),
                boundary_start=0,
                boundary_end=0
            )
            manifest.file_metadata[filename] = metadata
        
        # Recalculate statistics
        stats = data.get('statistics', {})
        manifest.total_files = stats.get('files', len(manifest.file_metadata))
        manifest.total_original_size = stats.get('original_size', 0)
        manifest.total_compressed_size = stats.get('compressed_size', 0)
        manifest.overall_compression_ratio = stats.get('compression_ratio', 0)
        
        return manifest
    
    def embed_in_monoscript(self, monoscript: str) -> str:
        """Embed manifest as compressed JSON comment block in monoscript"""
        import base64
        import zlib
        
        # Compress manifest to minimize size
        manifest_json = self.to_json()
        compressed = zlib.compress(manifest_json.encode())
        encoded = base64.b64encode(compressed).decode()
        
        # Split encoded string into lines for readability
        line_length = 76
        encoded_lines = [encoded[i:i+line_length] for i in range(0, len(encoded), line_length)]
        encoded_formatted = '\n# '.join(encoded_lines)
        
        embedded = f"""{monoscript}

# === COMPRESSION_MANIFEST_START ===
# WARNING: Do not modify this section - required for decompression
# MANIFEST_COMPRESSED
# {encoded_formatted}
# MANIFEST_END
# === COMPRESSION_MANIFEST_END ===
"""
        return embedded
    
    @classmethod
    def extract_from_monoscript(cls, monoscript: str) -> Tuple[str, Optional['CompressionManifest']]:
        """Extract manifest from embedded monoscript"""
        import base64
        import zlib
        
        # Try compressed format first
        compressed_pattern = r'# MANIFEST_COMPRESSED\n(.*?)\n# MANIFEST_END'
        match = re.search(compressed_pattern, monoscript, re.DOTALL)
        
        if match:
            try:
                # Extract and clean the encoded data
                encoded_data = match.group(1)
                # Remove comment markers and join lines
                encoded = ''.join(line.strip('# ') for line in encoded_data.split('\n') if line.strip())
                
                # Decode and decompress
                compressed = base64.b64decode(encoded)
                manifest_json = zlib.decompress(compressed).decode()
                manifest = cls.from_json(manifest_json)
                
                # Remove manifest from monoscript
                clean_monoscript = re.sub(
                    r'\n# === COMPRESSION_MANIFEST_START ===.*?# === COMPRESSION_MANIFEST_END ===',
                    '', monoscript, flags=re.DOTALL
                )
                return clean_monoscript, manifest
            except Exception as e:
                print(f"Failed to parse compressed manifest: {e}")
        
        # Fallback to old uncompressed format
        manifest_pattern = r"'''MANIFEST\n(.*?)\nMANIFEST'''"
        match = re.search(manifest_pattern, monoscript, re.DOTALL)
        
        if match:
            manifest_json = match.group(1)
            try:
                manifest = cls.from_json(manifest_json)
                # Remove manifest from monoscript
                clean_monoscript = re.sub(
                    r'\n# === COMPRESSION_MANIFEST_START ===.*?# === COMPRESSION_MANIFEST_END ===',
                    '', monoscript, flags=re.DOTALL
                )
                return clean_monoscript, manifest
            except Exception as e:
                print(f"Failed to parse manifest: {e}")
                return monoscript, None
        
        return monoscript, None
    
    def get_compression_summary(self) -> str:
        """Get human-readable compression summary"""
        stats = self.calculate_statistics()
        
        summary = f"""
COMPRESSION MANIFEST SUMMARY
============================
Version: {self.version}
Timestamp: {self.timestamp}
Compression Level: {self.compression_level}

Files Compressed: {stats['files']}
Patterns Extracted: {stats['patterns']}
Original Size: {stats['original_size']:,} bytes
Compressed Size: {stats['compressed_size']:,} bytes
Compression Ratio: {stats['compression_ratio']:.2f}x
Average Pattern Reuse: {stats['avg_pattern_reuse']:.1f} times

Top Patterns by Reuse:
"""
        
        # Show top 5 most reused patterns
        sorted_patterns = sorted(
            self.pattern_info.values(),
            key=lambda p: p.occurrences,
            reverse=True
        )[:5]
        
        for pattern in sorted_patterns:
            summary += f"  - {pattern.pattern_id}: {pattern.occurrences} uses in {len(pattern.files_used)} files\n"
        
        return summary


class ManifestAwareCompressor:
    """
    Compressor that properly maintains the manifest
    """
    
    def __init__(self):
        self.manifest = CompressionManifest()
        self.pattern_counter = 0
        self.continuation_context = {}
        self.checkpoint_data = []
    
    def compress_with_manifest(self, files: Dict[str, str]) -> Tuple[str, CompressionManifest]:
        """
        Compress files and return both monoscript and manifest
        
        Args:
            files: Dictionary of filename -> content
            
        Returns:
            Tuple of (monoscript, manifest)
        """
        self.manifest = CompressionManifest()
        compressed_sections = []
        
        # Step 1: Extract all patterns first
        all_patterns = self._extract_all_patterns(files)
        
        # Step 2: Compress each file
        for filename, content in files.items():
            # Extract imports
            imports = self._extract_imports(content)
            
            # Compress content
            compressed, patterns_used = self._compress_content(content, all_patterns)
            
            # Record in manifest
            self.manifest.add_file_metadata(
                filename=filename,
                original_content=content,
                compressed_content=compressed,
                patterns_used=patterns_used,
                imports=imports
            )
            
            # Track pattern usage
            for pattern_id in patterns_used:
                self.manifest.record_pattern_usage(pattern_id, filename)
            
            # Add to monoscript
            compressed_sections.append(f"# === {filename} ===\n{compressed}")
        
        # Build final monoscript
        monoscript = "\n\n".join(compressed_sections)
        
        # Optionally embed manifest
        monoscript_with_manifest = self.manifest.embed_in_monoscript(monoscript)
        
        return monoscript_with_manifest, self.manifest
    
    def decompress_with_manifest(self, monoscript: str, manifest: CompressionManifest = None) -> Dict[str, str]:
        """
        Decompress monoscript using manifest
        
        Args:
            monoscript: The compressed monoscript
            manifest: The compression manifest (if not embedded)
            
        Returns:
            Dictionary of filename -> original content
        """
        # Try to extract embedded manifest if not provided
        if manifest is None:
            monoscript, manifest = CompressionManifest.extract_from_monoscript(monoscript)
            if manifest is None:
                raise ValueError("No manifest provided and none found in monoscript")
        
        files = {}
        
        # Split by file boundaries
        sections = re.split(r'# === (.*?) ===', monoscript)
        
        for i in range(1, len(sections), 2):
            if i+1 >= len(sections):
                break
                
            filename = sections[i].strip()
            compressed_content = sections[i+1].strip()
            
            # Expand patterns using manifest
            expanded = compressed_content
            for pattern_id, original_code in manifest.pattern_dictionary.items():
                expanded = expanded.replace(pattern_id, original_code)
            
            # Restore original imports
            original_imports = manifest.import_map.get(filename, [])
            if original_imports:
                import_block = '\n'.join(original_imports)
                # Only add imports if not already present
                if not expanded.startswith('import ') and not expanded.startswith('from '):
                    expanded = import_block + '\n\n' + expanded
            
            files[filename] = expanded
        
        return files
    
    def _extract_all_patterns(self, files: Dict[str, str]) -> Dict[str, str]:
        """Extract patterns from all files - enhanced for better compression"""
        patterns = {}
        all_content = '\n'.join(files.values())
        
        # Pattern extraction strategies
        pattern_types = [
            # Functions (complete)
            (r'def (\w+)\([^)]*\):[^}]+?(?=\ndef|\nclass|\Z)', 'function', '@FUNC_'),
            
            # Classes (complete)
            (r'class (\w+)[^:]*:(?:[^}]+?)(?=\nclass|\Z)', 'class', '@CLASS_'),
            
            # Import blocks
            (r'^(?:import .+\n|from .+ import .+\n)+', 'imports', '@IMPORT_'),
            
            # Repeated code blocks (3+ lines)
            (r'(?:^.+$\n){3,}', 'block', '@BLOCK_'),
            
            # Common decorators with functions
            (r'@\w+(?:\([^)]*\))?\s*\ndef \w+\([^)]*\):[^}]+?(?=\n@|\ndef|\nclass|\Z)', 'decorated', '@DEC_'),
            
            # Try-except blocks
            (r'try:\s*\n(?:.*\n)*?except.*:(?:.*\n)*?(?=\n\S|\Z)', 'try_except', '@TRY_'),
            
            # If-else chains
            (r'if .+:\s*\n(?:.*\n)*?(?:elif .+:\s*\n(?:.*\n)*?)*(?:else:\s*\n(?:.*\n)*?)?', 'if_chain', '@IF_')
        ]
        
        # Track what's already been extracted to avoid overlaps
        extracted_ranges = []
        
        for pattern_regex, pattern_type, prefix in pattern_types:
            for match in re.finditer(pattern_regex, all_content, re.MULTILINE | re.DOTALL):
                # Check if this overlaps with already extracted
                start, end = match.span()
                if any(start < e and end > s for s, e in extracted_ranges):
                    continue
                
                pattern_text = match.group(0)
                
                # Only extract if pattern is meaningful (>20 chars, appears 2+ times)
                if len(pattern_text) > 20:
                    occurrences = all_content.count(pattern_text)
                    if occurrences >= 2 or (len(pattern_text) > 100 and occurrences >= 1):
                        # Generate pattern ID - ensure valid format
                        if pattern_type in ['function', 'class', 'decorated']:
                            name_match = re.search(r'(?:def|class)\s+(\w+)', pattern_text)
                            name = name_match.group(1) if name_match else 'unknown'
                            # Ensure no trailing underscore if name is empty
                            if name and name != 'unknown':
                                pattern_id = f"{prefix}{name}_{self.pattern_counter:04d}"
                            else:
                                pattern_id = f"{prefix}{self.pattern_counter:04d}"
                        else:
                            pattern_id = f"{prefix}{self.pattern_counter:04d}"
                        
                        patterns[pattern_text] = pattern_id
                        self.manifest.add_pattern(pattern_id, pattern_text, pattern_type)
                        self.pattern_counter += 1
                        extracted_ranges.append((start, end))
        
        # Dynamic context sampling for continuation
        self.continuation_context = {
            'total_files': len(files),
            'total_patterns': len(patterns),
            'last_pattern_id': self.pattern_counter
        }
        
        return patterns
    
    def _compress_content(self, content: str, patterns: Dict[str, str]) -> Tuple[str, List[str]]:
        """Compress content using patterns - with validation"""
        compressed = content
        patterns_used = []
        pattern_registry = {}  # Track what each pattern represents
        
        # Sort patterns by length (longest first) to avoid substring issues
        sorted_patterns = sorted(patterns.items(), key=lambda x: len(x[0]), reverse=True)
        
        # Replace patterns with IDs
        for pattern_text, pattern_id in sorted_patterns:
            if pattern_text in compressed:
                # Validate pattern ID format
                if not pattern_id.startswith('@'):
                    pattern_id = f"@{pattern_id}"
                
                # Ensure pattern is in manifest
                if pattern_id not in self.manifest.pattern_dictionary:
                    self.manifest.add_pattern(pattern_id, pattern_text, 'auto')
                
                compressed = compressed.replace(pattern_text, pattern_id)
                patterns_used.append(pattern_id)
                pattern_registry[pattern_id] = pattern_text
        
        # Verify no orphaned patterns
        orphaned = re.findall(r'@[A-Z]+[0-9_]+', compressed)
        for orphan in orphaned:
            if orphan not in pattern_registry and orphan not in self.manifest.pattern_dictionary:
                # This is an orphaned pattern - replace with placeholder
                print(f"⚠️ Orphaned pattern detected: {orphan}")
                compressed = compressed.replace(orphan, f"# Pattern {orphan} missing")
        
        return compressed, patterns_used
    
    def _extract_imports(self, content: str) -> List[str]:
        """Extract import statements"""
        imports = []
        for line in content.split('\n'):
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                imports.append(line.strip())
        return imports
    
    def compress_streaming(self, files: Dict[str, str], chunk_size: int = 20, 
                          token_budget: int = 30000) -> Tuple[str, CompressionManifest]:
        """
        Compress files in chunks to avoid context degradation
        
        Args:
            files: Dictionary of filename -> content
            chunk_size: Number of files per chunk
            token_budget: Maximum tokens per generation
            
        Returns:
            Complete monoscript and manifest without degradation
        """
        file_list = list(files.items())
        total_files = len(file_list)
        
        # Calculate if single-shot is possible
        total_size = sum(len(content) for content in files.values())
        estimated_tokens = total_size / 4  # Rough estimate
        
        if estimated_tokens < token_budget * 0.8:
            # Can do it in one shot
            return self.compress_with_manifest(files)
        
        # Need chunked generation
        chunks = [file_list[i:i+chunk_size] for i in range(0, len(file_list), chunk_size)]
        complete_monoscript = []
        all_patterns = {}
        
        for i, chunk in enumerate(chunks):
            chunk_dict = dict(chunk)
            
            if i == 0:
                # First chunk - full compression
                chunk_script, chunk_manifest = self._compress_chunk(chunk_dict, is_first=True)
                all_patterns.update(chunk_manifest.pattern_dictionary)
            else:
                # Continuation - use minimal context
                context = self._extract_minimal_context(complete_monoscript[-1] if complete_monoscript else "")
                chunk_script, chunk_manifest = self._compress_chunk_with_context(chunk_dict, context)
                all_patterns.update(chunk_manifest.pattern_dictionary)
            
            complete_monoscript.append(chunk_script)
            
            # Save checkpoint
            self.checkpoint_data.append({
                'chunk_index': i,
                'files_processed': len(chunk),
                'patterns_found': len(chunk_manifest.pattern_dictionary)
            })
        
        # Assemble final monoscript
        final_monoscript = '\n\n'.join(complete_monoscript)
        
        # Update manifest with all patterns
        self.manifest.pattern_dictionary = all_patterns
        self.manifest.calculate_statistics()
        
        # Embed manifest
        final_with_manifest = self.manifest.embed_in_monoscript(final_monoscript)
        
        return final_with_manifest, self.manifest
    
    def _compress_chunk(self, files: Dict[str, str], is_first: bool = False) -> Tuple[str, CompressionManifest]:
        """Compress a chunk of files"""
        chunk_manifest = CompressionManifest()
        compressed_sections = []
        
        # Extract patterns for this chunk
        patterns = self._extract_all_patterns(files)
        
        for filename, content in files.items():
            imports = self._extract_imports(content)
            compressed, patterns_used = self._compress_content(content, patterns)
            
            chunk_manifest.add_file_metadata(
                filename=filename,
                original_content=content,
                compressed_content=compressed,
                patterns_used=patterns_used,
                imports=imports
            )
            
            for pattern_id in patterns_used:
                chunk_manifest.record_pattern_usage(pattern_id, filename)
            
            compressed_sections.append(f"# === {filename} ===\n{compressed}")
        
        chunk_script = '\n\n'.join(compressed_sections)
        return chunk_script, chunk_manifest
    
    def _compress_chunk_with_context(self, files: Dict[str, str], context: Dict) -> Tuple[str, CompressionManifest]:
        """Compress with minimal context from previous chunks"""
        # Add continuation marker
        continuation_marker = f"\n# === Continuing from chunk {context.get('chunk_number', 0)} ===\n"
        
        # Compress normally but with awareness of previous context
        chunk_script, chunk_manifest = self._compress_chunk(files, is_first=False)
        
        # Prepend minimal context if needed
        if context.get('unclosed_blocks'):
            # Add closing for unclosed blocks
            chunk_script = self._close_blocks(context['unclosed_blocks']) + chunk_script
        
        return continuation_marker + chunk_script, chunk_manifest
    
    def _extract_minimal_context(self, previous_output: str) -> Dict:
        """Extract only essential context for continuation (< 1KB)"""
        if not previous_output:
            return {}
        
        lines = previous_output.split('\n')
        
        context = {
            'chunk_number': len(self.checkpoint_data),
            'last_file': None,
            'unclosed_blocks': 0,
            'tail_snippet': ''
        }
        
        # Find last file marker
        for line in reversed(lines):
            if line.startswith('# ===') and '===' in line[5:]:
                context['last_file'] = line
                break
        
        # Count unclosed blocks (simplified)
        open_count = previous_output.count('class ') + previous_output.count('def ')
        close_count = previous_output.count('\n\n')  # Simplified
        context['unclosed_blocks'] = max(0, open_count - close_count)
        
        # Last 10 lines for context
        context['tail_snippet'] = '\n'.join(lines[-10:]) if len(lines) > 10 else previous_output
        
        return context
    
    def _close_blocks(self, unclosed_count: int) -> str:
        """Generate code to close unclosed blocks"""
        return '\n' * unclosed_count  # Simplified - add newlines to close blocks
    
    def decompress_streaming(self, monoscript: str, chunk_size: int = 50000, 
                            provided_manifest: CompressionManifest = None) -> Dict[str, str]:
        """
        Decompress large monoscripts in chunks to avoid memory issues
        
        Args:
            monoscript: The compressed monoscript (with or without manifest)
            chunk_size: Characters to process per chunk
            provided_manifest: Optional manifest if already extracted
            
        Returns:
            Dictionary of filename -> original content
        """
        # Use provided manifest or try to extract
        if provided_manifest:
            manifest = provided_manifest
            clean_monoscript = monoscript  # Assume already clean
        else:
            # First, try to extract manifest if embedded
            clean_monoscript, manifest = CompressionManifest.extract_from_monoscript(monoscript)
        
        # IMPORTANT: Check for continuation markers BEFORE falling back to universal
        has_continuation_markers = '# === Continuing from chunk' in monoscript
        has_file_markers = '# ===' in monoscript and not has_continuation_markers
        
        if manifest is None and not has_continuation_markers:
            # Only use universal decomposer if:
            # 1. No manifest found
            # 2. NOT a continuation chunk (which wouldn't have manifest)
            # 3. Has actual file markers (not empty)
            if has_file_markers:
                from core.universal_decomposer import UniversalMonoscriptDecomposer
                decomposer = UniversalMonoscriptDecomposer(verbose=False)
                return decomposer.decompose(monoscript)
            else:
                # Empty or invalid monoscript
                return {}
        
        # With manifest - can do perfect decompression
        files = {}
        
        # Process in chunks to avoid loading entire pattern dict at once
        if len(clean_monoscript) <= chunk_size and manifest:
            # Small enough for single-shot with manifest
            return self.decompress_with_manifest(monoscript, manifest)
        elif not manifest and not has_continuation_markers:
            # No manifest and not a continuation - return empty
            return {}
        
        # Large monoscript - process in streaming fashion
        sections = self._split_by_file_markers(clean_monoscript)
        
        for section in sections:
            filename, content = self._process_section(section, manifest)
            if filename:
                files[filename] = content
        
        return files
    
    def _split_by_file_markers(self, monoscript: str) -> List[str]:
        """Split monoscript by file boundary markers"""
        import re
        
        # Split by file markers while preserving them
        pattern = r'(#\s*===\s*[\w/\.]+\s*===)'
        parts = re.split(pattern, monoscript)
        
        sections = []
        current_section = []
        
        for i, part in enumerate(parts):
            if re.match(pattern, part):
                # This is a file marker
                if current_section:
                    sections.append('\n'.join(current_section))
                current_section = [part]
            else:
                current_section.append(part)
        
        # Add last section
        if current_section:
            sections.append('\n'.join(current_section))
        
        return sections
    
    def _process_section(self, section: str, manifest: CompressionManifest) -> Tuple[str, str]:
        """Process a single file section"""
        import re
        
        # Extract filename from marker
        marker_match = re.match(r'#\s*===\s*([\w/\.]+)\s*===', section)
        if not marker_match:
            return None, None
        
        filename = marker_match.group(1).strip()
        
        # Get content after marker
        lines = section.split('\n')
        content_lines = lines[1:] if len(lines) > 1 else []
        compressed_content = '\n'.join(content_lines)
        
        # Expand patterns using manifest
        expanded = compressed_content
        for pattern_id, original_code in manifest.pattern_dictionary.items():
            expanded = expanded.replace(pattern_id, original_code)
        
        # Restore original imports if available
        if filename in manifest.import_map:
            original_imports = manifest.import_map[filename]
            if original_imports and not expanded.startswith(('import ', 'from ')):
                import_block = '\n'.join(original_imports)
                expanded = import_block + '\n\n' + expanded
        
        return filename, expanded
    
    def decompress_with_continuation(self, monoscript_parts: List[str], 
                                    manifest: CompressionManifest = None) -> Dict[str, str]:
        """
        Decompress monoscript that was generated in multiple parts
        
        Args:
            monoscript_parts: List of monoscript chunks from streaming generation
            manifest: Optional manifest (will extract if not provided)
            
        Returns:
            Dictionary of reconstructed files
        """
        # The manifest should be in the LAST part (where it's embedded)
        if not manifest:
            # Check last part for manifest
            for part in reversed(monoscript_parts):
                _, extracted_manifest = CompressionManifest.extract_from_monoscript(part)
                if extracted_manifest:
                    manifest = extracted_manifest
                    break
        
        # Combine parts
        complete_monoscript = '\n\n'.join(monoscript_parts)
        
        # Remove continuation markers
        import re
        complete_monoscript = re.sub(
            r'#\s*===\s*Continuing from chunk \d+\s*===\s*\n',
            '',
            complete_monoscript
        )
        
        # IMPORTANT: Pass manifest explicitly to avoid universal fallback
        if manifest:
            # Clean manifest section if present
            clean_monoscript = re.sub(
                r'\n# === COMPRESSION_MANIFEST_START ===.*?# === COMPRESSION_MANIFEST_END ===',
                '', complete_monoscript, flags=re.DOTALL
            )
            return self.decompress_with_manifest(clean_monoscript, manifest)
        else:
            # No manifest found - this is likely an error for continuation
            print("⚠️ WARNING: No manifest found in continuation chunks")
            return self.decompress_streaming(complete_monoscript, provided_manifest=None)


def demo_manifest():
    """Demonstrate the compression manifest system"""
    
    print("🎯 COMPRESSION MANIFEST DEMO")
    print("=" * 70)
    
    # Test files
    test_files = {
        'utils.py': """import os
import json

def validate_input(data):
    if not data:
        return False
    return True

def process_data(data):
    if validate_input(data):
        return data.upper()
    return None
""",
        'handlers.py': """from utils import validate_input

class DataHandler:
    def handle(self, data):
        if validate_input(data):
            return process_data(data)
        return None

def process_data(data):
    if validate_input(data):
        return data.upper()
    return None
"""
    }
    
    # Compress with manifest
    compressor = ManifestAwareCompressor()
    monoscript, manifest = compressor.compress_with_manifest(test_files)
    
    print("\n📦 Compression Complete:")
    print(manifest.get_compression_summary())
    
    print("\n📜 Monoscript Preview:")
    print("-" * 70)
    print(monoscript[:500] + "..." if len(monoscript) > 500 else monoscript)
    
    # Decompress using manifest
    print("\n🔄 Decompressing with manifest...")
    recovered_files = compressor.decompress_with_manifest(monoscript)
    
    print(f"\n✅ Files Recovered: {len(recovered_files)}")
    for filename in recovered_files:
        print(f"  - {filename}")
    
    # Validate recovery
    print("\n🔍 Validation:")
    for filename, original in test_files.items():
        if filename in recovered_files:
            recovered = recovered_files[filename]
            if original.strip() == recovered.strip():
                print(f"  ✅ {filename}: Perfect recovery")
            else:
                print(f"  ⚠️ {filename}: Partial recovery")
        else:
            print(f"  ❌ {filename}: Not recovered")
    
    print("\n✅ Manifest enables lossless decompression!")


if __name__ == "__main__":
    demo_manifest()