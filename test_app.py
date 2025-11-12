import streamlit as st

st.title("HydraCompress Test")
st.write("If you can see this, Streamlit is working!")

# Test file upload
uploaded_file = st.file_uploader("Test file upload", type=['txt', 'py'])
if uploaded_file:
    content = uploaded_file.read().decode('utf-8')
    st.code(content[:500])

# Test basic compression
if st.button("Test Compression"):
    st.success("Button works!")
    
st.info("Now testing module imports...")

# Test imports one by one
imports_status = {}

try:
    import pandas
    imports_status['pandas'] = "✅"
except:
    imports_status['pandas'] = "❌"

try:
    import numpy
    imports_status['numpy'] = "✅"
except:
    imports_status['numpy'] = "❌"

try:
    import redis
    imports_status['redis'] = "✅"
except:
    imports_status['redis'] = "❌"

try:
    import ollama
    imports_status['ollama'] = "✅"
except:
    imports_status['ollama'] = "❌"

try:
    import chromadb
    imports_status['chromadb'] = "✅"
except:
    imports_status['chromadb'] = "❌"

try:
    import psycopg2
    imports_status['psycopg2'] = "✅"
except:
    imports_status['psycopg2'] = "❌"

# Display import status
st.subheader("Module Status:")
for module, status in imports_status.items():
    st.write(f"{status} {module}")

# Test local imports
st.subheader("Local Module Test:")
try:
    from config.settings import settings
    st.success("✅ Config module loads")
except Exception as e:
    st.error(f"❌ Config error: {e}")

try:
    from core.pattern_extractor import PatternExtractor
    st.success("✅ Core modules load")
except Exception as e:
    st.error(f"❌ Core error: {e}")