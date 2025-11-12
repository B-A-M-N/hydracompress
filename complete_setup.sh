#!/bin/bash

echo "🔮 Complete HydraCompress Setup..."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install all requirements
echo "Installing all packages..."
pip install streamlit pandas numpy scipy scikit-learn
pip install plotly streamlit-ace
pip install redis psycopg2-binary sqlalchemy
pip install ollama chromadb
pip install fastapi uvicorn pydantic pydantic-settings aiofiles
pip install python-dotenv tqdm structlog msgpack-python lz4
pip install chardet requests

# Fix permissions
chmod -R 755 .

# Start Redis
if ! pgrep -x "redis-server" > /dev/null; then
    echo "Starting Redis..."
    redis-server --daemonize yes
fi

echo "✅ Setup complete!"
echo ""
echo "To run HydraCompress:"
echo "  source venv/bin/activate"
echo "  python3 -m streamlit run standalone_app.py"
echo ""
echo "Or run directly:"
echo "  venv/bin/python -m streamlit run standalone_app.py"