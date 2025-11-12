import streamlit as st
import pandas as pd
import time
from pathlib import Path
import json
import sys
import os

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

# Try importing with error handling
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    st.warning("Plotly not installed. Some features will be limited.")

try:
    from streamlit_ace import st_ace
    ACE_AVAILABLE = True
except ImportError:
    ACE_AVAILABLE = False

try:
    # Use absolute imports
    import sys
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    
    from core.hydracompress import HydraCompress
    from core.hydra_rag import HydraRAG
    from storage.database_manager_fixed import DatabaseManager
    from models.ollama_interface import OllamaInterface
    from config.settings import settings
    CORE_AVAILABLE = True
except ImportError as e:
    CORE_AVAILABLE = False
    st.error(f"Core modules not available: {e}")
    st.info("Running in limited mode")

# Page config
st.set_page_config(
    page_title="HydraCompress - 126x Context Amplification",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'hydra' not in st.session_state:
    if CORE_AVAILABLE:
        try:
            st.session_state.hydra = HydraCompress()
            st.session_state.rag = HydraRAG()
            st.session_state.db_manager = DatabaseManager()
            st.session_state.ollama = OllamaInterface()
            st.session_state.compression_history = []
        except Exception as e:
            st.error(f"Failed to initialize: {e}")
            st.session_state.hydra = None
            st.session_state.rag = None
            st.session_state.db_manager = None
            st.session_state.ollama = None
            st.session_state.compression_history = []
    else:
        st.session_state.compression_history = []

# Custom CSS
st.markdown("""
<style>
    .compression-stat {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .stat-number {
        font-size: 2.5em;
        font-weight: bold;
    }
    .stat-label {
        font-size: 0.9em;
        opacity: 0.9;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("🔮 HydraCompress")
    st.markdown("**126x Context Amplification Framework**")
    
    # Check if core is available
    if not CORE_AVAILABLE:
        st.error("Core modules not loaded. Please check installation.")
        st.info("Run: pip3 install -r requirements.txt")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Database health check
        if hasattr(st.session_state, 'db_manager') and st.session_state.db_manager:
            health = st.session_state.db_manager.check_health()
        else:
            health = {}
        st.subheader("Database Status")
        for db, status in health.items():
            st.write(f"{'✅' if status else '❌'} {db.upper()}")
        
        # Model info
        st.subheader("Models")
        if hasattr(st.session_state, 'ollama') and st.session_state.ollama:
            model_info = st.session_state.ollama.get_model_info()
            st.write(f"📊 Embedding: {model_info['embedding_model']['name']}")
            st.write(f"🤖 Generation: {model_info['generation_model']['name']}")
        else:
            st.write("Models not initialized")
        
        # Settings
        st.subheader("Compression Settings")
        target_ratio = st.slider(
            "Target Compression Ratio",
            min_value=10,
            max_value=150,
            value=126,
            help="Higher = more compression"
        )
        
        chunk_size = st.number_input(
            "Chunk Size",
            min_value=128,
            max_value=1024,
            value=512,
            step=128
        )
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🗜️ Compress", 
        "🔍 RAG Search", 
        "💻 Code Generation",
        "📊 Analytics",
        "🧪 Playground"
    ])
    
    with tab1:
        compress_tab()
    
    with tab2:
        rag_tab()
    
    with tab3:
        code_generation_tab()
    
    with tab4:
        analytics_tab()
    
    with tab5:
        playground_tab()

def compress_tab():
    st.header("Document Compression")
    
    # File management section
    if 'uploaded_files_list' not in st.session_state:
        st.session_state.uploaded_files_list = []
    
    # File manager section
    with st.expander("📁 File Manager", expanded=len(st.session_state.uploaded_files_list) > 0):
        if st.session_state.uploaded_files_list:
            st.write(f"**{len(st.session_state.uploaded_files_list)} files loaded**")
            
            # File list with delete buttons
            cols_per_row = 3
            for i in range(0, len(st.session_state.uploaded_files_list), cols_per_row):
                cols = st.columns(cols_per_row)
                for j in range(cols_per_row):
                    if i + j < len(st.session_state.uploaded_files_list):
                        file_info = st.session_state.uploaded_files_list[i + j]
                        with cols[j]:
                            col_file, col_del = st.columns([4, 1])
                            with col_file:
                                st.write(f"📄 {file_info['name'][:20]}...")
                                st.caption(f"{len(file_info['content']):,} bytes")
                            with col_del:
                                if st.button("🗑️", key=f"del_{i+j}", help=f"Delete {file_info['name']}"):
                                    st.session_state.uploaded_files_list.pop(i + j)
                                    st.rerun()
            
            st.divider()
            
            # Bulk actions
            col_clear, col_stats, col_compress_all = st.columns(3)
            with col_clear:
                if st.button("🗑️ Clear All Files", type="secondary"):
                    st.session_state.uploaded_files_list = []
                    st.rerun()
            
            with col_stats:
                total_size = sum(len(f['content']) for f in st.session_state.uploaded_files_list)
                st.metric("Total Size", f"{total_size:,} bytes")
            
            with col_compress_all:
                if st.button("🗜️ Compress All", type="primary"):
                    st.session_state.compress_all_flag = True
        else:
            st.info("No files uploaded yet. Use the options below to add files.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Input methods
        input_method = st.radio(
            "Input Method",
            ["File Upload", "Multiple Files", "Archive Upload", "Folder Upload", "Text Input", "Code Editor", "Manage Files"]
        )
        
        content = ""
        files_to_compress = st.session_state.uploaded_files_list.copy()
        
        if input_method == "File Upload":
            uploaded_file = st.file_uploader(
                "Choose a file",
                type=['txt', 'py', 'js', 'java', 'cpp', 'c', 'h', 'hpp', 'cs', 'rb', 
                      'go', 'rs', 'swift', 'kt', 'scala', 'r', 'php', 'ts', 'jsx', 
                      'tsx', 'vue', 'sql', 'sh', 'bash', 'yaml', 'yml', 'json', 'xml', 
                      'html', 'css', 'scss', 'md', 'rst', 'tex', 'dockerfile', 'makefile',
                      'cmake', 'gradle', 'maven', 'toml', 'ini', 'conf', 'cfg'],
                help="Upload a single file to compress"
            )
            if uploaded_file:
                try:
                    content = uploaded_file.read().decode('utf-8')
                    
                    # Check if file already exists
                    existing_names = [f['name'] for f in st.session_state.uploaded_files_list]
                    if uploaded_file.name not in existing_names:
                        st.session_state.uploaded_files_list.append({
                            'name': uploaded_file.name,
                            'content': content
                        })
                        st.success(f"✅ Added: {uploaded_file.name} ({len(content):,} bytes)")
                    else:
                        st.warning(f"File {uploaded_file.name} already exists. Delete it first to re-upload.")
                    
                    with st.expander("Preview File Content"):
                        st.code(content[:2000] + "..." if len(content) > 2000 else content)
                    
                    # Update files to compress
                    files_to_compress = st.session_state.uploaded_files_list.copy()
                    if files_to_compress:
                        content = "\n\n".join([f"# File: {f['name']}\n{f['content']}" for f in files_to_compress])
                except Exception as e:
                    st.error(f"Error reading file: {e}")
        
        elif input_method == "Multiple Files":
            uploaded_files = st.file_uploader(
                "Choose multiple files",
                type=['txt', 'py', 'js', 'java', 'cpp', 'c', 'h', 'hpp', 'cs', 'rb', 
                      'go', 'rs', 'swift', 'kt', 'scala', 'r', 'php', 'ts', 'jsx', 
                      'tsx', 'vue', 'sql', 'sh', 'bash', 'yaml', 'yml', 'json', 'xml', 
                      'html', 'css', 'scss', 'md', 'rst', 'tex'],
                accept_multiple_files=True,
                help="Upload multiple files to compress together"
            )
            
            if uploaded_files:
                total_size = 0
                added_count = 0
                skipped_count = 0
                existing_names = [f['name'] for f in st.session_state.uploaded_files_list]
                
                for file in uploaded_files:
                    try:
                        if file.name not in existing_names:
                            file_content = file.read().decode('utf-8')
                            st.session_state.uploaded_files_list.append({
                                'name': file.name,
                                'content': file_content
                            })
                            total_size += len(file_content)
                            added_count += 1
                        else:
                            skipped_count += 1
                    except Exception as e:
                        st.warning(f"Error reading {file.name}: {e}")
                
                if added_count > 0:
                    st.success(f"✅ Added {added_count} files ({total_size:,} bytes)")
                if skipped_count > 0:
                    st.info(f"Skipped {skipped_count} duplicate files")
                
                # Update files to compress
                files_to_compress = st.session_state.uploaded_files_list.copy()
                if files_to_compress:
                    content = "\n\n".join([f"# File: {f['name']}\n{f['content']}" for f in files_to_compress])
        
        elif input_method == "Archive Upload":
            st.info("📦 Upload ZIP, TAR, or TAR.GZ archives containing multiple files")
            
            uploaded_archive = st.file_uploader(
                "Choose an archive file",
                type=['zip', 'tar', 'gz', 'tgz'],
                help="Upload a compressed archive containing multiple files"
            )
            
            if uploaded_archive:
                from utils.file_handler import FileHandler
                
                # Read archive bytes
                archive_bytes = uploaded_archive.read()
                
                # Extract files
                with st.spinner("Extracting archive..."):
                    extracted = FileHandler.extract_archive(archive_bytes, uploaded_archive.name)
                
                if extracted:
                    # Filter by extension
                    code_extensions = st.multiselect(
                        "Filter by extensions",
                        options=['.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.go', '.rs', '.php', '.rb', '.md'],
                        default=['.py', '.js', '.ts', '.java']
                    )
                    
                    if code_extensions:
                        extracted = FileHandler.filter_files_by_extension(extracted, code_extensions)
                    
                    if extracted:
                        # Add to file manager
                        existing_names = [f['name'] for f in st.session_state.uploaded_files_list]
                        added_count = 0
                        skipped_count = 0
                        
                        for file in extracted:
                            if file['name'] not in existing_names:
                                st.session_state.uploaded_files_list.append({
                                    'name': file['name'],
                                    'content': file['content']
                                })
                                added_count += 1
                            else:
                                skipped_count += 1
                        
                        st.success(f"✅ Added {added_count} files from archive")
                        if skipped_count > 0:
                            st.info(f"Skipped {skipped_count} duplicate files")
                        
                        # Show extracted files
                        with st.expander("Extracted Files"):
                            grouped = FileHandler.group_files_by_directory(extracted)
                            for dir_path, dir_files in sorted(grouped.items()):
                                st.write(f"📁 {dir_path}/")
                                for file in dir_files:
                                    st.write(f"  📄 {Path(file['name']).name} ({file['size']:,} bytes)")
                        
                        # Update files to compress
                        files_to_compress = st.session_state.uploaded_files_list.copy()
                        if files_to_compress:
                            content = "\n\n".join([f"# File: {f['name']}\n{f['content']}" for f in files_to_compress])
                    else:
                        st.warning("No files found with selected extensions")
                else:
                    st.error("Could not extract files from archive")
        
        elif input_method == "Folder Upload":
            st.info("💡 Tip: To upload a folder, select multiple files from the same directory")
            
            # Pattern-based file filtering
            file_pattern = st.text_input(
                "File pattern (regex)",
                value=".*\\.py$",
                help="Regular expression to filter files (e.g., .*\\.py$ for Python files)"
            )
            
            uploaded_files = st.file_uploader(
                "Select all files from folder",
                type=['txt', 'py', 'js', 'java', 'cpp', 'c', 'h', 'hpp', 'cs', 'rb', 
                      'go', 'rs', 'swift', 'kt', 'scala', 'r', 'php', 'ts', 'jsx', 
                      'tsx', 'vue', 'sql', 'sh', 'bash', 'yaml', 'yml', 'json', 'xml', 
                      'html', 'css', 'scss', 'md'],
                accept_multiple_files=True,
                help="Select multiple files to simulate folder upload"
            )
            
            if uploaded_files:
                import re
                pattern = re.compile(file_pattern) if file_pattern else None
                
                total_size = 0
                filtered_count = 0
                
                for file in uploaded_files:
                    # Apply pattern filter
                    if pattern and not pattern.match(file.name):
                        filtered_count += 1
                        continue
                    
                    try:
                        file_content = file.read().decode('utf-8')
                        files_to_compress.append({'name': file.name, 'content': file_content})
                        total_size += len(file_content)
                    except Exception as e:
                        st.warning(f"Skipped {file.name}: {e}")
                
                if files_to_compress:
                    st.success(f"✅ Loaded {len(files_to_compress)} files ({total_size:,} bytes)")
                    if filtered_count > 0:
                        st.info(f"Filtered out {filtered_count} files based on pattern")
                    
                    # Show directory structure
                    with st.expander("File Structure"):
                        # Group by directory
                        from pathlib import Path
                        dirs = {}
                        for f in files_to_compress:
                            dir_name = str(Path(f['name']).parent)
                            if dir_name not in dirs:
                                dirs[dir_name] = []
                            dirs[dir_name].append(f['name'])
                        
                        for dir_name, files in sorted(dirs.items()):
                            st.write(f"📁 {dir_name if dir_name != '.' else 'root'}/")
                            for file in sorted(files):
                                st.write(f"  📄 {Path(file).name}")
                    
                    # Combine content
                    content = "\n\n".join([f"# File: {f['name']}\n{f['content']}" for f in files_to_compress])
        
        elif input_method == "Text Input":
            content = st.text_area(
                "Enter content to compress",
                height=400,
                placeholder="Paste your code or text here..."
            )
            if content:
                files_to_compress = [{'name': 'input.txt', 'content': content}]
        
        elif input_method == "Manage Files":
            st.subheader("📂 File Management")
            
            if st.session_state.uploaded_files_list:
                # Search and filter
                search_term = st.text_input("🔍 Search files", placeholder="Enter filename or extension...")
                
                # Filter files based on search
                filtered_files = st.session_state.uploaded_files_list
                if search_term:
                    filtered_files = [
                        f for f in filtered_files 
                        if search_term.lower() in f['name'].lower()
                    ]
                
                # Sort options
                sort_by = st.selectbox("Sort by", ["Name", "Size", "Extension"])
                if sort_by == "Name":
                    filtered_files.sort(key=lambda x: x['name'])
                elif sort_by == "Size":
                    filtered_files.sort(key=lambda x: len(x['content']), reverse=True)
                else:  # Extension
                    filtered_files.sort(key=lambda x: Path(x['name']).suffix)
                
                # Display files in a table format
                st.write(f"**Showing {len(filtered_files)} of {len(st.session_state.uploaded_files_list)} files**")
                
                # Create selection checkboxes
                selected_files = []
                for i, file_info in enumerate(filtered_files):
                    col1, col2, col3, col4, col5 = st.columns([1, 3, 2, 2, 1])
                    
                    with col1:
                        if st.checkbox("", key=f"select_{file_info['name']}_{i}"):
                            selected_files.append(file_info)
                    
                    with col2:
                        st.write(f"📄 {file_info['name']}")
                    
                    with col3:
                        st.write(f"{len(file_info['content']):,} bytes")
                    
                    with col4:
                        st.write(Path(file_info['name']).suffix or "No extension")
                    
                    with col5:
                        if st.button("👁️", key=f"view_{i}", help="View file"):
                            st.session_state[f"view_file_{i}"] = not st.session_state.get(f"view_file_{i}", False)
                    
                    # Show file content if view is clicked
                    if st.session_state.get(f"view_file_{i}", False):
                        with st.expander(f"Content of {file_info['name']}", expanded=True):
                            st.code(file_info['content'][:1000] + "..." if len(file_info['content']) > 1000 else file_info['content'])
                
                # Bulk operations on selected files
                if selected_files:
                    st.divider()
                    st.write(f"**{len(selected_files)} files selected**")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("🗑️ Delete Selected", type="secondary"):
                            for file_to_delete in selected_files:
                                st.session_state.uploaded_files_list.remove(file_to_delete)
                            st.success(f"Deleted {len(selected_files)} files")
                            st.rerun()
                    
                    with col2:
                        if st.button("🗜️ Compress Selected", type="primary"):
                            files_to_compress = selected_files
                            content = "\n\n".join([f"# File: {f['name']}\n{f['content']}" for f in files_to_compress])
                            st.session_state.compress_selected = True
                    
                    with col3:
                        # Export selected files
                        if st.button("💾 Export Selected"):
                            import zipfile
                            import io
                            
                            zip_buffer = io.BytesIO()
                            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                                for file_info in selected_files:
                                    zip_file.writestr(file_info['name'], file_info['content'])
                            
                            zip_buffer.seek(0)
                            st.download_button(
                                label="Download ZIP",
                                data=zip_buffer,
                                file_name="selected_files.zip",
                                mime="application/zip"
                            )
                
                # Statistics
                st.divider()
                st.subheader("📊 File Statistics")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Files", len(st.session_state.uploaded_files_list))
                
                with col2:
                    total_size = sum(len(f['content']) for f in st.session_state.uploaded_files_list)
                    st.metric("Total Size", f"{total_size:,} bytes")
                
                with col3:
                    avg_size = total_size // len(st.session_state.uploaded_files_list) if st.session_state.uploaded_files_list else 0
                    st.metric("Average Size", f"{avg_size:,} bytes")
                
                with col4:
                    extensions = set(Path(f['name']).suffix for f in st.session_state.uploaded_files_list)
                    st.metric("File Types", len(extensions))
                
                # Extension breakdown
                with st.expander("File Type Breakdown"):
                    from collections import Counter
                    ext_counter = Counter(Path(f['name']).suffix or 'no extension' for f in st.session_state.uploaded_files_list)
                    for ext, count in ext_counter.most_common():
                        st.write(f"{ext}: {count} files")
            else:
                st.info("No files uploaded yet. Use other input methods to add files.")
                
            # Update files_to_compress
            files_to_compress = st.session_state.uploaded_files_list.copy()
            if files_to_compress:
                content = "\n\n".join([f"# File: {f['name']}\n{f['content']}" for f in files_to_compress])
        
        else:  # Code Editor
            language = st.selectbox(
                "Language for syntax highlighting",
                ['python', 'javascript', 'java', 'cpp', 'go', 'rust', 'typescript', 'html', 'css', 'sql']
            )
            content = st_ace(
                placeholder="Write your code here...",
                language=language,
                theme='monokai',
                height=400,
                auto_update=False,
                font_size=14
            )
            if content:
                files_to_compress = [{'name': f'code.{language[:2]}', 'content': content}]
    
    with col2:
        st.subheader("Compression Options")
        
        language = st.selectbox(
            "Language",
            ["auto", "python", "javascript", "java", "cpp", "generic"]
        )
        
        preserve_formatting = st.checkbox("Preserve Formatting", value=True)
        create_anchors = st.checkbox("Create Ground Truth Anchors", value=True)
        batch_compress = st.checkbox("Batch Compress Files", value=len(files_to_compress) > 1)
        
        # Compression strategy
        strategy = st.selectbox(
            "Compression Strategy",
            ["Maximum", "Balanced", "Fast"],
            help="Maximum: Best ratio | Balanced: Good ratio/speed | Fast: Quick compression"
        )
        
        # Set target ratio based on strategy
        if strategy == "Maximum":
            target_ratio = 126
        elif strategy == "Balanced":
            target_ratio = 50
        else:
            target_ratio = 20
        
        if st.button("🗜️ Compress", type="primary", use_container_width=True):
            if content or files_to_compress:
                with st.spinner("Compressing..."):
                    start_time = time.time()
                    
                    if batch_compress and len(files_to_compress) > 1:
                        # Batch compression
                        results = []
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for i, file_data in enumerate(files_to_compress):
                            status_text.text(f"Compressing {file_data['name']}...")
                            result = st.session_state.hydra.compress(
                                file_data['content'],
                                target_ratio=1/target_ratio
                            )
                            result['filename'] = file_data['name']
                            results.append(result)
                            progress_bar.progress((i + 1) / len(files_to_compress))
                        
                        compression_time = time.time() - start_time
                        status_text.text(f"✅ Compressed {len(results)} files in {compression_time:.2f}s")
                        
                        # Show batch results
                        total_original = sum(r['original_size'] for r in results)
                        total_compressed = sum(r['compressed_size'] for r in results)
                        avg_ratio = total_original / total_compressed if total_compressed > 0 else 0
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Total Original", f"{total_original:,} bytes")
                        with col2:
                            st.metric("Total Compressed", f"{total_compressed:,} bytes")
                        with col3:
                            st.metric("Average Ratio", f"{avg_ratio:.1f}x")
                        
                        # Show individual file results
                        with st.expander("Individual File Results"):
                            for r in results:
                                st.write(f"📄 **{r['filename']}**: {r['original_size']:,} → {r['compressed_size']:,} bytes ({r['compression_ratio']:.1f}x)")
                        
                        # Save batch to session
                        if 'batch_results' not in st.session_state:
                            st.session_state.batch_results = []
                        st.session_state.batch_results.append({
                            'timestamp': time.time(),
                            'files': results,
                            'total_ratio': avg_ratio
                        })
                        
                    else:
                        # Single file compression
                        result = st.session_state.hydra.compress(
                            content,
                            target_ratio=1/target_ratio
                        )
                        
                        compression_time = time.time() - start_time
                        
                        # Save to history
                        st.session_state.compression_history.append({
                            'timestamp': time.time(),
                            'original_size': result['original_size'],
                            'compressed_size': result['compressed_size'],
                            'ratio': result['compression_ratio'],
                            'time': compression_time
                        })
                        
                        # Display results
                        st.success(f"✅ Compressed in {compression_time:.2f}s")
                        
                        # Metrics
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric(
                                "Original Size",
                                f"{result['original_size']:,} bytes"
                            )
                        with col2:
                            st.metric(
                                "Compressed Size",
                                f"{result['compressed_size']:,} bytes",
                                delta=f"-{(1 - 1/result['compression_ratio'])*100:.1f}%"
                            )
                        with col3:
                            st.metric(
                                "Compression Ratio",
                                f"{result['compression_ratio']:.1f}x"
                            )
                        
                        # Store result for download
                        st.session_state.last_compression = result
                        
                        # Show compressed data
                        with st.expander("View Compressed Data"):
                            st.code(result['compressed_data'], language='text')
                        
                        # Show decompression map
                        with st.expander("Decompression Map"):
                            st.json(result['decompression_map'])
            else:
                st.warning("Please upload files or enter content to compress")
    
    # Download section
    if 'last_compression' in st.session_state and st.session_state.last_compression:
        st.divider()
        st.subheader("📥 Download Compressed Data")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Download compressed data
            compressed_data = st.session_state.last_compression['compressed_data']
            st.download_button(
                label="Download Compressed",
                data=compressed_data,
                file_name="compressed.hc",
                mime="text/plain",
                help="Download the compressed data"
            )
        
        with col2:
            # Download decompression map
            import json
            decompression_map = json.dumps(st.session_state.last_compression['decompression_map'], indent=2)
            st.download_button(
                label="Download Map",
                data=decompression_map,
                file_name="decompression_map.json",
                mime="application/json",
                help="Download the decompression map"
            )
        
        with col3:
            # Download full result
            full_result = json.dumps(st.session_state.last_compression, indent=2)
            st.download_button(
                label="Download Full Result",
                data=full_result,
                file_name="compression_result.json",
                mime="application/json",
                help="Download complete compression result"
            )
    
    # Batch download section
    if 'batch_results' in st.session_state and st.session_state.batch_results:
        st.divider()
        st.subheader("📦 Download Batch Results")
        
        latest_batch = st.session_state.batch_results[-1]
        
        # Create ZIP file with all compressed files
        import zipfile
        import io
        
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for result in latest_batch['files']:
                # Add compressed file
                compressed_filename = f"{result['filename']}.compressed"
                zip_file.writestr(compressed_filename, result['compressed_data'])
                
                # Add decompression map
                map_filename = f"{result['filename']}.map.json"
                zip_file.writestr(map_filename, json.dumps(result['decompression_map'], indent=2))
        
        zip_buffer.seek(0)
        
        st.download_button(
            label=f"Download Batch ({len(latest_batch['files'])} files)",
            data=zip_buffer,
            file_name="compressed_batch.zip",
            mime="application/zip",
            help="Download all compressed files as ZIP"
        )

def rag_tab():
    st.header("RAG Search & Retrieval")
    
    # Document upload section
    with st.expander("📤 Upload Documents"):
        uploaded_files = st.file_uploader(
            "Upload documents for indexing",
            type=['txt', 'py', 'js', 'md', 'java'],
            accept_multiple_files=True
        )
        
        if uploaded_files and st.button("Index Documents"):
            with st.spinner("Indexing..."):
                documents = []
                for file in uploaded_files:
                    content = file.read().decode('utf-8')
                    documents.append({
                        'content': content,
                        'metadata': {'filename': file.name}
                    })
                
                result = st.session_state.rag.store_and_index(documents)
                st.success(f"Indexed {result['indexed']} documents with {result['average_ratio']:.1f}x compression")
    
    # Search section
    st.subheader("🔍 Search Compressed Documents")
    
    query = st.text_input("Enter your search query")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        search_button = st.button("Search", type="primary", use_container_width=True)
    with col2:
        num_results = st.number_input("Results", min_value=1, max_value=20, value=5)
    
    if search_button and query:
        with st.spinner("Searching..."):
            results = st.session_state.rag.retrieve_compressed(query, k=num_results)
            
            if results:
                st.write(f"Found {len(results)} relevant documents")
                
                for i, result in enumerate(results):
                    with st.expander(f"Result {i+1} - Similarity: {result['similarity']:.3f}"):
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            st.write("**Original Chunk:**")
                            st.text(result['chunk'][:500] + "..." if len(result['chunk']) > 500 else result['chunk'])
                        
                        with col2:
                            st.write("**Compression Stats:**")
                            st.metric("Ratio", f"{result['compression_ratio']:.1f}x")
                            st.write("**Compressed:**")
                            st.code(result['compressed'][:100] + "...", language='text')
            else:
                st.info("No results found")
    
    # Generate with context
    st.subheader("💬 Generate with Compressed Context")
    
    generation_query = st.text_area("What would you like to generate?")
    
    if st.button("Generate Response") and generation_query:
        with st.spinner("Generating..."):
            response = st.session_state.rag.generate_with_compressed_context(
                generation_query,
                max_context_tokens=8000
            )
            
            st.write("**Response:**")
            st.write(response['response'])
            
            with st.expander("Context Stats"):
                st.metric("Context Size", f"{response['context_size']} chars")
                st.metric("Chunks Used", response['chunks_used'])
                st.metric("Compression Ratio", f"{response['compression_ratio']:.1f}x")

def code_generation_tab():
    st.header("Code Generation with Compressed Context")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        prompt = st.text_area(
            "Describe what code you want to generate",
            height=150,
            placeholder="e.g., Create a Python function that sorts a list using quicksort..."
        )
        
        # Context input
        use_context = st.checkbox("Use compressed context")
        
        if use_context:
            context = st.text_area(
                "Compressed Context (optional)",
                height=200,
                placeholder="Paste compressed context here..."
            )
        else:
            context = None
    
    with col2:
        st.subheader("Generation Settings")
        
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1
        )
        
        max_tokens = st.number_input(
            "Max Tokens",
            min_value=100,
            max_value=4000,
            value=2000,
            step=100
        )
        
        stream_output = st.checkbox("Stream Output", value=True)
    
    if st.button("🚀 Generate Code", type="primary", use_container_width=True):
        if prompt:
            if stream_output:
                # Streaming generation
                output_container = st.empty()
                full_response = ""
                
                for chunk in st.session_state.ollama.generate_code(
                    prompt=prompt,
                    context=context if use_context else None,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True
                ):
                    full_response += chunk
                    output_container.code(full_response, language='python')
            else:
                # Non-streaming generation
                with st.spinner("Generating code..."):
                    response = st.session_state.ollama.generate_code(
                        prompt=prompt,
                        context=context if use_context else None,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        stream=False
                    )
                    
                    st.code(response, language='python')
            
            # Option to compress generated code
            if st.button("Compress Generated Code"):
                compression_result = st.session_state.hydra.compress(response if not stream_output else full_response)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Original", f"{compression_result['original_size']} bytes")
                with col2:
                    st.metric("Compressed", f"{compression_result['compressed_size']} bytes")
                with col3:
                    st.metric("Ratio", f"{compression_result['compression_ratio']:.1f}x")
        else:
            st.warning("Please enter a prompt")

def analytics_tab():
    st.header("Compression Analytics")
    
    if st.session_state.compression_history:
        # Convert to DataFrame
        df = pd.DataFrame(st.session_state.compression_history)
        
        # Summary stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_ratio = df['ratio'].mean()
            st.metric("Avg Compression", f"{avg_ratio:.1f}x")
        
        with col2:
            total_saved = df['original_size'].sum() - df['compressed_size'].sum()
            st.metric("Total Saved", f"{total_saved:,} bytes")
        
        with col3:
            avg_time = df['time'].mean()
            st.metric("Avg Time", f"{avg_time:.2f}s")
        
        with col4:
            best_ratio = df['ratio'].max()
            st.metric("Best Ratio", f"{best_ratio:.1f}x")
        
        # Compression ratio over time
        fig_ratio = px.line(
            df,
            y='ratio',
            title='Compression Ratio Over Time',
            labels={'index': 'Compression #', 'ratio': 'Compression Ratio'}
        )
        st.plotly_chart(fig_ratio, use_container_width=True)
        
        # Size comparison
        fig_size = go.Figure()
        fig_size.add_trace(go.Bar(name='Original', x=df.index, y=df['original_size']))
        fig_size.add_trace(go.Bar(name='Compressed', x=df.index, y=df['compressed_size']))
        fig_size.update_layout(
            title='Size Comparison',
            xaxis_title='Compression #',
            yaxis_title='Size (bytes)',
            barmode='group'
        )
        st.plotly_chart(fig_size, use_container_width=True)
        
        # Detailed table
        st.subheader("Compression History")
        st.dataframe(
            df[['original_size', 'compressed_size', 'ratio', 'time']].round(2),
            use_container_width=True
        )
    else:
        st.info("No compression history yet. Compress some documents to see analytics.")
    
    # Database stats
    st.subheader("Database Statistics")
    
    db_stats = st.session_state.db_manager.get_compression_stats()
    if db_stats:
        stats_df = pd.DataFrame(db_stats)
        st.dataframe(stats_df, use_container_width=True)
    else:
        st.info("No database statistics available")

def playground_tab():
    st.header("Compression Playground")
    
    st.markdown("""
    Experiment with different compression techniques and see how they work.
    """)
    
    # Pattern extraction demo
    st.subheader("🔍 Pattern Extraction")
    
    sample_code = st.text_area(
        "Sample Code",
        value="""def calculate_sum(a, b):
    return a + b

def calculate_product(a, b):
    return a * b

def calculate_difference(a, b):
    return a - b

for i in range(10):
    print(i)

for j in range(20):
    print(j * 2)
""",
        height=200
    )
    
    if st.button("Extract Patterns"):
        from core.pattern_extractor import PatternExtractor
        
        extractor = PatternExtractor()
        compressed, pattern_map = extractor.extract_patterns(sample_code)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Compressed:**")
            st.code(compressed, language='text')
        
        with col2:
            st.write("**Pattern Map:**")
            st.json(pattern_map)
        
        # Stats
        stats = extractor.calculate_compression_stats(sample_code, compressed)
        st.write("**Statistics:**")
        st.json(stats)
    
    # Hierarchical compression demo
    st.subheader("📊 Hierarchical Compression")
    
    if st.button("Apply Hierarchical Compression"):
        from core.hierarchical_compressor import HierarchicalCompressor
        
        compressor = HierarchicalCompressor()
        result = compressor.compress_hierarchical(sample_code)
        
        st.write("**Compression Stages:**")
        st.json(result['stages'])
        
        st.write("**Final Compressed:**")
        st.code(result['compressed'][:500] + "..." if len(result['compressed']) > 500 else result['compressed'])
        
        st.metric("Final Ratio", f"{result['ratio']:.2f}x")

if __name__ == "__main__":
    main()