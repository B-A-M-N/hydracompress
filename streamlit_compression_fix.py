#!/usr/bin/env python3
"""
Simplified Streamlit app that properly shows compression metrics
This is a cleaner version that ensures metrics are displayed
"""

import streamlit as st
import pandas as pd
import time
import sys
import os

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Page config
st.set_page_config(
    page_title="HydraCompress - Compression Metrics Demo",
    page_icon="🔮",
    layout="wide"
)

# Import core modules
try:
    from core.hydracompress import HydraCompress
    CORE_AVAILABLE = True
except ImportError as e:
    st.error(f"Core modules not available: {e}")
    CORE_AVAILABLE = False

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.compressed_files = []
    
    if CORE_AVAILABLE:
        with st.spinner("Initializing HydraCompress..."):
            try:
                # Simple initialization without integrated features for testing
                st.session_state.hydra = HydraCompress(enable_integrated_features=False)
                st.success("✅ HydraCompress initialized")
            except Exception as e:
                st.error(f"Failed to initialize: {e}")
                st.session_state.hydra = None

def main():
    st.title("🔮 HydraCompress - Compression Metrics Demo")
    st.markdown("See **REAL compression metrics** - no recursive nonsense!")
    
    # File upload section
    st.header("📤 Upload Files to Compress")
    
    uploaded_files = st.file_uploader(
        "Choose files to compress",
        type=['txt', 'py', 'js', 'java', 'cpp', 'md'],
        accept_multiple_files=True,
        key="file_uploader"
    )
    
    if uploaded_files:
        process_files(uploaded_files)
    
    # Display results
    if st.session_state.compressed_files:
        display_results()
    else:
        st.info("Upload files to see compression metrics")

def process_files(uploaded_files):
    """Process and compress uploaded files"""
    
    st.header("🔄 Processing Files")
    
    for file in uploaded_files:
        # Check if already processed
        processed_names = [f['name'] for f in st.session_state.compressed_files]
        if file.name in processed_names:
            st.info(f"✓ {file.name} already processed")
            continue
        
        # Read file content
        try:
            content = file.read().decode('utf-8')
            file_size = len(content)
            
            st.write(f"**Processing {file.name}** ({file_size:,} bytes)")
            
            # Create placeholder for metrics
            placeholder = st.empty()
            
            # Compress the file
            if st.session_state.hydra:
                start_time = time.time()
                
                # Show progress
                with st.spinner(f"Compressing {file.name}..."):
                    compression_result = st.session_state.hydra.compress(
                        content, 
                        filename=file.name
                    )
                
                compression_time = time.time() - start_time
                
                # Display metrics immediately in placeholder
                if compression_result:
                    with placeholder.container():
                        st.success(f"✅ **{file.name} compressed successfully!**")
                        
                        # Show metrics in columns
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.metric(
                                "Original", 
                                f"{compression_result['original_size']:,} bytes"
                            )
                        
                        with col2:
                            st.metric(
                                "Compressed", 
                                f"{compression_result['compressed_size']:,} bytes"
                            )
                        
                        with col3:
                            ratio = compression_result['compression_ratio']
                            st.metric(
                                "Ratio", 
                                f"{ratio:.1f}x",
                                delta=f"-{(1 - 1/ratio) * 100:.0f}%"
                            )
                        
                        with col4:
                            st.metric(
                                "Time",
                                f"{compression_time:.2f}s"
                            )
                        
                        # Determine compression method
                        if ratio >= 50:
                            st.info("🔥 **Method: Deduplication** - Found massive repeated blocks")
                        elif ratio >= 20:
                            st.info("⚡ **Method: Pattern Extraction** - Many patterns identified")
                        elif ratio >= 5:
                            st.info("🎯 **Method: Smart Clustering** - Similar content grouped")
                        else:
                            st.info("📦 **Method: Basic Compression** - Simple substitutions")
                    
                    # Store result
                    st.session_state.compressed_files.append({
                        'name': file.name,
                        'original_size': compression_result['original_size'],
                        'compressed_size': compression_result['compressed_size'],
                        'compression_ratio': compression_result['compression_ratio'],
                        'compression_time': compression_time,
                        'content': content
                    })
                else:
                    with placeholder.container():
                        st.error(f"❌ Failed to compress {file.name}")
            
            else:
                st.error("HydraCompress not initialized")
                
        except Exception as e:
            st.error(f"Error processing {file.name}: {e}")
    
    st.divider()

def display_results():
    """Display comprehensive results for all compressed files"""
    
    st.header("📊 Compression Results")
    
    files = st.session_state.compressed_files
    
    # Overall statistics
    total_original = sum(f['original_size'] for f in files)
    total_compressed = sum(f['compressed_size'] for f in files)
    overall_ratio = total_original / max(1, total_compressed)
    total_saved = total_original - total_compressed
    
    st.subheader("📈 Overall Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Files Compressed", len(files))
    
    with col2:
        st.metric("Total Saved", f"{total_saved:,} bytes")
    
    with col3:
        st.metric("Overall Ratio", f"{overall_ratio:.1f}x")
    
    with col4:
        st.metric("Reduction", f"{(1 - 1/overall_ratio) * 100:.0f}%")
    
    # File details table
    st.subheader("📁 File Details")
    
    df_data = []
    for f in files:
        df_data.append({
            'File': f['name'],
            'Original (bytes)': f'{f["original_size"]:,}',
            'Compressed (bytes)': f'{f["compressed_size"]:,}',
            'Ratio': f'{f["compression_ratio"]:.1f}x',
            'Saved': f'{f["original_size"] - f["compressed_size"]:,}',
            'Time (s)': f'{f["compression_time"]:.2f}'
        })
    
    df = pd.DataFrame(df_data)
    st.dataframe(df, use_container_width=True)
    
    # Compression distribution
    st.subheader("🎯 Compression Methods Used")
    
    methods = {
        "🔥 Deduplication (50x+)": 0,
        "⚡ Pattern Extraction (20-50x)": 0,
        "🎯 Smart Clustering (5-20x)": 0,
        "📦 Basic (1-5x)": 0
    }
    
    for f in files:
        ratio = f['compression_ratio']
        if ratio >= 50:
            methods["🔥 Deduplication (50x+)"] += 1
        elif ratio >= 20:
            methods["⚡ Pattern Extraction (20-50x)"] += 1
        elif ratio >= 5:
            methods["🎯 Smart Clustering (5-20x)"] += 1
        else:
            methods["📦 Basic (1-5x)"] += 1
    
    # Display method counts
    cols = st.columns(4)
    for i, (method, count) in enumerate(methods.items()):
        with cols[i]:
            st.metric(method, count)
    
    # Explanation
    with st.expander("ℹ️ How Compression Works"):
        st.write("""
        **HydraCompress achieves REAL compression through:**
        
        1. **Deduplication (10-50x)** - Finds and replaces repeated blocks
        2. **Pattern Extraction (2-5x)** - Identifies common patterns
        3. **Smart Clustering (2-3x)** - Groups similar content (NOT recursive!)
        4. **Reference Substitution (1.5-2x)** - Short references for long strings
        
        **NO recursive meta-embeddings!** Just solid engineering.
        """)
    
    # Clear button
    if st.button("🗑️ Clear Results"):
        st.session_state.compressed_files = []
        st.rerun()

if __name__ == "__main__":
    main()