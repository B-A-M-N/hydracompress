import os
import zipfile
import tarfile
import json
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import mimetypes
import chardet

class FileHandler:
    """Handle various file operations for HydraCompress"""
    
    @staticmethod
    def detect_encoding(file_bytes: bytes) -> str:
        """Detect file encoding"""
        result = chardet.detect(file_bytes)
        return result['encoding'] or 'utf-8'
    
    @staticmethod
    def read_file_safely(file_bytes: bytes, filename: str = "") -> Tuple[str, bool]:
        """Safely read file content with encoding detection"""
        try:
            # Try UTF-8 first
            content = file_bytes.decode('utf-8')
            return content, True
        except UnicodeDecodeError:
            try:
                # Detect encoding
                encoding = FileHandler.detect_encoding(file_bytes)
                content = file_bytes.decode(encoding)
                return content, True
            except Exception as e:
                # Return error message
                return f"Could not decode {filename}: {str(e)}", False
    
    @staticmethod
    def extract_archive(file_bytes: bytes, filename: str) -> List[Dict[str, str]]:
        """Extract files from archive (zip, tar, tar.gz)"""
        extracted_files = []
        
        # Determine archive type
        if filename.endswith('.zip'):
            import io
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
                for file_info in zf.filelist:
                    if not file_info.is_dir():
                        try:
                            content = zf.read(file_info.filename)
                            text_content, success = FileHandler.read_file_safely(content, file_info.filename)
                            if success:
                                extracted_files.append({
                                    'name': file_info.filename,
                                    'content': text_content,
                                    'size': file_info.file_size
                                })
                        except Exception as e:
                            pass  # Skip files that can't be read
        
        elif filename.endswith(('.tar', '.tar.gz', '.tgz')):
            import io
            mode = 'r:gz' if filename.endswith(('.tar.gz', '.tgz')) else 'r'
            with tarfile.open(fileobj=io.BytesIO(file_bytes), mode=mode) as tf:
                for member in tf.getmembers():
                    if member.isfile():
                        try:
                            content = tf.extractfile(member).read()
                            text_content, success = FileHandler.read_file_safely(content, member.name)
                            if success:
                                extracted_files.append({
                                    'name': member.name,
                                    'content': text_content,
                                    'size': member.size
                                })
                        except Exception as e:
                            pass  # Skip files that can't be read
        
        return extracted_files
    
    @staticmethod
    def filter_files_by_extension(files: List[Dict], 
                                 extensions: Optional[List[str]] = None) -> List[Dict]:
        """Filter files by extension"""
        if not extensions:
            # Default code file extensions
            extensions = [
                '.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.hpp',
                '.cs', '.rb', '.go', '.rs', '.swift', '.kt', '.scala',
                '.r', '.php', '.jsx', '.tsx', '.vue', '.sql', '.sh',
                '.yaml', '.yml', '.json', '.xml', '.html', '.css', '.md'
            ]
        
        filtered = []
        for file in files:
            ext = Path(file['name']).suffix.lower()
            if ext in extensions:
                filtered.append(file)
        
        return filtered
    
    @staticmethod
    def group_files_by_directory(files: List[Dict]) -> Dict[str, List[Dict]]:
        """Group files by directory structure"""
        grouped = {}
        
        for file in files:
            path = Path(file['name'])
            dir_path = str(path.parent)
            
            if dir_path not in grouped:
                grouped[dir_path] = []
            
            grouped[dir_path].append(file)
        
        return grouped
    
    @staticmethod
    def estimate_compression_potential(content: str) -> Dict:
        """Estimate how well content will compress"""
        lines = content.split('\n')
        
        # Count patterns
        import_count = sum(1 for line in lines if 'import' in line)
        function_count = sum(1 for line in lines if 'def ' in line or 'function ' in line)
        class_count = sum(1 for line in lines if 'class ' in line)
        comment_count = sum(1 for line in lines if line.strip().startswith(('#', '//', '/*')))
        
        # Calculate repetition score
        unique_lines = len(set(lines))
        total_lines = len(lines)
        repetition_ratio = 1 - (unique_lines / total_lines) if total_lines > 0 else 0
        
        # Estimate compression potential
        potential_score = 0
        
        if repetition_ratio > 0.3:
            potential_score += 30
        if import_count > 10:
            potential_score += 20
        if function_count > 5:
            potential_score += 20
        if class_count > 3:
            potential_score += 15
        if comment_count / total_lines > 0.2:
            potential_score += 15
        
        return {
            'score': min(potential_score, 100),
            'repetition_ratio': repetition_ratio,
            'patterns': {
                'imports': import_count,
                'functions': function_count,
                'classes': class_count,
                'comments': comment_count
            },
            'recommendation': 'High' if potential_score > 70 else 'Medium' if potential_score > 40 else 'Low'
        }
    
    @staticmethod
    def save_compressed_bundle(results: List[Dict], output_path: str) -> bool:
        """Save multiple compressed files as a bundle"""
        try:
            bundle = {
                'version': '1.0',
                'files': []
            }
            
            for result in results:
                bundle['files'].append({
                    'filename': result.get('filename', 'unknown'),
                    'original_size': result['original_size'],
                    'compressed_size': result['compressed_size'],
                    'compression_ratio': result['compression_ratio'],
                    'compressed_data': result['compressed_data'],
                    'decompression_map': result['decompression_map']
                })
            
            with open(output_path, 'w') as f:
                json.dump(bundle, f, indent=2)
            
            return True
        except Exception as e:
            return False
    
    @staticmethod
    def load_compressed_bundle(bundle_path: str) -> Optional[Dict]:
        """Load a compressed bundle file"""
        try:
            with open(bundle_path, 'r') as f:
                bundle = json.load(f)
            return bundle
        except Exception as e:
            return None
    
    @staticmethod
    def validate_file_for_compression(file_bytes: bytes, 
                                     filename: str,
                                     max_size_mb: int = 10) -> Tuple[bool, str]:
        """Validate if file is suitable for compression"""
        
        # Check file size
        size_mb = len(file_bytes) / (1024 * 1024)
        if size_mb > max_size_mb:
            return False, f"File too large ({size_mb:.1f}MB > {max_size_mb}MB)"
        
        # Check if binary file
        if FileHandler.is_binary_file(file_bytes):
            return False, "Binary files not supported"
        
        # Try to decode
        content, success = FileHandler.read_file_safely(file_bytes, filename)
        if not success:
            return False, "Could not decode file"
        
        # Check if empty
        if not content.strip():
            return False, "File is empty"
        
        return True, "File is valid"
    
    @staticmethod
    def is_binary_file(file_bytes: bytes, sample_size: int = 1024) -> bool:
        """Check if file is binary"""
        # Check first N bytes for binary characters
        sample = file_bytes[:min(sample_size, len(file_bytes))]
        
        # Count non-text characters
        non_text_chars = 0
        for byte in sample:
            if byte < 32 and byte not in (9, 10, 13):  # Tab, LF, CR
                non_text_chars += 1
        
        # If more than 30% non-text, consider binary
        return non_text_chars / len(sample) > 0.3 if sample else False