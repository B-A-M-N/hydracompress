"""
File Persistence Manager for HydraCompress
Manages persistent storage of uploaded files with deletion capability
"""

import os
import json
import hashlib
from pathlib import Path
from typing import Dict, Optional, List, Tuple
from datetime import datetime
import shutil
import logging

class FilePersistenceManager:
    """
    Manages persistent storage of uploaded files
    - Stores files in local filesystem with metadata
    - Allows deletion when requested
    - Integrates with compression pipeline
    """
    
    def __init__(self, storage_dir: str = "/home/joker/hydracompress/persistent_files"):
        self.storage_dir = Path(storage_dir)
        self.metadata_dir = self.storage_dir / ".metadata"
        self.compressed_dir = self.storage_dir / ".compressed"
        
        # Create directories
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(exist_ok=True)
        self.compressed_dir.mkdir(exist_ok=True)
        
        self.logger = logging.getLogger('FilePersistence')
        
        # Index of all stored files
        self.index_file = self.metadata_dir / "file_index.json"
        self.file_index = self._load_index()
    
    def _load_index(self) -> Dict:
        """Load the file index from disk"""
        if self.index_file.exists():
            with open(self.index_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_index(self):
        """Save the file index to disk"""
        with open(self.index_file, 'w') as f:
            json.dump(self.file_index, f, indent=2)
    
    def _generate_file_id(self, file_path: str, content: bytes) -> str:
        """Generate unique ID for file based on path and content"""
        hasher = hashlib.sha256()
        hasher.update(file_path.encode())
        hasher.update(content)
        return hasher.hexdigest()[:16]
    
    def store_file(self, file_path: str, content: str, 
                   project_name: Optional[str] = None,
                   auto_compress: bool = True) -> Dict:
        """
        Store a file persistently
        
        Args:
            file_path: Original file path/name
            content: File content
            project_name: Optional project association
            auto_compress: Whether to automatically compress
        
        Returns:
            Storage metadata
        """
        
        # Generate file ID
        content_bytes = content.encode('utf-8')
        file_id = self._generate_file_id(file_path, content_bytes)
        
        # Determine storage paths
        file_name = Path(file_path).name
        stored_path = self.storage_dir / file_id / file_name
        metadata_path = self.metadata_dir / f"{file_id}.json"
        
        # Create file directory
        stored_path.parent.mkdir(exist_ok=True)
        
        # Store original file
        with open(stored_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Create metadata
        metadata = {
            'file_id': file_id,
            'original_path': file_path,
            'stored_path': str(stored_path),
            'file_name': file_name,
            'size_bytes': len(content_bytes),
            'size_chars': len(content),
            'project': project_name,
            'upload_time': datetime.now().isoformat(),
            'last_accessed': datetime.now().isoformat(),
            'access_count': 0,
            'compressed': False,
            'compressed_path': None,
            'compression_ratio': None,
            'syntactic_fidelity': None
        }
        
        # Save metadata
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Update index
        self.file_index[file_id] = {
            'file_name': file_name,
            'original_path': file_path,
            'project': project_name,
            'upload_time': metadata['upload_time'],
            'size_bytes': metadata['size_bytes']
        }
        self._save_index()
        
        self.logger.info(f"✅ Stored file: {file_name} (ID: {file_id})")
        
        # Auto-compress if requested
        if auto_compress:
            self._compress_stored_file(file_id, content)
        
        return metadata
    
    def _compress_stored_file(self, file_id: str, content: str):
        """Compress a stored file for efficient storage"""
        try:
            from .hydracompress import HydraCompress
            
            # Initialize compressor
            compressor = HydraCompress()
            
            # Compress the file
            result = compressor.compress(
                content,
                document_id=f"file_{file_id}",
                metadata={'file_id': file_id}
            )
            
            if result and result.get('compression_ratio', 0) > 1.0:
                # Store compressed version
                compressed_path = self.compressed_dir / f"{file_id}.compressed"
                with open(compressed_path, 'w') as f:
                    json.dump({
                        'compressed_data': result['compressed_data'],
                        'decompression_map': result.get('decompression_map', {}),
                        'patterns': result.get('patterns', {}),
                        'fidelity': result.get('fidelity_scores', {})
                    }, f)
                
                # Update metadata
                metadata_path = self.metadata_dir / f"{file_id}.json"
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                
                metadata['compressed'] = True
                metadata['compressed_path'] = str(compressed_path)
                metadata['compression_ratio'] = result.get('compression_ratio', 1.0)
                metadata['syntactic_fidelity'] = result.get('fidelity_scores', {}).get('syntactic', 0)
                
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2)
                
                self.logger.info(f"   Compressed {file_id}: {metadata['compression_ratio']:.1f}x ratio")
        except Exception as e:
            self.logger.warning(f"   Could not compress {file_id}: {e}")
    
    def get_file(self, file_id: str, use_compressed: bool = False) -> Optional[str]:
        """
        Retrieve a stored file
        
        Args:
            file_id: File ID to retrieve
            use_compressed: Whether to return compressed version if available
        
        Returns:
            File content or None if not found
        """
        
        # Load metadata
        metadata_path = self.metadata_dir / f"{file_id}.json"
        if not metadata_path.exists():
            return None
        
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        # Update access info
        metadata['last_accessed'] = datetime.now().isoformat()
        metadata['access_count'] = metadata.get('access_count', 0) + 1
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Return compressed if requested and available
        if use_compressed and metadata.get('compressed'):
            compressed_path = Path(metadata['compressed_path'])
            if compressed_path.exists():
                with open(compressed_path, 'r') as f:
                    return json.load(f)
        
        # Return original
        stored_path = Path(metadata['stored_path'])
        if stored_path.exists():
            with open(stored_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        return None
    
    def delete_file(self, file_id: str) -> bool:
        """
        Delete a stored file
        
        Args:
            file_id: File ID to delete
        
        Returns:
            True if deleted, False if not found
        """
        
        # Check if file exists
        if file_id not in self.file_index:
            return False
        
        # Load metadata
        metadata_path = self.metadata_dir / f"{file_id}.json"
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            
            # Delete original file
            stored_path = Path(metadata['stored_path'])
            if stored_path.exists():
                # Delete the directory containing the file
                shutil.rmtree(stored_path.parent, ignore_errors=True)
            
            # Delete compressed version if exists
            if metadata.get('compressed_path'):
                compressed_path = Path(metadata['compressed_path'])
                if compressed_path.exists():
                    compressed_path.unlink()
            
            # Delete metadata
            metadata_path.unlink()
        
        # Remove from index
        del self.file_index[file_id]
        self._save_index()
        
        self.logger.info(f"🗑️ Deleted file: {file_id}")
        return True
    
    def list_files(self, project: Optional[str] = None) -> List[Dict]:
        """
        List all stored files
        
        Args:
            project: Optional filter by project
        
        Returns:
            List of file metadata
        """
        
        files = []
        for file_id, info in self.file_index.items():
            if project is None or info.get('project') == project:
                files.append({
                    'file_id': file_id,
                    'file_name': info['file_name'],
                    'original_path': info['original_path'],
                    'project': info.get('project'),
                    'upload_time': info['upload_time'],
                    'size_bytes': info['size_bytes']
                })
        
        # Sort by upload time (newest first)
        files.sort(key=lambda x: x['upload_time'], reverse=True)
        return files
    
    def get_file_metadata(self, file_id: str) -> Optional[Dict]:
        """Get detailed metadata for a file"""
        
        metadata_path = self.metadata_dir / f"{file_id}.json"
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                return json.load(f)
        return None
    
    def search_files(self, query: str) -> List[Dict]:
        """
        Search for files by name or path
        
        Args:
            query: Search query
        
        Returns:
            List of matching files
        """
        
        query_lower = query.lower()
        matches = []
        
        for file_id, info in self.file_index.items():
            if (query_lower in info['file_name'].lower() or 
                query_lower in info['original_path'].lower()):
                matches.append({
                    'file_id': file_id,
                    'file_name': info['file_name'],
                    'original_path': info['original_path'],
                    'project': info.get('project'),
                    'upload_time': info['upload_time'],
                    'size_bytes': info['size_bytes']
                })
        
        return matches
    
    def cleanup_old_files(self, days: int = 30) -> int:
        """
        Clean up files older than specified days
        
        Args:
            days: Delete files older than this many days
        
        Returns:
            Number of files deleted
        """
        
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count = 0
        
        for file_id in list(self.file_index.keys()):
            info = self.file_index[file_id]
            upload_time = datetime.fromisoformat(info['upload_time'])
            
            if upload_time < cutoff_date:
                if self.delete_file(file_id):
                    deleted_count += 1
        
        self.logger.info(f"🧹 Cleaned up {deleted_count} old files")
        return deleted_count
    
    def get_storage_stats(self) -> Dict:
        """Get storage statistics"""
        
        total_files = len(self.file_index)
        total_size = sum(info['size_bytes'] for info in self.file_index.values())
        
        # Count compressed files
        compressed_count = 0
        compressed_size = 0
        
        for file_id in self.file_index:
            metadata = self.get_file_metadata(file_id)
            if metadata and metadata.get('compressed'):
                compressed_count += 1
                compressed_path = Path(metadata['compressed_path'])
                if compressed_path.exists():
                    compressed_size += compressed_path.stat().st_size
        
        return {
            'total_files': total_files,
            'total_size_bytes': total_size,
            'total_size_mb': total_size / (1024 * 1024),
            'compressed_files': compressed_count,
            'compressed_size_bytes': compressed_size,
            'storage_dir': str(self.storage_dir),
            'projects': len(set(info.get('project') for info in self.file_index.values() if info.get('project')))
        }