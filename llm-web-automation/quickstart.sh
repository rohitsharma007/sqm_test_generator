#!/bin/bash
# Quick Start Script for LLM Web Automation

echo "=========================================="
echo "LLM Web Automation - Quick Start"
echo "=========================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "✓ Python 3 found"

# Check pip
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed"
    exit 1
fi

echo "✓ pip3 found"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "✓ Setup complete!"
echo ""
echo "=========================================="
echo "Example Commands:"
echo "=========================================="
echo ""
echo "1. Generate from prompt:"
echo "   python main.py --prompt \"open Google and search for Coforge\""
echo ""
echo "2. Record live actions:"
echo "   python main.py --mode record --url \"https://www.google.com\""
echo ""
echo "3. Generate from example:"
echo "   python main.py --mode generate --session examples/google_search.json"
echo ""
echo "=========================================="
echo "For more information, see:"
echo "  - README.md"
echo "  - USAGE_GUIDE.md"
echo "=========================================="
