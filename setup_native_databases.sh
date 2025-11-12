#!/bin/bash

echo "🔮 Setting up Native Database Services for HydraCompress"
echo "========================================================"
echo "This will install Redis and PostgreSQL natively (no Docker)"
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "Please run without sudo first. The script will ask for sudo when needed."
   exit 1
fi

echo "📦 Step 1: Installing Redis Server"
echo "-----------------------------------"
sudo apt update
sudo apt install -y redis-server redis-tools

# Configure Redis for HydraCompress
echo "⚙️  Configuring Redis..."
sudo tee -a /etc/redis/redis.conf > /dev/null << EOF

# HydraCompress Configuration
maxmemory 2gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
EOF

# Start and enable Redis
sudo systemctl enable redis-server
sudo systemctl restart redis-server

# Test Redis
redis-cli ping > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ Redis is running on port 6379"
else
    echo "❌ Redis failed to start - checking status..."
    sudo systemctl status redis-server --no-pager | head -10
fi

echo ""
echo "📦 Step 2: Installing PostgreSQL"
echo "---------------------------------"
sudo apt install -y postgresql postgresql-contrib postgresql-client

# Start and enable PostgreSQL
sudo systemctl enable postgresql
sudo systemctl restart postgresql

# Wait for PostgreSQL to start
sleep 3

echo "⚙️  Creating HydraCompress database..."
# Create database and user
sudo -u postgres psql << EOF
-- Drop if exists (for clean setup)
DROP DATABASE IF EXISTS hydracompress;
DROP USER IF EXISTS hydra;

-- Create database
CREATE DATABASE hydracompress;

-- Create user
CREATE USER hydra WITH PASSWORD 'hydra123';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE hydracompress TO hydra;
\q
EOF

# Configure PostgreSQL for password authentication
echo "⚙️  Configuring PostgreSQL authentication..."
PG_VERSION=$(sudo -u postgres psql -t -c "SELECT version();" | grep -oP '\d+(?=\.)')
PG_CONFIG="/etc/postgresql/$PG_VERSION/main/pg_hba.conf"

if [ -f "$PG_CONFIG" ]; then
    # Backup original config
    sudo cp $PG_CONFIG $PG_CONFIG.backup
    
    # Update authentication method for local connections
    sudo sed -i 's/local   all             all                                     peer/local   all             all                                     md5/' $PG_CONFIG
    sudo sed -i 's/local   all             postgres                                peer/local   all             postgres                                trust/' $PG_CONFIG
    
    # Restart PostgreSQL to apply changes
    sudo systemctl restart postgresql
    echo "✅ PostgreSQL authentication configured"
else
    echo "⚠️  Could not find PostgreSQL config file"
fi

# Test PostgreSQL connection
PGPASSWORD=hydra123 psql -U hydra -d hydracompress -h localhost -c "SELECT 1;" > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ PostgreSQL is running and database 'hydracompress' is accessible"
else
    echo "⚠️  PostgreSQL is running but connection test failed"
    echo "   You may need to manually configure /etc/postgresql/*/main/pg_hba.conf"
fi

echo ""
echo "📦 Step 3: Verifying Python packages"
echo "------------------------------------"
pip3 install redis psycopg2-binary chromadb --user

echo ""
echo "========================================================"
echo "🔍 Testing all connections..."
echo "========================================================"

python3 test_databases.py

echo ""
echo "========================================================"
echo "✅ Setup Complete!"
echo "========================================================"
echo ""
echo "Database Credentials:"
echo "---------------------"
echo "Redis:"
echo "  Host: localhost"
echo "  Port: 6379"
echo "  No password required"
echo ""
echo "PostgreSQL:"
echo "  Host: localhost"
echo "  Port: 5432"
echo "  Database: hydracompress"
echo "  Username: hydra"
echo "  Password: hydra123"
echo ""
echo "To start HydraCompress:"
echo "  python3 -m streamlit run standalone_app.py"
echo ""
echo "========================================================"