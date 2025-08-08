#!/bin/bash

# PDF Summarization API Deployment Script

set -e  # Exit on any error

echo "=== PDF Summarization API Deployment ==="

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "Error: app.py not found. Please run this script from the project root directory."
    exit 1
fi

echo "Setting up environment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Set up logging
echo "Setting up logging..."
python3 setup_logging.py

# Create necessary directories
echo "Creating directories..."
mkdir -p uploads summaries summaries/archivedData logs

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found. Please create one with your configuration."
    echo "You can copy .env.example to .env and modify it with your settings."
fi

echo ""
echo "=== Deployment Complete ==="
echo ""
echo "To start the API server, run:"
echo "  source venv/bin/activate"
echo "  python3 app.py"
echo ""
echo "To process summaries, run:"
echo "  source venv/bin/activate"
echo "  python3 process_summaries.py"
echo ""
echo "API will be available at http://localhost:5001"