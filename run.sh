#!/bin/bash

# People Search & Location Intelligence System - Setup Script

echo "People Search & Location Intelligence System"
echo "=============================================="

# Check if Python 3 is installed
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3.8 or higher is required but not found."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Python 3.8 or higher is required. Current version: $python_version"
    exit 1
fi

echo "Python $python_version detected"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
# shellcheck disable=SC1091
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
if ! pip install -r requirements.txt; then
    echo "Failed to install dependencies"
    exit 1
fi

echo "Dependencies installed successfully"

# Initialize database
echo "Initializing database..."
python3 - <<'PY'
from app import init_db
init_db()
print('Database initialized successfully')
PY

echo "Starting the application..."
echo "The application will be available at: http://localhost:8000"
echo "For public access, the URL will be provided after port exposure"
echo "Press Ctrl+C to stop the server"
echo ""

# Start the application
python3 app.py
