#!/bin/bash
# Install and configure Redis and PostgreSQL

echo "Installing Redis and PostgreSQL..."
sudo apt update
sudo apt install -y redis-server postgresql postgresql-contrib

echo "Starting services..."
sudo systemctl start redis-server
sudo systemctl enable redis-server
sudo systemctl start postgresql
sudo systemctl enable postgresql

echo "Configuring PostgreSQL..."
sudo -u postgres psql << EOF
CREATE DATABASE IF NOT EXISTS hydracompress;
CREATE USER IF NOT EXISTS hydra WITH PASSWORD 'hydra123';
GRANT ALL PRIVILEGES ON DATABASE hydracompress TO hydra;
\q
EOF

echo "Testing connections..."
redis-cli ping
PGPASSWORD=hydra123 psql -U hydra -d hydracompress -h localhost -c "SELECT 1;"

echo "Done! Services are running."

