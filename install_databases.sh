#!/bin/bash

echo "🔮 Installing HydraCompress Hierarchical Memory System"
echo "======================================================"
echo "This script will install:"
echo "  L1: Redis (Fast cache)"
echo "  L2: ChromaDB (Vector embeddings)" 
echo "  L3: SQLite (Ground truth)"
echo "  L4: PostgreSQL (Persistent storage)"
echo "======================================================"
echo ""

# Function to check if running with sudo
check_sudo() {
    if [ "$EUID" -ne 0 ]; then 
        echo "❌ This script needs sudo privileges to install system packages"
        echo "Please run: sudo ./install_databases.sh"
        exit 1
    fi
}

# Check for sudo
check_sudo

echo "📦 Updating package lists..."
apt-get update

# 1. Install Redis
echo ""
echo "📦 Installing Redis..."
apt-get install -y redis-server redis-tools

# Configure Redis for optimal performance
echo "⚙️ Configuring Redis..."
cat > /etc/redis/redis.conf.local << EOF
# HydraCompress Redis Configuration
maxmemory 2gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
EOF

# Start Redis
systemctl enable redis-server
systemctl start redis-server

# Test Redis
redis-cli ping > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ Redis is running on port 6379"
else
    echo "❌ Redis failed to start"
fi

# 2. Install PostgreSQL
echo ""
echo "📦 Installing PostgreSQL..."
apt-get install -y postgresql postgresql-contrib postgresql-client

# Start PostgreSQL
systemctl enable postgresql
systemctl start postgresql

# Create database and user for HydraCompress
echo "⚙️ Configuring PostgreSQL..."
sudo -u postgres psql << EOF
-- Create database
CREATE DATABASE hydracompress;

-- Create user
CREATE USER hydra WITH PASSWORD 'hydra123';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE hydracompress TO hydra;

-- Create schema
\c hydracompress

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO hydra;
EOF

# Test PostgreSQL
PGPASSWORD=hydra123 psql -U hydra -d hydracompress -h localhost -c "SELECT 1;" > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ PostgreSQL is running on port 5432"
else
    echo "⚠️ PostgreSQL is running but may need additional configuration"
    echo "   You may need to edit /etc/postgresql/*/main/pg_hba.conf"
    echo "   Change 'local all all peer' to 'local all all md5'"
    echo "   Then restart: sudo systemctl restart postgresql"
fi

# 3. SQLite (built-in to Python)
echo ""
echo "📦 Installing SQLite..."
apt-get install -y sqlite3
echo "✅ SQLite installed (built-in to Python)"

# 4. ChromaDB (Python package)
echo ""
echo "📦 Installing ChromaDB..."
pip3 install chromadb

# Create ChromaDB directory
mkdir -p /opt/hydracompress/chromadb
chmod 777 /opt/hydracompress/chromadb
echo "✅ ChromaDB directory created at /opt/hydracompress/chromadb"

# 5. Install Python database drivers
echo ""
echo "📦 Installing Python database drivers..."
pip3 install redis psycopg2-binary

# 6. Create systemd service for auto-start
echo "⚙️ Creating systemd service..."
cat > /etc/systemd/system/hydracompress-db.service << EOF
[Unit]
Description=HydraCompress Database Services
After=network.target

[Service]
Type=oneshot
ExecStart=/bin/true
RemainAfterExit=yes
StandardOutput=journal

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable hydracompress-db.service

# 7. Verify all services
echo ""
echo "======================================================"
echo "🔍 Verifying all services..."
echo "======================================================"

# Check Redis
redis-cli ping > /dev/null 2>&1
if [ $? -eq 0 ]; then
    REDIS_STATUS="✅ Redis: Running on localhost:6379"
else
    REDIS_STATUS="❌ Redis: Not running"
fi

# Check PostgreSQL
systemctl is-active postgresql > /dev/null 2>&1
if [ $? -eq 0 ]; then
    POSTGRES_STATUS="✅ PostgreSQL: Running on localhost:5432"
else
    POSTGRES_STATUS="❌ PostgreSQL: Not running"
fi

# Check SQLite
which sqlite3 > /dev/null 2>&1
if [ $? -eq 0 ]; then
    SQLITE_STATUS="✅ SQLite: Installed"
else
    SQLITE_STATUS="❌ SQLite: Not installed"
fi

# Check ChromaDB directory
if [ -d "/opt/hydracompress/chromadb" ]; then
    CHROMA_STATUS="✅ ChromaDB: Directory ready"
else
    CHROMA_STATUS="❌ ChromaDB: Directory not found"
fi

echo "$REDIS_STATUS"
echo "$POSTGRES_STATUS"
echo "$SQLITE_STATUS"
echo "$CHROMA_STATUS"

echo ""
echo "======================================================"
echo "📝 Configuration Details:"
echo "======================================================"
echo "Redis:"
echo "  Host: localhost"
echo "  Port: 6379"
echo ""
echo "PostgreSQL:"
echo "  Host: localhost"
echo "  Port: 5432"
echo "  Database: hydracompress"
echo "  Username: hydra"
echo "  Password: hydra123"
echo ""
echo "SQLite:"
echo "  Path: ./hydracompress.db (auto-created)"
echo ""
echo "ChromaDB:"
echo "  Path: /opt/hydracompress/chromadb"
echo ""
echo "======================================================"
echo "✅ Installation complete!"
echo ""
echo "To test the installation, run:"
echo "  python3 test_databases.py"
echo ""
echo "To start HydraCompress:"
echo "  python3 -m streamlit run standalone_app.py"
echo "======================================================"