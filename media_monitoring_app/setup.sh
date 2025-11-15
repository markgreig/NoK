#!/bin/bash

# Media Monitoring Application - Setup Script
# This script sets up the application environment

set -e

echo "========================================="
echo "Media Monitoring Application Setup"
echo "========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Download NLTK data
echo ""
echo "Downloading NLTK data..."
python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('brown', quiet=True)"

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p static/uploads
mkdir -p static/reports
mkdir -p data

# Set permissions
echo ""
echo "Setting permissions..."
chmod -R 755 static/

echo ""
echo "========================================="
echo "Setup completed successfully!"
echo "========================================="
echo ""
echo "To start the application:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Run the application: python app.py"
echo "3. Open browser: http://localhost:5000"
echo ""
echo "Sample data is available at: data/sample_articles.csv"
echo ""
