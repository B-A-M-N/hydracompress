#!/bin/bash

echo "Installing Redis..."
apt update
apt install -y redis-server

echo "Starting Redis..."
systemctl start redis-server
systemctl enable redis-server

echo "Installing PostgreSQL..."
apt install -y postgresql postgresql-contrib

echo "Starting PostgreSQL..."
systemctl start postgresql
systemctl enable postgresql

echo "Setting up database..."
sudo -u postgres psql << EOF
CREATE DATABASE hydracompress;
CREATE USER hydra WITH PASSWORD 'hydra123';
GRANT ALL PRIVILEGES ON DATABASE hydracompress TO hydra;
ALTER DATABASE hydracompress OWNER TO hydra;
\q
EOF

echo "Configuring PostgreSQL authentication..."
PG_VERSION=$(ls /etc/postgresql/)
echo "host    all             hydra           127.0.0.1/32            md5" >> /etc/postgresql/$PG_VERSION/main/pg_hba.conf
systemctl restart postgresql

echo "Testing connections..."
redis-cli ping
PGPASSWORD=hydra123 psql -U hydra -d hydracompress -h 127.0.0.1 -c "SELECT 1;"

echo "DONE! Both services should be running now."