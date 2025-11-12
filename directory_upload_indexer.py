#!/usr/bin/env python3
"""
Directory Upload and Hierarchical Memory Indexing
Upload entire directories and index all files into the 5-tier memory system
"""

import os
import streamlit as st
from pathlib import Path
import hashlib
import mimetypes
from typing import Dict, List, Optional, Tuple
import json
import time
from datetime import datetime

# Import our hierarchical memory system
from storage.complete_hierarchical_memory import CompleteHierarchicalMemory, MemoryTier
from core.hydracompress import HydraCompress


class DirectoryIndexer:
    """
    Index entire directories into hierarchical memory
    """
    
    def __init__(self, memory_system: CompleteHierarchicalMemory, compressor: HydraCompress):
        self.memory = memory_system
        self.compressor = compressor
        self.supported_extensions = {
            '.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.cpp', '.c', '.h', '.hpp',
            '.cs', '.rb', '.go', '.rs', '.php', '.swift', '.kt', '.scala', '.r',
            '.json', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
            '.md', '.txt', '.rst', '.html', '.css', '.scss', '.less',
            '.sql', '.sh', '.bash', '.zsh', '.fish', '.ps1', '.bat', '.cmd'
        }
        
        self.index_stats = {
            'total_files': 0,
            'indexed_files': 0,
            'skipped_files': 0,
            'total_size': 0,
            'compressed_size': 0,
            'patterns_found': 0,
            'tiers': {tier.value: 0 for tier in MemoryTier}
        }
    
    def index_directory(self, directory_path: str, recursive: bool = True, 
                       compress: bool = True, progress_callback=None) -> Dict:
        """
        Index all files in a directory into hierarchical memory
        """
        start_time = time.time()
        directory = Path(directory_path)
        
        if not directory.exists():
            raise ValueError(f"Directory {directory_path} does not exist")
        
        # Get all files
        if recursive:
            files = list(directory.rglob('*'))
        else:
            files = list(directory.glob('*'))
        
        # Filter to supported files
        files = [f for f in files if f.is_file() and f.suffix.lower() in self.supported_extensions]
        
        self.index_stats['total_files'] = len(files)
        
        print(f"\n📂 INDEXING DIRECTORY: {directory_path}")
        print(f"   Found {len(files)} supported files")
        print("=" * 60)
        
        # Index each file
        for i, file_path in enumerate(files, 1):
            if progress_callback:
                progress_callback(i / len(files), f"Indexing {file_path.name}")
            
            try:
                self._index_file(file_path, compress)
                self.index_stats['indexed_files'] += 1
            except Exception as e:
                print(f"   ❌ Error indexing {file_path}: {e}")
                self.index_stats['skipped_files'] += 1
        
        # Run tier migration after bulk indexing
        print("\n🔄 Running tier migration...")
        self.memory.migrate_tiers()
        
        # Get final statistics
        memory_stats = self.memory.get_statistics()
        
        elapsed = time.time() - start_time
        
        # Final report
        print("\n" + "=" * 60)
        print("📊 INDEXING COMPLETE")
        print(f"   Time: {elapsed:.1f} seconds")
        print(f"   Files indexed: {self.index_stats['indexed_files']}/{self.index_stats['total_files']}")
        print(f"   Total size: {self.index_stats['total_size']:,} bytes")
        print(f"   Compressed size: {self.index_stats['compressed_size']:,} bytes")
        
        if self.index_stats['total_size'] > 0:
            ratio = self.index_stats['total_size'] / self.index_stats['compressed_size']
            print(f"   Compression ratio: {ratio:.2f}x")
        
        print("\n📍 Memory Tier Distribution:")
        for tier, stats in memory_stats.items():
            print(f"   {tier}: {stats['count']} entries, {stats['size']:,} bytes")
        
        return {
            'stats': self.index_stats,
            'memory_stats': memory_stats,
            'elapsed': elapsed
        }
    
    def _index_file(self, file_path: Path, compress: bool) -> str:
        """
        Index a single file into hierarchical memory
        """
        # Read file content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Try binary read for non-text files
            with open(file_path, 'rb') as f:
                content = f.read().hex()
        
        original_size = len(content)
        self.index_stats['total_size'] += original_size
        
        # Prepare metadata
        metadata = {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'extension': file_path.suffix,
            'size': original_size,
            'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
            'indexed_at': datetime.now().isoformat()
        }
        
        # Compress if requested
        if compress and original_size > 1000:  # Only compress files > 1KB
            compression_result = self.compressor.compress(
                content, 
                filename=file_path.name
            )
            
            compressed_content = compression_result.get('compressed', content)
            compression_ratio = compression_result.get('compression_ratio', 1.0)
            patterns = compression_result.get('patterns', {})
            
            metadata['compression_ratio'] = compression_ratio
            metadata['patterns_count'] = len(patterns)
            metadata['compressed'] = True
            
            self.index_stats['compressed_size'] += len(compressed_content)
            self.index_stats['patterns_found'] += len(patterns)
            
            # Store compressed version
            entry_id = self.memory.store(compressed_content, metadata)
            
            # Also store patterns separately for cross-file analysis
            if patterns:
                patterns_metadata = {
                    'type': 'patterns',
                    'source_file': str(file_path),
                    'pattern_count': len(patterns)
                }
                self.memory.store(json.dumps(patterns), patterns_metadata)
        else:
            # Store uncompressed
            metadata['compressed'] = False
            self.index_stats['compressed_size'] += original_size
            entry_id = self.memory.store(content, metadata)
        
        print(f"   ✅ {file_path.name} → {entry_id[:8]}... "
              f"({original_size:,} bytes, {metadata.get('compression_ratio', 1.0):.1f}x)")
        
        return entry_id
    
    def search_indexed_files(self, query: str, n_results: int = 10) -> List[Dict]:
        """
        Search indexed files using semantic search
        """
        results = self.memory.semantic_search(query, n_results)
        
        formatted_results = []
        for entry in results:
            if entry.metadata.get('file_path'):
                formatted_results.append({
                    'file': entry.metadata['file_name'],
                    'path': entry.metadata['file_path'],
                    'size': entry.metadata['size'],
                    'tier': entry.tier.value,
                    'access_count': entry.access_count,
                    'compression_ratio': entry.compression_ratio
                })
        
        return formatted_results


def create_directory_upload_ui():
    """
    Create Streamlit UI for directory upload and indexing
    """
    st.title("📁 Directory Upload & Hierarchical Indexing")
    
    # Initialize systems
    if 'hierarchical_memory' not in st.session_state:
        try:
            st.session_state.hierarchical_memory = CompleteHierarchicalMemory()
            st.success("✅ Hierarchical Memory System initialized (PostgreSQL, Redis, ChromaDB, SQLite)")
        except Exception as e:
            st.error(f"❌ Failed to initialize memory system: {e}")
            st.info("Run `bash install_databases.sh` to install required databases")
            return
    
    if 'compressor' not in st.session_state:
        st.session_state.compressor = HydraCompress()
    
    if 'indexer' not in st.session_state:
        st.session_state.indexer = DirectoryIndexer(
            st.session_state.hierarchical_memory,
            st.session_state.compressor
        )
    
    # Directory selection
    col1, col2 = st.columns([3, 1])
    
    with col1:
        directory_path = st.text_input(
            "Directory Path",
            value="./",
            help="Enter the path to the directory you want to index"
        )
    
    with col2:
        recursive = st.checkbox("Recursive", value=True, help="Include subdirectories")
        compress = st.checkbox("Compress", value=True, help="Compress files before indexing")
    
    # File type filter
    st.multiselect(
        "File Extensions to Include",
        options=['.py', '.js', '.jsx', '.ts', '.java', '.cpp', '.md', '.txt', '.json', '.yaml'],
        default=['.py'],
        key="extensions_filter"
    )
    
    # Index button
    if st.button("🚀 Index Directory", type="primary"):
        if os.path.exists(directory_path):
            with st.spinner(f"Indexing {directory_path}..."):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                def update_progress(progress, message):
                    progress_bar.progress(progress)
                    status_text.text(message)
                
                try:
                    result = st.session_state.indexer.index_directory(
                        directory_path,
                        recursive=recursive,
                        compress=compress,
                        progress_callback=update_progress
                    )
                    
                    # Show results
                    st.success(f"✅ Indexed {result['stats']['indexed_files']} files in {result['elapsed']:.1f}s")
                    
                    # Display statistics
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Files Indexed", result['stats']['indexed_files'])
                    
                    with col2:
                        original_mb = result['stats']['total_size'] / (1024 * 1024)
                        st.metric("Original Size", f"{original_mb:.1f} MB")
                    
                    with col3:
                        compressed_mb = result['stats']['compressed_size'] / (1024 * 1024)
                        st.metric("Compressed Size", f"{compressed_mb:.1f} MB")
                    
                    with col4:
                        if result['stats']['compressed_size'] > 0:
                            ratio = result['stats']['total_size'] / result['stats']['compressed_size']
                            st.metric("Compression", f"{ratio:.2f}x")
                    
                    # Show tier distribution
                    st.subheader("🗄️ Memory Tier Distribution")
                    tier_data = []
                    for tier, stats in result['memory_stats'].items():
                        tier_data.append({
                            'Tier': tier,
                            'Entries': stats['count'],
                            'Size (bytes)': stats['size']
                        })
                    
                    st.dataframe(tier_data)
                    
                    # Store in session for search
                    st.session_state.last_index_result = result
                    
                except Exception as e:
                    st.error(f"Error indexing directory: {e}")
        else:
            st.error(f"Directory {directory_path} does not exist")
    
    # Search indexed files
    st.divider()
    st.subheader("🔍 Search Indexed Files")
    
    search_query = st.text_input("Search Query", placeholder="Enter keywords to search...")
    
    if search_query and st.button("Search"):
        with st.spinner("Searching..."):
            results = st.session_state.indexer.search_indexed_files(search_query, n_results=10)
            
            if results:
                st.success(f"Found {len(results)} results")
                
                for result in results:
                    with st.expander(f"📄 {result['file']}"):
                        st.write(f"**Path:** `{result['path']}`")
                        st.write(f"**Size:** {result['size']:,} bytes")
                        st.write(f"**Compression:** {result['compression_ratio']:.2f}x")
                        st.write(f"**Memory Tier:** {result['tier']}")
                        st.write(f"**Access Count:** {result['access_count']}")
            else:
                st.info("No results found")
    
    # Memory statistics
    if st.button("📊 Show Memory Statistics"):
        stats = st.session_state.hierarchical_memory.get_statistics()
        
        st.subheader("Hierarchical Memory Statistics")
        
        total_entries = sum(s['count'] for s in stats.values())
        total_size = sum(s['size'] for s in stats.values())
        
        st.write(f"**Total Entries:** {total_entries:,}")
        st.write(f"**Total Size:** {total_size:,} bytes ({total_size / (1024*1024):.1f} MB)")
        
        # Tier breakdown
        for tier, data in stats.items():
            if data['count'] > 0:
                st.progress(data['count'] / max(1, total_entries), 
                           text=f"{tier}: {data['count']} entries, {data['size']:,} bytes")
    
    # Migrate tiers button
    if st.button("🔄 Migrate Tiers"):
        with st.spinner("Migrating tiers based on access patterns..."):
            st.session_state.hierarchical_memory.migrate_tiers()
            st.success("✅ Tier migration completed")


if __name__ == "__main__":
    # Run as standalone Streamlit app
    st.set_page_config(
        page_title="HydraCompress Directory Indexer",
        page_icon="📁",
        layout="wide"
    )
    
    create_directory_upload_ui()