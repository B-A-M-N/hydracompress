#!/bin/bash

echo "🔮 HydraCompress Startup Script"
echo "================================"

# Install Python dependencies
echo "📦 Installing dependencies..."
pip3 install plotly streamlit pandas numpy 2>/dev/null

# Optional dependencies (don't fail if they don't install)
echo "📦 Installing optional dependencies..."
pip3 install redis psycopg2-binary chromadb ollama scikit-learn msgpack-python lz4 2>/dev/null || true

# Start Redis if available
if command -v redis-server >/dev/null 2>&1; then
    if ! pgrep -x "redis-server" > /dev/null; then
        echo "🚀 Starting Redis..."
        redis-server --daemonize yes
    fi
    echo "✅ Redis available"
else
    echo "⚠️  Redis not available - some features limited"
fi

# Start Ollama if available
if command -v ollama >/dev/null 2>&1; then
    if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "🚀 Starting Ollama..."
        ollama serve > /dev/null 2>&1 &
        sleep 2
    fi
    echo "✅ Ollama available"
else
    echo "⚠️  Ollama not available - AI features limited"
fi

# Create necessary directories
mkdir -p chromadb

echo ""
echo "================================"
echo "🚀 Launching HydraCompress..."
echo "================================"
echo ""

# Run the app
python3 -m streamlit run standalone_app.py