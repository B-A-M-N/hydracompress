#!/bin/bash

# HydraCompress Startup Script

echo "🔮 Starting HydraCompress..."

# Check if Redis is running
if ! pgrep -x "redis-server" > /dev/null; then
    echo "Starting Redis..."
    redis-server --daemonize yes
fi

# Check if PostgreSQL is running
if ! pg_isready > /dev/null 2>&1; then
    echo "PostgreSQL is not running. Please start it manually:"
    echo "  sudo systemctl start postgresql"
    echo "Or:"
    echo "  sudo service postgresql start"
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "Starting Ollama..."
    ollama serve > /dev/null 2>&1 &
    sleep 2
fi

# Check for required models
echo "Checking Ollama models..."
if ! ollama list | grep -q "mxbai-embed-large"; then
    echo "Pulling mxbai-embed-large model..."
    ollama pull mxbai-embed-large
fi

if ! ollama list | grep -q "qwen2.5-coder:1.5b"; then
    echo "Pulling qwen2.5-coder:1.5b model..."
    ollama pull qwen2.5-coder:1.5b
fi

# Create necessary directories
mkdir -p chromadb

# Copy .env if not exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# Launch Streamlit
echo "🚀 Launching HydraCompress UI..."
streamlit run app.py --server.port 8501 --server.address localhost