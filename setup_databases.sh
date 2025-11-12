#!/bin/bash

echo "🔮 Setting up HydraCompress Hierarchical Memory System"
echo "====================================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 1. REDIS - Fast cache layer
echo "📦 Setting up Redis (Fast Cache)..."
if ! command_exists redis-server; then
    echo "Installing Redis..."
    sudo apt-get update
    sudo apt-get install -y redis-server redis-tools
fi

# Start Redis
if ! pgrep -x "redis-server" > /dev/null; then
    echo "Starting Redis..."
    redis-server --daemonize yes
fi

# Test Redis
redis-cli ping > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ Redis is running on port 6379"
else
    echo "❌ Redis failed to start"
fi

# 2. PostgreSQL - Persistent storage
echo ""
echo "📦 Setting up PostgreSQL (Persistent Storage)..."
if ! command_exists psql; then
    echo "Installing PostgreSQL..."
    sudo apt-get install -y postgresql postgresql-contrib
fi

# Start PostgreSQL
sudo systemctl start postgresql 2>/dev/null || sudo service postgresql start 2>/dev/null

# Create database and user
sudo -u postgres psql <<EOF 2>/dev/null
CREATE DATABASE hydracompress;
CREATE USER hydra WITH PASSWORD 'hydra123';
GRANT ALL PRIVILEGES ON DATABASE hydracompress TO hydra;
EOF

echo "✅ PostgreSQL configured (database: hydracompress)"

# 3. SQLite - Ground truth storage (automatic)
echo ""
echo "📦 SQLite (Ground Truth Storage)..."
echo "✅ SQLite is built-in to Python - no setup needed"

# 4. ChromaDB - Vector embeddings
echo ""
echo "📦 Setting up ChromaDB (Vector Storage)..."
pip3 install chromadb

# Create ChromaDB directory
mkdir -p chromadb
echo "✅ ChromaDB directory created"

# 5. Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip3 install redis psycopg2-binary chromadb sqlalchemy

# 6. Install additional requirements
pip3 install plotly streamlit pandas numpy scipy scikit-learn ollama msgpack-python lz4 python-dotenv

echo ""
echo "====================================================="
echo "✅ Hierarchical Memory System Setup Complete!"
echo ""
echo "Memory Layers:"
echo "  L1: Redis (6379)      - Fast cache, temporary data"
echo "  L2: ChromaDB (./chromadb) - Vector embeddings"
echo "  L3: SQLite (./hydracompress.db) - Ground truth"
echo "  L4: PostgreSQL (5432) - Persistent storage"
echo ""
echo "To verify all services:"
echo "  redis-cli ping          # Should return PONG"
echo "  psql -U hydra -d hydracompress  # Password: hydra123"
echo ""
echo "To start HydraCompress:"
echo "  python3 launch.py"
echo "====================================================="