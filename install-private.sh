#!/bin/bash

# JesterGPT Private Installation Script
# This script sets up JesterGPT with privacy-first configurations

echo "🔒 JesterGPT Private Installation"
echo "=================================="
echo "This script will install JesterGPT with privacy-first configurations."
echo ""

# Check for Python
if command -v python3 &>/dev/null; then
    PYTHON="python3"
elif command -v python &>/dev/null; then
    PYTHON="python"
else
    echo "❌ Error: Python is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PY_VERSION=$($PYTHON -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PY_VERSION_MAJOR=$(echo $PY_VERSION | cut -d. -f1)
PY_VERSION_MINOR=$(echo $PY_VERSION | cut -d. -f2)

if [ "$PY_VERSION_MAJOR" -lt 3 ] || ([ "$PY_VERSION_MAJOR" -eq 3 ] && [ "$PY_VERSION_MINOR" -lt 8 ]); then
    echo "❌ Error: Python 3.8 or higher is required. Found Python $PY_VERSION"
    exit 1
fi

echo "✅ Found Python $PY_VERSION"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
$PYTHON -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to create virtual environment."
    exit 1
fi

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to activate virtual environment."
    exit 1
fi

echo "✅ Virtual environment created and activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to install dependencies."
    exit 1
fi

echo "✅ Dependencies installed"

# Create .env file with privacy-first configuration
echo ""
echo "Creating .env file with privacy-first configuration..."
cat > .env << EOL
# JesterGPT Environment Configuration
# This file was created by the private installation script

# API Keys (only needed if you disable local-only mode)
OPENAI_API_KEY=
DEEPSEEK_API_KEY=

# Privacy Settings
LOCAL_ONLY_MODE=true
ENCRYPT_DATA=true
ANONYMIZE_INPUT=true
DATA_RETENTION_DAYS=7
EOL

echo "✅ Privacy-first configuration created"

# Create data directory with secure permissions
echo ""
echo "Creating secure data directory..."
mkdir -p .jestergpt_data
chmod 700 .jestergpt_data

echo "✅ Secure data directory created"

# Download NLTK data
echo ""
echo "Downloading NLTK data..."
$PYTHON -c "
import nltk
try:
    nltk.download('punkt', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    nltk.download('maxent_ne_chunker', quiet=True)
    nltk.download('words', quiet=True)
    print('✅ NLTK resources downloaded successfully')
except Exception as e:
    print(f'❌ Error downloading NLTK resources: {e}')
"

# Final instructions
echo ""
echo "🎉 JesterGPT Private Installation Complete!"
echo "==========================================="
echo ""
echo "To start JesterGPT:"
echo "1. Activate the virtual environment (if not already activated):"
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "   source venv/Scripts/activate"
else
    echo "   source venv/bin/activate"
fi
echo "2. Run the application:"
echo "   streamlit run app.py"
echo ""
echo "JesterGPT will start in Local-Only Mode by default."
echo "This means all processing happens on your local machine,"
echo "and no data is sent to external APIs."
echo ""
echo "To enable API connectivity (if needed):"
echo "1. Edit the .env file and add your API keys"
echo "2. Disable Local-Only Mode in the JesterGPT sidebar"
echo ""
echo "Enjoy your private JesterGPT experience!"
echo "" 