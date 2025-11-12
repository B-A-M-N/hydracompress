#!/bin/bash

# HydraRAG Production Deployment Script
# Deploys the complete HydraRAG system with all dependencies

set -e

echo "🚀 HydraRAG Production Deployment"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
POSTGRES_DB="hydracompress"
POSTGRES_USER="hydracompress_user"
REDIS_PORT=6379
OLLAMA_PORT=11434

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to print status
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Check system requirements
echo ""
echo "📋 Checking System Requirements..."
echo "-----------------------------------"

# Check Python
if command_exists python3; then
    python_version=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
    print_status "Python 3 installed (version $python_version)"
else
    print_error "Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Check PostgreSQL
if command_exists psql; then
    print_status "PostgreSQL installed"
else
    print_warning "PostgreSQL not found. Installing..."
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update
        sudo apt-get install -y postgresql postgresql-contrib
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install postgresql
        brew services start postgresql
    fi
fi

# Check Redis
if command_exists redis-cli; then
    print_status "Redis installed"
else
    print_warning "Redis not found. Installing..."
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get install -y redis-server
        sudo systemctl start redis-server
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install redis
        brew services start redis
    fi
fi

# Check Ollama
if command_exists ollama; then
    print_status "Ollama installed"
else
    print_warning "Ollama not found. Installing..."
    curl -fsSL https://ollama.ai/install.sh | sh
fi

# Install Python dependencies
echo ""
echo "📦 Installing Python Dependencies..."
echo "------------------------------------"

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements
print_status "Installing Python packages..."
pip install --upgrade pip
pip install \
    asyncpg \
    redis \
    chromadb \
    numpy \
    requests \
    psycopg2-binary \
    python-dotenv

# Setup PostgreSQL
echo ""
echo "🗄️ Setting up PostgreSQL..."
echo "---------------------------"

# Create database and user
print_status "Creating database and user..."
sudo -u postgres psql <<EOF
-- Create user if not exists
DO \$\$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_user WHERE usename = '${POSTGRES_USER}') THEN
        CREATE USER ${POSTGRES_USER} WITH PASSWORD 'secure_password_here';
    END IF;
END
\$\$;

-- Create database if not exists
SELECT 'CREATE DATABASE ${POSTGRES_DB}' 
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${POSTGRES_DB}')\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE ${POSTGRES_DB} TO ${POSTGRES_USER};
EOF

# Run setup SQL
print_status "Setting up BM25 search tables..."
PGPASSWORD=secure_password_here psql -h localhost -U ${POSTGRES_USER} -d ${POSTGRES_DB} < setup/setup_postgres_bm25.sql

# Setup Ollama models
echo ""
echo "🤖 Setting up Ollama Models..."
echo "------------------------------"

# Start Ollama if not running
if ! pgrep -x "ollama" > /dev/null; then
    print_status "Starting Ollama service..."
    ollama serve > /dev/null 2>&1 &
    sleep 3
fi

# Pull required models
print_status "Pulling embedding model..."
ollama pull nomic-embed-text

print_status "Pulling reranking model (small for speed)..."
ollama pull tinyllama

# Verify Redis
echo ""
echo "🔄 Verifying Redis..."
echo "---------------------"

if redis-cli ping > /dev/null 2>&1; then
    print_status "Redis is running on port ${REDIS_PORT}"
else
    print_warning "Starting Redis..."
    redis-server --daemonize yes
fi

# Create configuration file
echo ""
echo "⚙️ Creating Configuration..."
echo "---------------------------"

cat > .env <<EOF
# HydraRAG Configuration
POSTGRES_HOST=localhost
POSTGRES_DB=${POSTGRES_DB}
POSTGRES_USER=${POSTGRES_USER}
POSTGRES_PASSWORD=secure_password_here

REDIS_HOST=localhost
REDIS_PORT=${REDIS_PORT}

OLLAMA_URL=http://localhost:${OLLAMA_PORT}
EMBEDDING_MODEL=nomic-embed-text
RERANKING_MODEL=tinyllama

# Performance settings
BM25_WEIGHT=0.3
SEMANTIC_WEIGHT=0.7
TARGET_LATENCY_MS=125
CACHE_ENABLED=true
EOF

print_status "Configuration saved to .env"

# Create systemd service (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo ""
    echo "🔧 Creating SystemD Service..."
    echo "-----------------------------"
    
    sudo tee /etc/systemd/system/hydra-rag.service > /dev/null <<EOF
[Unit]
Description=HydraRAG Retrieval Service
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment="PATH=$(pwd)/venv/bin:/usr/local/bin:/usr/bin:/bin"
ExecStart=$(pwd)/venv/bin/python hydra_rag_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    print_status "SystemD service created"
fi

# Create simple API server
echo ""
echo "📝 Creating API Server..."
echo "------------------------"

cat > hydra_rag_server.py <<'EOF'
#!/usr/bin/env python3
"""
HydraRAG API Server
Production-ready retrieval service
"""

import asyncio
import json
from aiohttp import web
import os
from dotenv import load_dotenv
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from hydra_rag import HydraRAG, HydraRAGConfig

# Load configuration
load_dotenv()

# Initialize HydraRAG
config = HydraRAGConfig(
    postgres_host=os.getenv('POSTGRES_HOST', 'localhost'),
    postgres_db=os.getenv('POSTGRES_DB', 'hydracompress'),
    postgres_user=os.getenv('POSTGRES_USER', 'hydracompress_user'),
    postgres_password=os.getenv('POSTGRES_PASSWORD', 'secure_password_here'),
    bm25_weight=float(os.getenv('BM25_WEIGHT', '0.3')),
    semantic_weight=float(os.getenv('SEMANTIC_WEIGHT', '0.7')),
    target_latency_ms=float(os.getenv('TARGET_LATENCY_MS', '125')),
    enable_cache=os.getenv('CACHE_ENABLED', 'true').lower() == 'true'
)

hydra = None

async def init_hydra():
    global hydra
    hydra = HydraRAG(config)
    await hydra.initialize()
    print("✅ HydraRAG initialized")

async def search(request):
    """Search endpoint"""
    data = await request.json()
    query = data.get('query', '')
    top_k = data.get('top_k', 10)
    
    if not query:
        return web.json_response({'error': 'Query required'}, status=400)
    
    results, metrics = await hydra.retrieve(query, top_k)
    
    return web.json_response({
        'query': query,
        'results': [
            {
                'content': r.content,
                'compressed': r.compressed,
                'score': r.score,
                'source': r.source,
                'metadata': r.metadata
            }
            for r in results
        ],
        'metrics': metrics
    })

async def index(request):
    """Index documents endpoint"""
    data = await request.json()
    documents = data.get('documents', [])
    
    if not documents:
        return web.json_response({'error': 'Documents required'}, status=400)
    
    stats = await hydra.index_codebase(documents)
    
    return web.json_response(stats)

async def health(request):
    """Health check endpoint"""
    return web.json_response({'status': 'healthy', 'service': 'HydraRAG'})

async def stats(request):
    """Statistics endpoint"""
    stats = await hydra.get_stats()
    return web.json_response(stats)

app = web.Application()
app.router.add_post('/search', search)
app.router.add_post('/index', index)
app.router.add_get('/health', health)
app.router.add_get('/stats', stats)

if __name__ == '__main__':
    asyncio.run(init_hydra())
    web.run_app(app, host='0.0.0.0', port=8080)
EOF

print_status "API server created"

# Run tests
echo ""
echo "🧪 Running Tests..."
echo "------------------"

print_status "Testing HydraRAG system..."
python3 hydra_rag.py > /dev/null 2>&1 && print_status "HydraRAG test passed" || print_warning "HydraRAG test failed (check dependencies)"

print_status "Running benchmark..."
python3 benchmarks/quick_rag_vs_hydra.py | tail -n 10

# Final instructions
echo ""
echo "======================================"
echo "✅ HydraRAG Deployment Complete!"
echo "======================================"
echo ""
echo "📊 Performance Targets:"
echo "   • Retrieval Accuracy: 85-90%"
echo "   • Latency: <125ms P95"
echo "   • Memory: <500MB"
echo "   • Cache Hit Rate: 70%+"
echo ""
echo "🚀 To start the service:"
echo "   Development:  python hydra_rag_server.py"
echo "   Production:   systemctl start hydra-rag"
echo ""
echo "📡 API Endpoints:"
echo "   POST http://localhost:8080/search"
echo "   POST http://localhost:8080/index"
echo "   GET  http://localhost:8080/health"
echo "   GET  http://localhost:8080/stats"
echo ""
echo "💡 Next Steps:"
echo "   1. Update .env with your PostgreSQL password"
echo "   2. Index your codebase using the /index endpoint"
echo "   3. Monitor performance with /stats"
echo "   4. Scale horizontally by adding more workers"
echo ""
echo "📚 Documentation: See HYBRID_RETRIEVAL_ROADMAP.md"