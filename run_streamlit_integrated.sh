#!/bin/bash

# Run HydraCompress Streamlit UI with Integrated Features
# This script ensures all services are running before launching

echo "🔮 HydraCompress with Integrated Features"
echo "=========================================="
echo "REAL compression through:"
echo "  • Deduplication (10-50x)"
echo "  • Pattern extraction (2-5x)" 
echo "  • Smart clustering (2-3x)"
echo "  • Reference substitution (1.5-2x)"
echo "NO recursive compression!"
echo "=========================================="
echo ""

# Check if Redis is running
echo "🔍 Checking Redis..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo "⚠️ Redis not running. Starting Redis..."
    redis-server --daemonize yes
    sleep 2
    if redis-cli ping > /dev/null 2>&1; then
        echo "✅ Redis started successfully"
    else
        echo "❌ Failed to start Redis. Some features may be limited."
    fi
else
    echo "✅ Redis is running"
fi

# Check if Ollama is running
echo "🔍 Checking Ollama..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️ Ollama not running. Starting Ollama..."
    ollama serve > /dev/null 2>&1 &
    sleep 3
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✅ Ollama started successfully"
    else
        echo "❌ Failed to start Ollama. LLM features will be limited."
    fi
else
    echo "✅ Ollama is running"
fi

# Check for required models
echo "🔍 Checking Ollama models..."
if ollama list | grep -q "mxbai-embed-large"; then
    echo "✅ Embedding model available"
else
    echo "⚠️ Embedding model not found. Pull with: ollama pull mxbai-embed-large"
fi

if ollama list | grep -q "qwen2.5-coder"; then
    echo "✅ Generation model available"
else
    echo "⚠️ Generation model not found. Pull with: ollama pull qwen2.5-coder:1.5b"
fi

echo ""
echo "🚀 Starting HydraCompress Streamlit UI..."
echo "=========================================="
echo ""

# Set environment variables for integrated features
export HYDRA_PERFORMANCE_PROFILE=BALANCED
export HYDRA_ENABLE_INTEGRATED=true

# Run Streamlit
python3 -m streamlit run standalone_app.py \
    --server.port 8501 \
    --server.address localhost \
    --browser.gatherUsageStats false \
    --theme.primaryColor="#FF6B6B" \
    --theme.backgroundColor="#0E1117" \
    --theme.secondaryBackgroundColor="#262730" \
    --theme.textColor="#FAFAFA"