#!/bin/bash

echo "================================================"
echo "VAKYAM AI - Setup Script for Linux/Mac"
echo "================================================"

# Check Python installation
echo ""
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from your package manager"
    exit 1
fi

python3 --version

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to create virtual environment"
    exit 1
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install compatible numpy first
echo ""
echo "Installing compatible numpy first..."
pip install "numpy<2.0.0"

# Install requirements
echo ""
echo "Installing requirements..."
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p logs
mkdir -p .cache/huggingface
mkdir -p static/uploads
mkdir -p monitoring

# Make scripts executable
chmod +x start.py
chmod +x test_basic.py
chmod +x monitor.py
chmod +x deploy.py

echo ""
echo "Setup completed successfully!"
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run: python start.py"
echo ""
echo "For Rasa functionality, also run:"
echo "  1. rasa run --enable-api --cors '*'"
echo "  2. rasa run actions"
echo ""