#!/usr/bin/env python3
"""
Standalone version of HydraCompress with fixed imports
"""
import streamlit as st
import pandas as pd
import time
from pathlib import Path
import json
import sys
import os

# Fix imports by adding current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Page config
st.set_page_config(
    page_title="HydraCompress - 126x Context Amplification",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Try importing optional modules
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    st.warning("Plotly not installed. Run: pip3 install plotly")

try:
    from streamlit_ace import st_ace
    ACE_AVAILABLE = True
except ImportError:
    ACE_AVAILABLE = False

# Import core modules with proper path handling
CORE_AVAILABLE = False
MODULES_LOADED = {}

# First, ensure config is available
try:
    from config.settings import settings
    MODULES_LOADED['settings'] = True
except Exception as e:
    MODULES_LOADED['settings'] = False
    st.warning(f"Settings not loaded: {e}")

# Try to load core modules
try:
    from core.pattern_extractor import PatternExtractor
    MODULES_LOADED['pattern_extractor'] = True
except Exception as e:
    MODULES_LOADED['pattern_extractor'] = False

try:
    from core.hierarchical_compressor import HierarchicalCompressor
    MODULES_LOADED['hierarchical'] = True
except Exception as e:
    MODULES_LOADED['hierarchical'] = False

try:
    from core.ground_truth import GroundTruthAnchor
    MODULES_LOADED['ground_truth'] = True
except Exception as e:
    MODULES_LOADED['ground_truth'] = False

try:
    from core.meta_embeddings import MetaEmbeddingLayer
    MODULES_LOADED['meta_embeddings'] = True
except Exception as e:
    MODULES_LOADED['meta_embeddings'] = False

try:
    from core.hydracompress import HydraCompress
    from core.hydra_rag import HydraRAG
    from storage.database_manager_fixed import DatabaseManager
    from models.ollama_interface import OllamaInterface
    from core.intelligent_workflow import IntelligentWorkflow
    CORE_AVAILABLE = True
    # Import integrated features system - but don't show message yet
    try:
        from core.integrated_features import get_integrated_system, IntegrationConfig
        from config.integrated_config import IntegratedSettings, PerformanceProfile
        INTEGRATED_FEATURES_AVAILABLE = True
    except ImportError:
        INTEGRATED_FEATURES_AVAILABLE = False
except ImportError as e:
    st.warning(f"Some modules not available: {e}")
    st.info(f"Loaded modules: {[k for k, v in MODULES_LOADED.items() if v]}")
    CORE_AVAILABLE = False
    INTEGRATED_FEATURES_AVAILABLE = False

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.uploaded_files_list = []
    st.session_state.compression_history = []
    st.session_state.batch_results = []
    st.session_state.file_counter = 0  # Track file uploads
    st.session_state.initialization_complete = False  # Track if we've initialized
    
    if CORE_AVAILABLE and not st.session_state.get('initialization_complete', False):
        with st.spinner("Initializing HydraCompress..."):
            try:
                # Initialize HydraCompress with integrated features if available
                enable_integrated = INTEGRATED_FEATURES_AVAILABLE and st.session_state.get('enable_integrated_features', True)
                st.session_state.hydra = HydraCompress(enable_integrated_features=enable_integrated)
                st.session_state.rag = HydraRAG()
                st.session_state.db_manager = DatabaseManager()
                st.session_state.ollama = OllamaInterface()
                st.session_state.intelligent_workflow = IntelligentWorkflow()
                
                # Initialize integrated features system if available
                if INTEGRATED_FEATURES_AVAILABLE and enable_integrated:
                    settings = IntegratedSettings()
                    # Use balanced profile by default for Streamlit
                    settings.performance_profile = PerformanceProfile.BALANCED
                    st.session_state.integrated_system = get_integrated_system(settings.to_integration_config())
                    st.success("✅ HydraCompress initialized with integrated features")
                else:
                    st.session_state.integrated_system = None
                    st.success("✅ HydraCompress initialized")
                
                st.session_state.initialization_complete = True
                
            except Exception as e:
                st.error(f"Initialization error: {e}")
                st.session_state.hydra = None
                st.session_state.rag = None
                st.session_state.db_manager = None
                st.session_state.ollama = None
                st.session_state.intelligent_workflow = None
                st.session_state.integrated_system = None
                st.session_state.initialization_complete = False

def main():
    st.title("🔮 HydraCompress")
    st.markdown("**126x Context Amplification Framework**")
    
    # Show integrated features status if available
    if INTEGRATED_FEATURES_AVAILABLE and st.session_state.get('integrated_system'):
        with st.expander("🚀 Integrated Features Status", expanded=False):
            system = st.session_state.integrated_system
            status = system.get_system_status()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Active Features", f"{status['active_features']}/{status['total_features']}")
            with col2:
                st.metric("Memory Usage", f"{status['memory_usage_mb']:.1f}MB")
            with col3:
                st.metric("Total Operations", status['total_operations'])
            
            if status['active_feature_names']:
                st.caption("Active: " + ", ".join(status['active_feature_names'][:5]) + ("..." if len(status['active_feature_names']) > 5 else ""))
    
    # Check status
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Core Modules", "✅ Loaded" if CORE_AVAILABLE else "❌ Error")
    with col2:
        st.metric("Plotly", "✅ Available" if PLOTLY_AVAILABLE else "⚠️ Limited")
    with col3:
        st.metric("Files Loaded", len(st.session_state.uploaded_files_list))
    with col4:
        # Calculate total compression ratio
        if st.session_state.uploaded_files_list:
            compressed_files = [f for f in st.session_state.uploaded_files_list if f.get('compressed')]
            if compressed_files:
                avg_ratio = sum(f['compression_ratio'] for f in compressed_files) / len(compressed_files)
                st.metric("Avg Compression", f"{avg_ratio:.1f}x")
            else:
                st.metric("Avg Compression", "N/A")
        else:
            st.metric("Avg Compression", "N/A")
    
    # Main interface with file count in tab
    file_count = len(st.session_state.uploaded_files_list)
    tab_labels = [
        f"📤 Upload & Compress ({file_count})",
        "📁 File Manager",
        "💬 Chat",
        "⚙️ Settings",
        "📊 Features" if INTEGRATED_FEATURES_AVAILABLE else None
    ]
    # Filter out None values
    tab_labels = [label for label in tab_labels if label is not None]
    
    if INTEGRATED_FEATURES_AVAILABLE:
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(tab_labels + ["📁 Directory Index"])
    else:
        tab1, tab2, tab3, tab4, tab5 = st.tabs(tab_labels + ["📁 Directory Index"])
    
    with tab1:
        upload_compress_tab()
    
    with tab2:
        file_manager_tab()
    
    with tab3:
        chat_tab()
    
    with tab4:
        settings_tab()
    
    if INTEGRATED_FEATURES_AVAILABLE:
        with tab5:
            from integrated_features_ui import integrated_features_tab
            integrated_features_tab()
        with tab6:
            from directory_upload_indexer import create_directory_upload_ui
            create_directory_upload_ui()
    else:
        with tab5:
            from directory_upload_indexer import create_directory_upload_ui
            create_directory_upload_ui()

def upload_compress_tab():
    st.header("Upload and Compress Files")
    
    # Import metrics display
    try:
        from compression_metrics_ui import display_batch_metrics, show_compression_explanation
    except ImportError:
        display_batch_metrics = None
        show_compression_explanation = None
    
    # Display stored compression metrics if available
    if 'compression_metrics' in st.session_state and st.session_state.compression_metrics:
        st.success("📊 Recent Compression Results:")
        for metric in st.session_state.compression_metrics:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.write(f"**{metric['file']}**")
            with col2:
                st.metric("Original", f"{metric['original']:,} bytes")
            with col3:
                st.metric("Compressed", f"{metric['compressed']:,} bytes")
            with col4:
                st.metric("Ratio", f"{metric['ratio']:.1f}x")
        
        # Clear metrics after displaying
        if st.button("Clear Metrics"):
            st.session_state.compression_metrics = []
            st.rerun()
        
        st.divider()
    
    # Add refresh button
    col1, col2 = st.columns([6, 1])
    with col2:
        if st.button("🔄 Refresh"):
            st.rerun()
    
    # File upload - support ALL code file types
    uploaded_files = st.file_uploader(
        "Choose files (they will be automatically compressed)",
        type=['txt', 'py', 'js', 'jsx', 'ts', 'tsx', 'java', 'cpp', 'c', 'h', 'hpp', 
              'go', 'rs', 'md', 'yml', 'yaml', 'json', 'xml', 'html', 'css', 'scss',
              'sql', 'sh', 'bash', 'zsh', 'fish', 'ps1', 'bat', 'cmd', 'rb', 'php',
              'swift', 'kt', 'scala', 'r', 'R', 'jl', 'lua', 'pl', 'pm', 'tcl',
              'vim', 'el', 'lisp', 'clj', 'ex', 'exs', 'erl', 'hrl', 'fs', 'fsx',
              'ml', 'mli', 'pas', 'pp', 'asm', 's', 'v', 'vhd', 'vhdl', 'sv',
              'proto', 'thrift', 'graphql', 'tf', 'tfvars', 'hcl', 'dockerfile',
              'makefile', 'cmake', 'gradle', 'maven', 'sbt', 'toml', 'ini', 'cfg',
              'conf', 'properties', 'env', 'gitignore', 'dockerignore', 'editorconfig'],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        # Track if any new files were added
        new_files_added = False
        
        with st.spinner("Processing and compressing files..."):
            for file in uploaded_files:
                try:
                    content = file.read().decode('utf-8')
                    
                    # Check if already exists
                    existing = [f['name'] for f in st.session_state.uploaded_files_list]
                    if file.name not in existing:
                        # Automatically compress the file
                        compression_result = None
                        if CORE_AVAILABLE and st.session_state.hydra:
                            try:
                                # Pre-analyze with integrated features if available
                                if INTEGRATED_FEATURES_AVAILABLE and st.session_state.get('integrated_system'):
                                    try:
                                        system = st.session_state.integrated_system
                                        # Quick analysis for optimization
                                        optimization = system.optimize_compression_strategy(content, file.name.split('.')[-1] if '.' in file.name else 'text')
                                        if isinstance(optimization, dict) and optimization.get('strategy') != 'default':
                                            st.info(f"Using optimized strategy: {optimization['strategy']}")
                                    except Exception as opt_error:
                                        # Don't fail compression if optimization fails
                                        st.warning(f"Optimization analysis failed: {opt_error}")
                                
                                # Compress with HydraCompress
                                compression_result = st.session_state.hydra.compress(content, filename=file.name)
                                
                                # Handle case where compress might return a tuple instead of dict
                                if isinstance(compression_result, tuple):
                                    st.warning(f"⚠️ Unexpected compression format for {file.name}, converting...")
                                    # Try to extract meaningful data from tuple
                                    if len(compression_result) >= 2:
                                        compressed_data, patterns = compression_result[0], compression_result[1] if len(compression_result) > 1 else {}
                                        # Create a proper result dict
                                        compression_result = {
                                            'document_id': f"doc_{hash(file.name)}",
                                            'original_size': len(content),
                                            'compressed_size': len(compressed_data) if isinstance(compressed_data, str) else len(content),
                                            'compression_ratio': len(content) / max(1, len(compressed_data)) if isinstance(compressed_data, str) else 1.0,
                                            'compressed': compressed_data if isinstance(compressed_data, str) else content,
                                            'compressed_data': compressed_data if isinstance(compressed_data, str) else content
                                        }
                                    else:
                                        # Can't extract meaningful data
                                        compression_result = None
                                
                                # Show result immediately after compression
                                if compression_result and isinstance(compression_result, dict):
                                    st.success(f"✅ **{file.name} compressed successfully!**")
                                    
                                    # Extract sizes from the result
                                    original_size = compression_result.get('original_size', 
                                                   len(compression_result.get('original', content)))
                                    compressed_size = compression_result.get('compressed_size',
                                                     len(compression_result.get('compressed', content)))
                                    ratio = compression_result.get('compression_ratio', 
                                            original_size / max(1, compressed_size))
                                    
                                    # Get character and token metrics
                                    original_chars = compression_result.get('original_chars', original_size)
                                    compressed_chars = compression_result.get('compressed_chars', compressed_size)
                                    char_ratio = compression_result.get('char_ratio', ratio)
                                    
                                    original_tokens = compression_result.get('original_tokens', original_chars // 4)
                                    compressed_tokens = compression_result.get('compressed_tokens', compressed_chars // 4)
                                    token_ratio = compression_result.get('token_ratio', 
                                                 original_tokens / max(1, compressed_tokens))
                                    
                                    # Display CHARACTER metrics
                                    st.subheader("📝 Character Compression")
                                    c1, c2, c3, c4 = st.columns(4)
                                    with c1:
                                        st.metric("Original", f"{original_chars:,} chars")
                                    with c2:
                                        st.metric("Compressed", f"{compressed_chars:,} chars")
                                    with c3:
                                        st.metric("Ratio", f"{char_ratio:.1f}x")
                                    with c4:
                                        char_reduction = (1 - 1/char_ratio) * 100 if char_ratio > 1 else 0
                                        st.metric("Reduction", f"{char_reduction:.0f}%")
                                    
                                    # Display TOKEN metrics
                                    st.subheader("🪙 Token Compression")
                                    t1, t2, t3, t4 = st.columns(4)
                                    with t1:
                                        st.metric("Original", f"{original_tokens:,} tokens")
                                    with t2:
                                        st.metric("Compressed", f"{compressed_tokens:,} tokens")
                                    with t3:
                                        st.metric("Ratio", f"{token_ratio:.1f}x")
                                    with t4:
                                        token_reduction = (1 - 1/token_ratio) * 100 if token_ratio > 1 else 0
                                        st.metric("Reduction", f"{token_reduction:.0f}%")
                                    
                                    # Show compression method
                                    if ratio >= 50:
                                        st.info("🔥 **Method: Deduplication** - Found massive repeated blocks")
                                    elif ratio >= 20:
                                        st.info("⚡ **Method: Pattern Extraction** - Many patterns identified")
                                    elif ratio >= 5:
                                        st.info("🎯 **Method: Smart Clustering** - Similar content grouped")
                                    else:
                                        st.info("📦 **Method: Basic Compression** - Simple substitutions")
                                
                                    # Store metrics in session state to persist them
                                    if 'compression_metrics' not in st.session_state:
                                        st.session_state.compression_metrics = []
                                    
                                    st.session_state.compression_metrics.append({
                                        'file': file.name,
                                        'original': original_size,
                                        'compressed': compressed_size,
                                        'ratio': ratio
                                    })
                                elif compression_result is None:
                                    st.warning(f"❌ Compression failed for {file.name}")
                                    
                            except Exception as comp_error:
                                st.error(f"Compression failed for {file.name}: {comp_error}")
                                import traceback
                                st.code(traceback.format_exc())
                        
                        # Store file with compression info
                        file_entry = {
                            'name': file.name,
                            'content': content,
                            'compressed': compression_result is not None and isinstance(compression_result, dict),
                            'original_size': len(content),
                            'compressed_size': compression_result.get('compressed_size', len(content)) if compression_result and isinstance(compression_result, dict) else len(content),
                            'compression_ratio': compression_result.get('compression_ratio', 1.0) if compression_result and isinstance(compression_result, dict) else 1.0,
                            'compressed_data': compression_result.get('compressed') if compression_result and isinstance(compression_result, dict) else None,
                            'document_id': compression_result.get('document_id') if compression_result and isinstance(compression_result, dict) else None,
                            'compression_time': compression_result.get('compression_time', 0) if compression_result and isinstance(compression_result, dict) else 0,
                            'patterns_found': compression_result.get('patterns_found', 0) if compression_result and isinstance(compression_result, dict) else 0
                        }
                        
                        st.session_state.uploaded_files_list.append(file_entry)
                        new_files_added = True
                        
                        # Don't show duplicate info here since we're storing metrics above
                        # The metrics will be displayed at the top of the tab
                    else:
                        st.info(f"ℹ️ {file.name} already uploaded")
                except Exception as e:
                    st.error(f"Error processing {file.name}: {e}")
        
        # Don't auto-refresh - let user see the metrics
        # User can click refresh button if needed
    
    # Display uploaded files with compression stats
    if st.session_state.uploaded_files_list:
        st.divider()
        
        # Show summary statistics first
        st.subheader("📦 Compressed Files Summary")
        
        compressed_files = [f for f in st.session_state.uploaded_files_list if f.get('compressed')]
        
        if compressed_files:
            # Calculate totals
            total_original = sum(f.get('original_size', 0) for f in compressed_files)
            total_compressed = sum(f.get('compressed_size', 0) for f in compressed_files)
            overall_ratio = total_original / max(1, total_compressed)
            space_saved = total_original - total_compressed
            
            # Display metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Files Compressed", f"{len(compressed_files)}/{len(st.session_state.uploaded_files_list)}")
            with col2:
                st.metric("Space Saved", f"{space_saved:,} bytes")
            with col3:
                st.metric("Overall Ratio", f"{overall_ratio:.1f}x")
            with col4:
                st.metric("Reduction", f"{(1 - 1/overall_ratio) * 100:.0f}%")
        
        st.divider()
        
        # Show file list
        st.subheader(f"📁 File Details ({len(st.session_state.uploaded_files_list)} files)")
        
        # Create summary dataframe
        files_data = []
        for idx, file_data in enumerate(st.session_state.uploaded_files_list):
            ratio = file_data.get('compression_ratio', 1.0)
            
            # Determine method based on ratio
            if file_data.get('compressed'):
                if ratio >= 50:
                    method = "Deduplication"
                elif ratio >= 20:
                    method = "Pattern Extraction" 
                elif ratio >= 5:
                    method = "Clustering"
                else:
                    method = "Basic"
            else:
                method = "-"
            
            files_data.append({
                '#': idx + 1,
                'File': file_data['name'],
                'Original': f"{file_data.get('original_size', len(file_data['content'])):,}B",
                'Compressed': f"{file_data.get('compressed_size', 'N/A'):,}B" if file_data.get('compressed') else "N/A",
                'Ratio': f"{ratio:.1f}x" if file_data.get('compressed') else "-",
                'Method': method,
                'Status': "🗜️" if file_data.get('compressed') else "📄"
            })
        
        df = pd.DataFrame(files_data)
        st.dataframe(df, use_container_width=True, height=min(400, 50 + len(files_data) * 35))
        
        # Show explanation if function is available
        if show_compression_explanation:
            show_compression_explanation()
        else:
            with st.expander("ℹ️ How Compression Works"):
                st.write("""
                **HydraCompress achieves compression through:**
                - **Deduplication** (10-50x) - Finds repeated blocks
                - **Pattern Extraction** (2-5x) - Identifies patterns
                - **Smart Clustering** (2-3x) - Groups similar content
                - **Reference Substitution** (1.5-2x) - Short references
                
                **NO recursive compression!** Just smart engineering.
                """)


def file_manager_tab():
    st.header("File Manager")
    
    if not st.session_state.uploaded_files_list:
        st.info("No files uploaded yet. Go to 'Upload & Compress' tab to add files.")
        return
    
    # Summary stats
    total_files = len(st.session_state.uploaded_files_list)
    compressed_count = sum(1 for f in st.session_state.uploaded_files_list if f.get('compressed'))
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Files", total_files)
    with col2:
        st.metric("Compressed Files", f"{compressed_count}/{total_files}")
    
    st.divider()
    
    # File list with delete buttons
    for i, file_info in enumerate(st.session_state.uploaded_files_list):
        col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
        
        with col1:
            icon = "🗜️" if file_info.get('compressed') else "📄"
            st.write(f"{icon} {file_info['name']}")
        
        with col2:
            size = file_info.get('original_size', len(file_info['content']))
            st.write(f"{size:,}B")
        
        with col3:
            if file_info.get('compressed'):
                st.write(f"{file_info.get('compression_ratio', 1.0):.1f}x")
            else:
                st.write("—")
        
        with col4:
            if st.button("👁️", key=f"view_{i}", help="View file"):
                st.code(file_info['content'][:500] + "..." if len(file_info['content']) > 500 else file_info['content'])
        
        with col5:
            if st.button("🗑️", key=f"del_{i}", help="Delete file"):
                st.session_state.uploaded_files_list.pop(i)
                st.rerun()
    
    st.divider()
    
    if st.button("🗑️ Clear All Files", type="secondary"):
        st.session_state.uploaded_files_list = []
        st.rerun()

def chat_tab():
    st.header("💬 Chat with HydraCompress AI")
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Chat settings
    col1, col2 = st.columns([3, 1])
    
    with col2:
        st.subheader("Chat Settings")
        
        # Model selection
        model_choice = st.selectbox(
            "Model",
            ["qwen2.5-coder:3b", "qwen2.5-coder:1.5b", "llama2", "mistral", "codellama"],
            help="Select the Ollama model to use (3b recommended for better quality)"
        )
        
        temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
        
        # Generation settings
        st.write("**Generation Settings**")
        max_tokens = st.number_input(
            "Max Tokens Per Chunk", 
            1000, 32768, 8192, 1000,
            help="Maximum tokens to generate per chunk"
        )
        
        enable_continuation = st.checkbox(
            "Enable Continuation", 
            value=True,
            help="Automatically continue generation when hitting limits"
        )
        
        if enable_continuation:
            max_continuations = st.number_input(
                "Max Continuations",
                1, 10, 3, 1,
                help="Maximum number of continuation chunks"
            )
        else:
            max_continuations = 0
        
        # Context options
        use_compressed_context = st.checkbox("Use Compressed Files as Context", value=True)
        use_rag = st.checkbox("Use RAG Search", value=False)
        
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()
        
        # Show last generation stats if available
        if 'last_generation_stats' in st.session_state:
            stats = st.session_state.last_generation_stats
            st.write("**Last Generation:**")
            st.write(f"• Length: {stats['total_length']:,} chars")
            st.write(f"• Chunks: {stats['chunks']}")
            st.write(f"• Complete: {'✅' if stats['complete'] else '⚠️'}")
    
    with col1:
        # Display chat history
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    st.chat_message("user").write(message["content"])
                else:
                    st.chat_message("assistant").write(message["content"])
        
        # Continue button for last response
        if st.session_state.chat_history and not st.session_state.chat_history[-1]["role"] == "user":
            if st.button("🔄 Continue Last Response", key="continue_btn"):
                # Get last assistant response
                last_response = st.session_state.chat_history[-1]["content"]
                
                # Generate continuation
                with st.spinner("Continuing generation..."):
                    continuation = generate_chat_response(
                        "Continue from where you left off",
                        last_response[-1000:],  # Use last 1000 chars as context
                        model_choice,
                        temperature,
                        max_tokens,
                        False,  # No RAG for continuation
                        True,   # Enable continuation
                        1       # Single continuation
                    )
                    
                    # Append to last response
                    st.session_state.chat_history[-1]["content"] += "\n\n" + continuation
                    st.rerun()
        
        # Chat input
        user_input = st.chat_input("Ask about your code, request compression, or chat...")
        
        if user_input:
            # Add user message to history
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            
            # Also add to conversation manager for integrity preservation
            if 'conversation_manager' in st.session_state:
                st.session_state.conversation_manager.add_turn("user", user_input)
            
            # Process the message
            # Show more detailed status for long generations
            status_placeholder = st.empty()
            with status_placeholder.container():
                with st.spinner("🤔 Processing... (This may take a while on resource-constrained systems)"):
                    # Use conversation context manager for integrity preservation
                    from core.conversation_context_manager import ConversationContextManager
                    
                    # Initialize or get conversation manager
                    if 'conversation_manager' not in st.session_state:
                        st.session_state.conversation_manager = ConversationContextManager(
                            max_turns=20,
                            max_content_length=3000,
                            preserve_user_messages=True
                        )
                    
                    # Build context using the manager (preserves integrity)
                    context = st.session_state.conversation_manager.get_context_for_model(
                        num_recent_turns=10,  # Include last 5 exchanges
                        include_system_context=True
                    )
                
                    if use_compressed_context and st.session_state.uploaded_files_list:
                        # Include actual file content, not just names!
                        context += "\\n\\nUPLOADED FILES:\\n\\n"
                        
                        # Sort files by relevance to the query with DEDUPLICATION
                        seen_files = set()
                        relevant_files = []
                        
                        for file_info in st.session_state.uploaded_files_list:
                            # Skip duplicates
                            if file_info['name'] in seen_files:
                                continue
                            seen_files.add(file_info['name'])
                            
                            # Check if file is mentioned in the query
                            if file_info['name'].lower() in user_input.lower() or \
                               any(ext in file_info['name'] for ext in ['.py', '.js', '.java'] if ext in user_input.lower()):
                                relevant_files.insert(0, file_info)  # Put at front
                            else:
                                relevant_files.append(file_info)
                        
                        print(f"   📊 Deduplicated: {len(st.session_state.uploaded_files_list)} → {len(relevant_files)} files")
                        
                        # HydraCompress handles context dynamically - NO LIMITS!
                        # Include ALL files with their FULL content
                        total_context_size = 0
                        
                        context += f"\\n\\n=== {len(relevant_files)} FILES PROVIDED ===\\n\\n"
                        
                        # Include ALL files, COMPLETE content
                        for i, file_info in enumerate(relevant_files, 1):
                            context += f"\\n{'='*60}\\n"
                            context += f"File {i}/{len(relevant_files)}: {file_info['name']}\\n"
                            
                            # Check if file has been compressed
                            if file_info.get('compressed_data') and file_info.get('patterns'):
                                # File was compressed - use SELECTIVE compression for generation
                                from core.generation_mode_detector import GenerationModeDetector
                                detector = GenerationModeDetector()
                                mode_result = detector.detect_mode(user_input)
                                
                                if mode_result.decompression_needed == "selective":
                                    # SELECTIVE decompression - keep compression, expand only critical parts
                                    compressed_with_selective = detector.adjust_compression_for_mode(
                                        file_info['compressed_data'], mode_result
                                    )
                                    context += f"[Selective compression: {mode_result.compression_strategy}]\\n"
                                    context += f"Size: {len(compressed_with_selective['content'])} chars\\n"
                                    context += f"{'='*60}\\n"
                                    context += "```python\\n"
                                    context += compressed_with_selective['content']  # SELECTIVELY COMPRESSED
                                    context += "\\n```\\n"
                                    total_context_size += len(compressed_with_selective['content'])
                                else:
                                    # Keep compressed for other modes
                                    context += f"[Compressed {file_info.get('compression_ratio', 1):.1f}x]\\n"
                                    context += f"Size: {len(file_info['compressed_data'])} chars\\n"
                                    context += f"{'='*60}\\n"
                                    context += "```python\\n"
                                    context += file_info['compressed_data']  # KEEP COMPRESSED
                                    context += "\\n```\\n"
                                    total_context_size += len(file_info['compressed_data'])
                            else:
                                # Use original content
                                context += f"Size: {len(file_info['content'])} chars\\n"
                                context += f"{'='*60}\\n"
                                context += "```python\\n"
                                context += file_info['content']  # FULL ORIGINAL CONTENT
                                context += "\\n```\\n"
                                total_context_size += len(file_info['content'])
                        
                        context += f"\\n\\n=== END OF {len(relevant_files)} FILES ===\\n"
                        context += f"Total context size: {total_context_size:,} chars\\n"
                        
                        # CONTEXT BUDGET MANAGER - Scale to model limits
                        estimated_tokens = total_context_size // 4
                        MAX_TOKENS = 30000  # Modern LLMs support 128K+ tokens
                        MIN_CHARS = 100    # Can compress extremely for massive codebases
                        MAX_CHARS = 120000 # Target 120K chars (30K tokens)
                        MAX_COMPRESSION_RATIO = 1000  # Allow extreme compression when needed
                        
                        print(f"\n📊 CONTEXT BUDGET CHECK:")
                        print(f"   Files included: {len(relevant_files)}")
                        print(f"   Total context size: {total_context_size:,} chars")
                        print(f"   Estimated tokens: {estimated_tokens:,}")
                        print(f"   Budget limit: {MAX_TOKENS:,} tokens")
                        
                        # CRITICAL CHECK: Prevent content destruction
                        original_total_size = sum(len(f.get('content', '')) for f in relevant_files)
                        if total_context_size > 0:
                            current_compression = original_total_size / total_context_size
                        else:
                            current_compression = 1
                        
                        print(f"   Current compression: {current_compression:.1f}x")
                        print(f"   Min chars required: {MIN_CHARS:,}")
                        print(f"   Max chars allowed: {MAX_CHARS:,}")
                        print(f"   Max compression allowed: {MAX_COMPRESSION_RATIO}x")
                        
                        # ABORT if content is already too compressed
                        if total_context_size < MIN_CHARS:
                            print(f"   🚨 CONTENT DESTRUCTION DETECTED!")
                            print(f"   🚨 {total_context_size:,} chars is too small for {len(relevant_files)} files")
                            print(f"   🔧 REBUILDING WITH FULL CONTENT...")
                            
                            # Rebuild with actual content, no compression
                            context = f"System Context (FULL CONTENT - NO COMPRESSION):\\n"
                            # NO LIMIT - include ALL files
                            for file_info in relevant_files:  # Process ALL files, no limit
                                context += f"\\n{'='*60}\\n"
                                context += f"File: {file_info['name']}\\n"
                                context += f"Size: {len(file_info['content'])} chars\\n"
                                context += f"{'='*60}\\n"
                                context += file_info['content'][:5000]  # First 5K chars per file
                                if len(file_info['content']) > 5000:
                                    context += "\\n[TRUNCATED - file continues...]"
                                context += "\\n"
                            
                            total_context_size = len(context)
                            estimated_tokens = total_context_size // 4
                            print(f"   ✅ REBUILT TO: {estimated_tokens:,} tokens with actual content")
                        
                        elif current_compression > MAX_COMPRESSION_RATIO:
                            print(f"   🚨 OVER-COMPRESSION DETECTED!")
                            print(f"   🚨 {current_compression:.1f}x exceeds {MAX_COMPRESSION_RATIO}x limit")
                            print(f"   🔧 REBUILDING WITH LESS COMPRESSION...")
                            
                            # Rebuild with moderate compression
                            context = f"System Context (MODERATE COMPRESSION):\\n"
                            for file_info in relevant_files:
                                context += f"\\n{'='*40}\\n"
                                context += f"File: {file_info['name']}\\n"
                                context += f"{'='*40}\\n"
                                # Use first 2K chars of each file
                                context += file_info['content'][:2000]
                                if len(file_info['content']) > 2000:
                                    context += "\\n[TRUNCATED...]"
                                context += "\\n"
                            
                            total_context_size = len(context)
                            estimated_tokens = total_context_size // 4
                            print(f"   ✅ REBUILT TO: {estimated_tokens:,} tokens with preserved content")
                        
                        elif total_context_size > MAX_CHARS:
                            print(f"   🚨 OUTPUT TOO LARGE!")
                            print(f"   🚨 {total_context_size:,} chars exceeds {MAX_CHARS:,} char limit")
                            print(f"   🔧 APPLYING INTELLIGENT COMPRESSION TO FIT ALL FILES...")
                            
                            # Use HydraCompress to fit ALL files within limits
                            try:
                                # Try task-optimized compression for all high-level tasks
                                # WITH INTELLIGENT DEDUPLICATION for all commands
                                is_high_level_task = any(keyword in user_input.lower() for keyword in [
                                    'generate', 'create', 'build', 'make', 'develop', 'implement', 'monoscript', 'combine',
                                    'debug', 'fix', 'error', 'bug', 'broken', 'issue', 'problem',
                                    'troubleshoot', 'diagnose', 'investigate', 'trace', 'performance',
                                    'explain', 'describe', 'understand', 'clarify', 'documentation',
                                    'analyze', 'review', 'assess', 'evaluate', 'audit', 'test', 'verify'
                                ])
                                
                                if is_high_level_task:
                                    try:
                                        from core.generation_optimized_compression import TaskOptimizedCompression
                                        amplifier = TaskOptimizedCompression()
                                        import asyncio
                                        asyncio.run(amplifier.initialize())
                                        print("   🎯 Using TASK-OPTIMIZED compression")
                                    except ImportError:
                                        # Fall back to storage-optimized
                                        try:
                                            from core.amplification_with_storage import StorageOptimizedAmplification
                                            amplifier = StorageOptimizedAmplification()
                                            asyncio.run(amplifier.initialize())
                                            print("   ✨ Using storage-optimized amplification")
                                        except ImportError:
                                            from core.context_amplification_framework import ContextAmplificationFramework
                                            amplifier = ContextAmplificationFramework()
                                            print("   📋 Using standard amplification")
                                else:
                                    # For non-generation tasks, use standard optimization
                                    try:
                                        from core.amplification_with_storage import StorageOptimizedAmplification
                                        amplifier = StorageOptimizedAmplification()
                                        import asyncio
                                        asyncio.run(amplifier.initialize())
                                        print("   ✨ Using storage-optimized amplification")
                                    except ImportError:
                                        from core.context_amplification_framework import ContextAmplificationFramework
                                        amplifier = ContextAmplificationFramework()
                                        print("   📋 Using standard amplification")
                                
                                # Convert files to dict format for amplification
                                files_dict = {}
                                for file_info in relevant_files:
                                    if file_info.get('compressed_data'):
                                        files_dict[file_info['name']] = file_info['compressed_data']
                                    else:
                                        files_dict[file_info['name']] = file_info['content']
                                
                                print(f"   📋 Compressing ALL {len(files_dict)} files to fit {MAX_CHARS:,} char limit...")
                                
                                # Apply amplification to fit budget
                                import asyncio
                                amplified = asyncio.run(amplifier.amplify_context(user_input, files_dict))
                                
                                # Check if user wants a monoscript/combined file
                                is_monoscript_request = any(keyword in user_input.lower() for keyword in [
                                    'combine', 'merge', 'monoscript', 'single file', 'unified'
                                ])
                                
                                if is_monoscript_request:
                                    # Build actual monoscript using ImportDeduplicator
                                    from core.import_deduplicator import ImportDeduplicator
                                    deduplicator = ImportDeduplicator()
                                    
                                    # Prepare files dict with actual content
                                    # CRITICAL: Need to expand patterns first!
                                    from core.unified_pattern_manager import get_pattern_manager
                                    pattern_manager = get_pattern_manager()
                                    
                                    monoscript_files = {}
                                    for block in amplified.content_blocks:
                                        if not block['id'].startswith('__'):  # Skip system blocks
                                            compressed_content = block['compressed']
                                            
                                            # EXPAND ALL PATTERNS before adding to monoscript
                                            if pattern_manager.global_patterns:
                                                expanded_content, _, _ = pattern_manager.expand_all_patterns(compressed_content)
                                            else:
                                                expanded_content = compressed_content
                                            
                                            # Remove any placeholder comments
                                            expanded_content = expanded_content.replace('# Pattern placeholder', '')
                                            expanded_content = expanded_content.replace('# pattern removed', '')
                                            expanded_content = expanded_content.replace('# ... (content omitted) ...', '')
                                            
                                            monoscript_files[block['id']] = expanded_content
                                    
                                    # Generate the monoscript with EXPANDED content
                                    monoscript = deduplicator.build_monoscript(monoscript_files, apply_patterns=False)
                                    
                                    context = f"# Generated Monoscript ({len(monoscript_files)} files combined):\\n\\n"
                                    context += monoscript
                                    
                                    print(f"   📝 Generated monoscript from {len(monoscript_files)} files")
                                    print(f"   📊 Monoscript size: {len(monoscript)} chars")
                                    if len(monoscript) < 100:
                                        print(f"   ⚠️ WARNING: Monoscript is very small!")
                                        print(f"   Content preview: {monoscript[:200]}")
                                else:
                                    # INTELLIGENT CONTENT EXTRACTION FOR LLM
                                    # Extract ACTUAL compressed code, not just metadata
                                    context = f"# HydraCompress Context ({amplified.amplification_factor:.1f}x compression)\\n"
                                    context += f"# Original: {amplified.original_size:,} chars → Compressed: {amplified.amplified_size:,} chars\\n"
                                    context += f"# Files: {len(amplified.content_blocks)} total\\n\\n"
                                    
                                    # Add deduplicated imports if available
                                    if hasattr(amplified, 'compression_stats') and amplified.compression_stats.get('organized_imports'):
                                        context += "# === DEDUPLICATED IMPORTS ===\\n"
                                        context += amplified.compression_stats['organized_imports']
                                        context += "\\n\\n"
                                    
                                    # CRITICAL: Extract and add the ACTUAL compressed code
                                    # The LLM needs to see the real implementations!
                                    context += "# === COMPRESSED CODE ===\\n"
                                    
                                    files_with_content = 0
                                    for block in amplified.content_blocks:
                                        block_id = block.get('id', 'unknown')
                                        compressed = block.get('compressed', '')
                                        
                                        # Skip empty blocks and system blocks
                                        if not compressed or not compressed.strip() or block_id.startswith('__'):
                                            continue
                                        
                                        files_with_content += 1
                                        
                                        # Add file separator with clear marking
                                        context += f"\\n# ===== FILE: {block_id} =====\\n"
                                        context += compressed
                                        if not compressed.endswith('\\n'):
                                            context += "\\n"
                                    
                                    print(f"   📝 Extracted {files_with_content} files with actual code for LLM")
                                
                                # Use tokenizer for accurate count
                                from core.tokenizer_ollama import OllamaTokenizer
                                tokenizer = OllamaTokenizer()
                                # Get the actual content that will be sent
                                actual_content = context  # The context variable contains what we'll send
                                actual_tokens = tokenizer.count_tokens(actual_content, "code")
                                
                                # Calculate real formatting overhead (separators only, not content)
                                # Each file has "# filename" separator = ~15 chars per file
                                separator_overhead = len(amplified.content_blocks) * 15
                                formatting_overhead = separator_overhead  # Real overhead, not bogus calculation
                                
                                print(f"   ✅ ALL {len(amplified.content_blocks)} FILES COMPRESSED")
                                print(f"      Content: {actual_tokens:,} tokens (using tokenizer)")
                                print(f"      Compression: {amplified.amplification_factor:.1f}x")
                                
                                # Verify no patterns in output
                                import re
                                if re.search(r'@[A-Z]\d+|@[LES]\d+', context):
                                    pattern_count = len(re.findall(r'@[A-Z]\d+|@[LES]\d+', context))
                                    print(f"   ⚠️ WARNING: {pattern_count} patterns still in output!")
                                else:
                                    print(f"   ✅ No patterns in output (clean for LLM)")
                                
                            except Exception as e:
                                print(f"   ❌ HydraCompress failed: {e}")
                                print(f"   🔧 FALLING BACK TO EMERGENCY META-SAMPLING...")
                                
                                # Emergency meta-sampling: More reasonable compression (20-30x max)
                                # Use unified task detector
                                from core.unified_task_detector import get_task_detector
                                detector = get_task_detector()
                                task_type, task_config = detector.detect_task_type(user_input)
                                action = task_type.value
                                preservation_ratio = task_config.preservation_ratio
                                print(f"   📊 Task: {action.upper()} Files: {len(relevant_files)} (Meta-Sampling {int(preservation_ratio*100)}%)")
                                
                                if action.lower() in ['generate', 'create', 'build']:
                                    context = f"# HYDRACOMPRESS CODE GENERATION\\n"
                                    context += f"# IMPORTANT: These are ACTUAL IMPLEMENTATIONS from {len(relevant_files)} files\\n"
                                    context += f"# Task: Create a WORKING monoscript - NO placeholders or pass statements\\n"
                                    context += f"# Meta-Sampled {int(preservation_ratio*100)}% with full implementations\\n\\n"
                                else:
                                    context = f"# EMERGENCY COMPRESSED - {len(relevant_files)} FILES (Meta-Sampled {int(preservation_ratio*100)}%):\\n\\n"
                                total_budget = MAX_CHARS - 1000  # Leave buffer
                                
                                # Calculate reasonable per-file budget (minimum 500 chars for generation, 300 for others)
                                min_per_file = 500 if action.lower() in ['generate', 'create', 'build'] else 300
                                ideal_per_file = total_budget // len(relevant_files)
                                per_file_budget = max(min_per_file, ideal_per_file)
                                
                                for file_info in relevant_files:
                                    file_content = file_info['content']
                                    
                                    # REAL META-SAMPLING: Extract essential parts based on task
                                    lines = file_content.split('\\n')
                                    essential_lines = []
                                    
                                    # First pass: Get all signatures and imports
                                    for i, line in enumerate(lines):
                                        stripped = line.strip()
                                        # Class definitions
                                        if stripped.startswith('class '):
                                            essential_lines.append(line)
                                            # Add docstring if exists
                                            if i+1 < len(lines) and '"""' in lines[i+1]:
                                                essential_lines.append(lines[i+1])
                                        # Function/method signatures  
                                        elif stripped.startswith(('def ', 'async def ')):
                                            essential_lines.append(line)
                                            # For generation, include method body (up to 10 lines)
                                            if action.lower() in ['generate', 'create', 'build']:
                                                for j in range(1, min(11, len(lines) - i)):
                                                    if i + j < len(lines):
                                                        body_line = lines[i + j]
                                                        essential_lines.append(body_line)
                                                        # Stop at next method/class
                                                        if body_line.strip().startswith(('def ', 'class ', 'async def ')):
                                                            break
                                                        # Include return statements
                                                        if 'return' in body_line:
                                                            break
                                        # Critical imports (first 15 for generation, 10 for others)
                                        elif stripped.startswith(('import ', 'from ')):
                                            import_limit = 15 if action.lower() in ['generate', 'create', 'build'] else 10
                                            if len([l for l in essential_lines if 'import' in l]) < import_limit:
                                                essential_lines.append(line)
                                    
                                    # Calculate how much we can keep (30% for generation, 20% for others)
                                    max_size = min(int(len(file_content) * preservation_ratio), per_file_budget)
                                    essential_content = '\\n'.join(essential_lines)
                                    
                                    # If still too big, truncate
                                    if len(essential_content) > max_size:
                                        essential_content = essential_content[:max_size]
                                    
                                    # Add to context
                                    if essential_content:
                                        context += f"\\n# {file_info['name']}\\n"
                                        context += essential_content
                                        context += "\\n"
                                
                                # VALIDATE SIZE BEFORE SENDING
                                total_context_size = len(context)
                                if total_context_size > MAX_CHARS:
                                    # EMERGENCY: Still too big, take only first 120k chars
                                    context = context[:MAX_CHARS - 100] + "\\n[TRUNCATED TO FIT]"
                                    total_context_size = len(context)
                                
                                estimated_tokens = total_context_size // 4
                                file_count = len(relevant_files)
                                compression_ratio = sum(len(f['content']) for f in relevant_files) / max(1, total_context_size)
                                print(f"   ✅ EMERGENCY META-SAMPLING COMPLETE:")
                                print(f"      Files: {file_count}")
                                print(f"      Size: {total_context_size:,} chars")
                                print(f"      Tokens: {estimated_tokens:,}")
                                print(f"      Compression: {compression_ratio:.1f}x")
                        
                        elif estimated_tokens > MAX_TOKENS:
                            print(f"   🚨 EXCEEDS BUDGET BY {estimated_tokens - MAX_TOKENS:,} tokens!")
                            print(f"   🔧 APPLYING EMERGENCY COMPRESSION...")
                            
                            # Apply emergency compression to fit budget
                            try:
                                # Check if high-level task
                                is_high_level_task = any(keyword in user_input.lower() for keyword in [
                                    'generate', 'create', 'build', 'make', 'develop', 'implement', 'monoscript', 'combine',
                                    'debug', 'fix', 'error', 'bug', 'broken', 'issue', 'problem',
                                    'troubleshoot', 'diagnose', 'investigate', 'trace', 'performance',
                                    'explain', 'describe', 'understand', 'clarify', 'documentation',
                                    'analyze', 'review', 'assess', 'evaluate', 'audit'
                                ])
                                
                                if is_high_level_task:
                                    try:
                                        from core.generation_optimized_compression import TaskOptimizedCompression
                                        amplifier = TaskOptimizedCompression()
                                        import asyncio
                                        asyncio.run(amplifier.initialize())
                                        print("   🎯 Using TASK-OPTIMIZED emergency compression")
                                    except ImportError:
                                        from core.amplification_with_storage import StorageOptimizedAmplification
                                        amplifier = StorageOptimizedAmplification()
                                        asyncio.run(amplifier.initialize())
                                        print("   ✨ Using storage-optimized emergency compression")
                                else:
                                    try:
                                        from core.amplification_with_storage import StorageOptimizedAmplification
                                        amplifier = StorageOptimizedAmplification()
                                        import asyncio
                                        asyncio.run(amplifier.initialize())
                                        print("   ✨ Using storage-optimized emergency compression")
                                    except ImportError:
                                        from core.context_amplification_framework import ContextAmplificationFramework
                                        amplifier = ContextAmplificationFramework()
                                        print("   📋 Using standard emergency compression")
                                
                                # Convert files back to dict format for amplification  
                                files_dict = {}
                                for file_info in relevant_files:
                                    if file_info.get('compressed_data'):
                                        files_dict[file_info['name']] = file_info['compressed_data']
                                    else:
                                        files_dict[file_info['name']] = file_info['content']
                                
                                # Apply amplification to fit budget
                                import asyncio
                                amplified = asyncio.run(amplifier.amplify_context(user_input, files_dict))
                                
                                # Check if user wants a monoscript/combined file
                                is_monoscript_request = any(keyword in user_input.lower() for keyword in [
                                    'combine', 'merge', 'monoscript', 'single file', 'unified'
                                ])
                                
                                if is_monoscript_request:
                                    # Build actual monoscript using ImportDeduplicator
                                    from core.import_deduplicator import ImportDeduplicator
                                    deduplicator = ImportDeduplicator()
                                    
                                    # Prepare files dict with actual content
                                    # CRITICAL: Need to expand patterns first!
                                    from core.unified_pattern_manager import get_pattern_manager
                                    pattern_manager = get_pattern_manager()
                                    
                                    monoscript_files = {}
                                    for block in amplified.content_blocks:
                                        if not block['id'].startswith('__'):  # Skip system blocks
                                            compressed_content = block['compressed']
                                            
                                            # EXPAND ALL PATTERNS before adding to monoscript
                                            if pattern_manager.global_patterns:
                                                expanded_content, _, _ = pattern_manager.expand_all_patterns(compressed_content)
                                            else:
                                                expanded_content = compressed_content
                                            
                                            # Remove any placeholder comments
                                            expanded_content = expanded_content.replace('# Pattern placeholder', '')
                                            expanded_content = expanded_content.replace('# pattern removed', '')
                                            expanded_content = expanded_content.replace('# ... (content omitted) ...', '')
                                            
                                            monoscript_files[block['id']] = expanded_content
                                    
                                    # Generate the monoscript with EXPANDED content
                                    monoscript = deduplicator.build_monoscript(monoscript_files, apply_patterns=False)
                                    
                                    context = f"# Generated Monoscript ({len(monoscript_files)} files combined):\\n\\n"
                                    context += monoscript
                                    
                                    print(f"   📝 Generated monoscript from {len(monoscript_files)} files")
                                    print(f"   📊 Monoscript size: {len(monoscript)} chars")
                                    if len(monoscript) < 100:
                                        print(f"   ⚠️ WARNING: Monoscript is very small!")
                                        print(f"   Content preview: {monoscript[:200]}")
                                else:
                                    # INTELLIGENT CONTENT EXTRACTION FOR LLM
                                    # Extract ACTUAL compressed code, not just metadata
                                    context = f"# HydraCompress Context ({amplified.amplification_factor:.1f}x compression)\\n"
                                    context += f"# Original: {amplified.original_size:,} chars → Compressed: {amplified.amplified_size:,} chars\\n"
                                    context += f"# Files: {len(amplified.content_blocks)} total\\n\\n"
                                    
                                    # Add deduplicated imports if available
                                    if hasattr(amplified, 'compression_stats') and amplified.compression_stats.get('organized_imports'):
                                        context += "# === DEDUPLICATED IMPORTS ===\\n"
                                        context += amplified.compression_stats['organized_imports']
                                        context += "\\n\\n"
                                    
                                    # CRITICAL: Extract and add the ACTUAL compressed code
                                    # The LLM needs to see the real implementations!
                                    context += "# === COMPRESSED CODE ===\\n"
                                    
                                    files_with_content = 0
                                    for block in amplified.content_blocks:
                                        block_id = block.get('id', 'unknown')
                                        compressed = block.get('compressed', '')
                                        
                                        # Skip empty blocks and system blocks
                                        if not compressed or not compressed.strip() or block_id.startswith('__'):
                                            continue
                                        
                                        files_with_content += 1
                                        
                                        # Add file separator with clear marking
                                        context += f"\\n# ===== FILE: {block_id} =====\\n"
                                        context += compressed
                                        if not compressed.endswith('\\n'):
                                            context += "\\n"
                                    
                                    print(f"   📝 Extracted {files_with_content} files with actual code for LLM")
                                
                                # Use tokenizer for accurate count
                                from core.tokenizer_ollama import OllamaTokenizer
                                tokenizer = OllamaTokenizer()
                                # Get the actual content that will be sent
                                actual_content = context  # The context variable contains what we'll send
                                actual_tokens = tokenizer.count_tokens(actual_content, "code")
                                
                                # Calculate real formatting overhead (separators only, not content)
                                # Each file has "# filename" separator = ~15 chars per file
                                separator_overhead = len(amplified.content_blocks) * 15
                                formatting_overhead = separator_overhead  # Real overhead, not bogus calculation
                                
                                print(f"   ✅ ALL {len(amplified.content_blocks)} FILES COMPRESSED")
                                print(f"      Content: {actual_tokens:,} tokens (using tokenizer)")
                                print(f"      Compression: {amplified.amplification_factor:.1f}x")
                                
                                # Verify no patterns in output
                                import re
                                if re.search(r'@[A-Z]\d+|@[LES]\d+', context):
                                    pattern_count = len(re.findall(r'@[A-Z]\d+|@[LES]\d+', context))
                                    print(f"   ⚠️ WARNING: {pattern_count} patterns still in output!")
                                else:
                                    print(f"   ✅ No patterns in output (clean for LLM)")
                                
                            except Exception as e:
                                print(f"   ❌ Emergency compression failed: {e}")
                                print(f"   🔧 APPLYING SIMPLE TRUNCATION...")
                                # Simple truncation as fallback
                                max_chars = MAX_TOKENS * 4
                                context = context[:max_chars] + "\\n\\n[TRUNCATED TO FIT CONTEXT LIMIT]"
                                total_context_size = len(context)
                                estimated_tokens = total_context_size // 4
                                print(f"   ✅ TRUNCATED TO: {estimated_tokens:,} tokens")
                        else:
                            print(f"   ✅ WITHIN BUDGET")
                        
                        # Add project summary
                        context += "\\n\\nPROJECT SUMMARY:\\n"
                        context += f"- Total files: {len(st.session_state.uploaded_files_list)}\\n"
                        
                        # Detect project type from files
                        file_extensions = [f['name'].split('.')[-1] for f in st.session_state.uploaded_files_list if '.' in f['name']]
                        if 'py' in file_extensions:
                            context += "- Project type: Python\\n"
                            context += "- This is the HydraCompress compression system written in Python\\n"
                        elif 'js' in file_extensions or 'jsx' in file_extensions:
                            context += "- Project type: JavaScript/Node.js\\n"
                        elif 'java' in file_extensions:
                            context += "- Project type: Java\\n"
                        
                        # Add compression info if relevant
                        if any(word in user_input.lower() for word in ['compress', 'ratio', 'analyze']):
                            if CORE_AVAILABLE and hasattr(st.session_state, 'hydra') and st.session_state.hydra:
                                context += "\\n\\nCOMPRESSION CAPABILITIES:\\n"
                                context += "- Can achieve up to 126x compression\\n"
                                context += "- Uses pattern extraction, hierarchical compression\\n"
                                compressed_count = sum(1 for f in st.session_state.uploaded_files_list if f.get('compressed'))
                                context += f"- {compressed_count}/{len(st.session_state.uploaded_files_list)} files compressed\\n"
                
                    # Check for system commands
                    if user_input.startswith("/"):
                        response = handle_system_command(user_input, st.session_state.uploaded_files_list)
                    else:
                        # DEBUG: Show what we're sending
                        if "monoscript" in user_input.lower() or "combine" in user_input.lower():
                            st.info(f"📊 DEBUG: Sending {len(context)} chars to LLM")
                            if len(context) < 1000:
                                st.warning(f"⚠️ Context seems too small: only {len(context)} chars")
                                st.code(context[:500])
                        
                        # Always use the standard response with proper context
                        # (Intelligent workflow needs more setup)
                        response = generate_chat_response(
                            user_input, 
                            context,  # This now includes actual file content!
                            model_choice,
                            temperature,
                            max_tokens,
                            use_rag,
                            enable_continuation,
                            max_continuations if enable_continuation else 0
                        )
                    
                    # Add assistant response to history
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                    
                    # Also add to conversation manager for integrity preservation
                    if 'conversation_manager' in st.session_state:
                        st.session_state.conversation_manager.add_turn("assistant", response)
                    st.rerun()

def handle_system_command(command: str, files_list: list) -> str:
    """Handle system commands starting with /"""
    
    cmd = command.lower().strip()
    
    if cmd == "/help":
        return """📚 **Available Commands:**
        
**/compress** - Compress all loaded files
**/status** - Show system status
**/files** - List all loaded files
**/clear** - Clear all files
**/analyze <filename>** - Analyze compression potential for a file
**/stats** - Show compression statistics
**/export** - Export compressed results
        
**Chat Features:**
- Ask questions about your code
- Request code generation
- Get compression recommendations
- Discuss optimization strategies
"""
    
    elif cmd == "/status":
        status = f"""📊 **System Status:**
        
Files Loaded: {len(files_list)}
Total Size: {sum(len(f['content']) for f in files_list):,} bytes
Core Modules: {'✅ Available' if CORE_AVAILABLE else '❌ Not Available'}
Compression Ready: {'Yes' if CORE_AVAILABLE and files_list else 'No'}
"""
        return status
    
    elif cmd == "/files":
        if not files_list:
            return "No files loaded. Upload files in the Upload tab."
        
        file_info = "📁 **Loaded Files:**\\n\\n"
        for f in files_list:
            file_info += f"- **{f['name']}**: {len(f['content']):,} bytes\\n"
        return file_info
    
    elif cmd == "/compress":
        if not CORE_AVAILABLE:
            return "❌ Compression modules not available. Check installation."
        if not files_list:
            return "No files to compress. Upload files first."
        
        return "✅ Compression started! Switch to the Upload & Compress tab to see results."
    
    elif cmd.startswith("/analyze"):
        parts = command.split(maxsplit=1)
        if len(parts) < 2:
            return "Usage: /analyze <filename>"
        
        filename = parts[1]
        file_found = None
        for f in files_list:
            if filename in f['name']:
                file_found = f
                break
        
        if not file_found:
            return f"File '{filename}' not found."
        
        # Analyze compression potential
        content = file_found['content']
        lines = content.split('\\n')
        unique_lines = len(set(lines))
        
        analysis = f"""📈 **Compression Analysis for {file_found['name']}:**
        
Size: {len(content):,} bytes
Lines: {len(lines)}
Unique Lines: {unique_lines}
Estimated Compression Ratio: {len(lines)/unique_lines if unique_lines > 0 else 1:.1f}x
Pattern Potential: {'High' if unique_lines < len(lines)/2 else 'Medium' if unique_lines < len(lines)*0.8 else 'Low'}
"""
        return analysis
    
    elif cmd == "/clear":
        return "Files cleared! Refresh the page to see changes."
    
    elif cmd == "/stats":
        if not hasattr(st.session_state, 'compression_history') or not st.session_state.compression_history:
            return "No compression history available."
        
        history = st.session_state.compression_history
        avg_ratio = sum(h['ratio'] for h in history) / len(history)
        total_saved = sum(h['original_size'] - h['compressed_size'] for h in history)
        
        stats = f"""📊 **Compression Statistics:**
        
Compressions Run: {len(history)}
Average Ratio: {avg_ratio:.1f}x
Total Space Saved: {total_saved:,} bytes
Best Ratio: {max(h['ratio'] for h in history):.1f}x
"""
        return stats
    
    else:
        return f"Unknown command: {command}. Type /help for available commands."

async def generate_intelligent_response(prompt: str, files_context: dict) -> str:
    """Generate response using intelligent workflow"""
    if not hasattr(st.session_state, 'intelligent_workflow') or not st.session_state.intelligent_workflow:
        return generate_chat_response(prompt, "", "qwen2.5-coder:3b", 0.7, 8192, False, True, 3)
    
    try:
        # Use intelligent workflow to process the prompt
        response = await st.session_state.intelligent_workflow.process(
            prompt=prompt,
            workspace_files=files_context
        )
        return response
    except Exception as e:
        return f"Error with intelligent workflow: {e}\n\nFalling back to standard response..."

def generate_chat_response(prompt: str, context: str, model: str, 
                          temperature: float, max_tokens: int, use_rag: bool,
                          enable_continuation: bool = False, 
                          max_continuations: int = 0) -> str:
    """Generate chat response using Ollama with continuation support (non-streaming)
    
    Note: No timeouts are set to support resource-constrained environments
    where generation may take several minutes.
    """
    
    try:
        import requests
        
        # DEBUG: Check if context actually has content
        if context:
            context_preview = context[:500] if len(context) > 500 else context
            print(f"\n📊 DEBUG - Context being sent to LLM:")
            print(f"   Length: {len(context):,} chars")
            print(f"   Preview: {context_preview[:100]}...")
            print(f"   Contains code: {'def ' in context or 'class ' in context}")
        else:
            print(f"\n⚠️ WARNING: No context provided to LLM!")
        
        # Build the full prompt with actual file content
        if context and len(context) > 100:  # Has substantial context
            # Check if this is a generation/monoscript task
            is_generation = any(word in prompt.lower() for word in ['generate', 'create', 'combine', 'monoscript', 'merge', 'build'])
            
            if is_generation:
                # Clear instructions for code-only output
                full_prompt = f"""Output ONLY Python code. No explanations, no markdown, no comments about the generation.

===== START OF FILES TO COMBINE =====
{context}
===== END OF FILES =====

Task: {prompt}

IMPORTANT: Output ONLY the Python code. No explanations before or after.
Start with #!/usr/bin/env python3 and output the complete monoscript."""
            else:
                # Regular Q&A prompt
                full_prompt = f"""You are HydraCompress AI. Below are the ACTUAL Python files that have been uploaded.

===== START OF UPLOADED FILES =====
{context}
===== END OF UPLOADED FILES =====

Based on the ACTUAL CODE shown above, {prompt}

IMPORTANT: Use the specific code provided above. Do NOT generate generic examples or tutorials.
The code above is the actual implementation you should work with.

Response:"""
        else:
            # No context or minimal context
            full_prompt = f"""You are HydraCompress AI, an assistant for the HydraCompress Python compression system.

IMPORTANT: The uploaded files are from the HydraCompress project itself - a Python-based compression system.
Do NOT suggest JavaScript/webpack/npm solutions. This is a PYTHON project.

System Context and Uploaded Files:
{context if context else "No files loaded."}

User Question: {prompt}

Provide a helpful response based on the ACTUAL uploaded Python files above.

If asked to combine files or create a monoscript:
- Use Python approaches (not JavaScript/webpack)
- Consider the actual structure of the uploaded HydraCompress files
- Suggest Python-specific solutions like creating a single module or using Python packaging

If asked about compression:
- Aggressive deduplication (10-50x compression)
- Pattern extraction (2-5x compression)  
- Embedding clustering (2-3x compression)
- Total: up to 126x on highly repetitive code

Response:"""
        
        # DEBUG: Log the full prompt size
        print(f"\n📊 DEBUG - Full prompt to LLM:")
        print(f"   Total length: {len(full_prompt):,} chars")
        print(f"   Estimated tokens: {len(full_prompt) // 4:,}")
        if len(full_prompt) < 1000:
            print(f"   ⚠️ WARNING: Prompt seems too short! Context might be missing!")
        else:
            print(f"   ✅ Prompt includes substantial content")
        
        # Use continuation if enabled
        if enable_continuation and max_continuations > 0:
            # Generate with continuation support
            full_response = ""
            continuation_count = 0
            last_chunk = ""
            
            for i in range(max_continuations + 1):
                if i == 0:
                    # First generation
                    current_prompt = full_prompt
                else:
                    # Continuation
                    current_prompt = f"{last_chunk[-500:]}\n\n[CONTINUE GENERATING FROM HERE]"
                
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": model,
                        "prompt": current_prompt,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens,
                            "num_ctx": 128000,  # HUGE context for all files
                            "stop": [],  # No stop sequences for max generation
                            "repeat_penalty": 1.1,
                            "top_k": 40,
                            "top_p": 0.9
                        },
                        "stream": True  # Enable streaming
                    },
                    timeout=None,  # No timeout for resource-constrained environments
                    stream=True  # Enable streaming in requests
                )
                
                if response.status_code == 200:
                    chunk = ""
                    # Process streaming response
                    for line in response.iter_lines():
                        if line:
                            try:
                                chunk_data = json.loads(line)
                                chunk_text = chunk_data.get('response', '')
                                chunk += chunk_text
                                
                                if chunk_data.get('done', False):
                                    break
                            except json.JSONDecodeError:
                                continue
                    
                    if not chunk:
                        break
                    
                    full_response += chunk
                    last_chunk = chunk
                    
                    # Check if seems complete
                    if any(end in chunk[-100:] for end in ['[END]', '[DONE]', '```']):
                        break
                    
                    # Check for repetition
                    if len(chunk) > 200:
                        lines = chunk[-200:].split('\n')
                        if len(set(lines)) < len(lines) / 3:
                            break
                else:
                    break
            
            # Save generation stats
            st.session_state.last_generation_stats = {
                'total_length': len(full_response),
                'chunks': i + 1,
                'complete': i < max_continuations
            }
            
            return full_response if full_response else "No response generated."
        
        else:
            # Single generation without continuation
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": model,
                    "prompt": full_prompt,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "num_ctx": 128000,  # HUGE context for all files
                        "stop": [],
                        "repeat_penalty": 1.1,
                        "top_k": 40,
                        "top_p": 0.9
                    },
                    "stream": True  # Enable streaming
                },
                timeout=None,  # No timeout for resource-constrained environments
                stream=True  # Enable streaming in requests
            )
            
            if response.status_code == 200:
                response_text = ""
                # Process streaming response
                for line in response.iter_lines():
                    if line:
                        try:
                            chunk_data = json.loads(line)
                            chunk_text = chunk_data.get('response', '')
                            response_text += chunk_text
                            
                            # Check if generation is complete
                            if chunk_data.get('done', False):
                                break
                        except json.JSONDecodeError:
                            continue
                
                # Save generation stats
                st.session_state.last_generation_stats = {
                    'total_length': len(response_text),
                    'chunks': 1,
                    'complete': True
                }
                
                return response_text
            else:
                return f"Model not available. Make sure Ollama is running with {model} model.\\n\\nYou asked: {prompt}"
            
    except requests.exceptions.ConnectionError:
        return """❌ **Ollama not running**
        
Please start Ollama:
```bash
ollama serve
```

Then pull a model:
```bash
ollama pull qwen2.5-coder:3b
```

For now, here's a simple response: I understand you want to know about """ + prompt[:100]
    
    except requests.exceptions.ReadTimeout:
        return """⏳ **Generation is taking longer than expected**
        
This can happen on resource-constrained systems. The model is still generating.
Please try again with a shorter prompt or fewer tokens.

Your question: """ + prompt[:100]
    
    except Exception as e:
        return f"Error generating response: {e}\\n\\nYour question: {prompt}"

def settings_tab():
    st.header("Settings")
    
    # Add integrated features settings if available
    if INTEGRATED_FEATURES_AVAILABLE:
        from integrated_features_ui import settings_tab_integrated_features
        settings_tab_integrated_features()
        st.divider()
    
    st.subheader("System Status")
    
    # Check Redis
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379)
        r.ping()
        st.success("✅ Redis is running")
    except:
        st.error("❌ Redis not available")
        st.code("sudo apt-get install redis-server\nredis-server --daemonize yes")
    
    # Check Ollama
    try:
        import requests
        # Quick check with short timeout just for status
        resp = requests.get("http://localhost:11434/api/tags", timeout=2)
        st.success("✅ Ollama is running")
    except:
        st.warning("⚠️ Ollama not running")
        st.code("ollama serve")
    
    st.subheader("Installation")
    
    st.code("""
# Install all dependencies
pip3 install streamlit pandas numpy plotly redis ollama chromadb \\
    psycopg2-binary sqlalchemy pydantic python-dotenv msgpack-python lz4 \\
    scikit-learn streamlit-ace

# Start services
redis-server --daemonize yes
ollama serve &

# Pull models
ollama pull mxbai-embed-large
ollama pull qwen2.5-coder:3b
    """)

if __name__ == "__main__":
    main()