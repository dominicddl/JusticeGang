#!/bin/bash

# Justice Gang Compliance Agents - Python Backend Setup Script

echo "🚀 Setting up Justice Gang Compliance Agents Python Backend..."

# Check if Python 3.8+ is available
python_version=$(python3 --version 2>&1 | grep -o 'Python [0-9]\+\.[0-9]\+' | grep -o '[0-9]\+\.[0-9]\+')
if [[ -z "$python_version" ]]; then
    echo "❌ Python 3.8+ is required but not found"
    exit 1
fi

echo "✅ Found Python $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Copy environment template
if [ ! -f ".env" ]; then
    echo "📋 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your API keys and configuration"
fi

# Make scripts executable
chmod +x run.py setup.sh

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys:"
echo "   - OPENAI_API_KEY"
echo "   - SUPABASE_URL"
echo "   - SUPABASE_SERVICE_ROLE_KEY"
echo ""
echo "2. Run the server:"
echo "   ./run.py"
echo "   or"
echo "   python run.py"
echo ""
echo "3. Access the API:"
echo "   - Health check: http://localhost:8000/api/health"
echo "   - API docs: http://localhost:8000/docs"
echo "   - Compliance API: http://localhost:8000/api/compliance"
echo ""

# Check if .env has been configured
if grep -q "your_.*_here" .env 2>/dev/null; then
    echo "⚠️  Remember to configure your .env file before running the server!"
fi
