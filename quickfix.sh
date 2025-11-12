#!/bin/bash

echo "🔮 Quick Fix for HydraCompress..."

# Install missing packages
echo "Installing missing packages..."
pip3 install plotly pydantic pydantic-settings msgpack-python

# Fix Python path
export PYTHONPATH="/home/joker/hydracompress:$PYTHONPATH"

# Start Redis if needed
if ! pgrep -x "redis-server" > /dev/null; then
    echo "Starting Redis..."
    redis-server --daemonize yes
fi

# Run the app
echo "Starting HydraCompress..."
cd /home/joker/hydracompress
python3 -m streamlit run app.py --server.headless true