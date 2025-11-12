#!/bin/bash

echo "🔮 Installing and Running HydraCompress..."

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Install pip if not present
if ! command_exists pip3; then
    echo "Installing pip3..."
    sudo apt-get update
    sudo apt-get install -y python3-pip
fi

# Install system dependencies
echo "Installing system dependencies..."
sudo apt-get install -y python3-dev build-essential

# Install Python packages
echo "Installing Python packages..."
pip3 install --upgrade pip

# Core requirements
pip3 install streamlit pandas numpy scipy scikit-learn

# Database packages
pip3 install redis psycopg2-binary sqlalchemy

# Embedding and ML
pip3 install ollama chromadb

# API and async
pip3 install fastapi uvicorn pydantic pydantic-settings aiofiles

# Utilities
pip3 install python-dotenv tqdm structlog msgpack-python lz4

# UI additions
pip3 install plotly streamlit-ace

# Additional
pip3 install chardet

echo "✅ Dependencies installed"

# Check if Redis is installed
if ! command_exists redis-server; then
    echo "Installing Redis..."
    sudo apt-get install -y redis-server
fi

# Start Redis if not running
if ! pgrep -x "redis-server" > /dev/null; then
    echo "Starting Redis..."
    redis-server --daemonize yes
fi

# Check if Ollama is installed
if ! command_exists ollama; then
    echo "Installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
fi

# Start Ollama if not running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "Starting Ollama..."
    ollama serve > /dev/null 2>&1 &
    sleep 3
fi

# Pull models
echo "Checking Ollama models..."
if ! ollama list | grep -q "mxbai-embed-large"; then
    echo "Pulling mxbai-embed-large..."
    ollama pull mxbai-embed-large
fi

if ! ollama list | grep -q "qwen2.5-coder"; then
    echo "Pulling qwen2.5-coder:1.5b..."
    ollama pull qwen2.5-coder:1.5b
fi

# Create necessary directories
mkdir -p chromadb

# Create .env if not exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env 2>/dev/null || cat > .env << 'EOF'
OLLAMA_HOST=http://localhost:11434
EMBEDDING_MODEL=mxbai-embed-large
GENERATION_MODEL=qwen2.5-coder:1.5b
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
SQLITE_PATH=./hydracompress.db
CHROMADB_PATH=./chromadb
EOF
fi

echo "🚀 Launching HydraCompress..."

# Try different launch methods
if command_exists streamlit; then
    streamlit run app.py
elif python3 -m streamlit --version > /dev/null 2>&1; then
    python3 -m streamlit run app.py
else
    echo "Streamlit not found in PATH, installing to user directory..."
    pip3 install --user streamlit
    export PATH="$PATH:$HOME/.local/bin"
    
    if [ -f "$HOME/.local/bin/streamlit" ]; then
        $HOME/.local/bin/streamlit run app.py
    else
        python3 -m streamlit run app.py
    fi
fi