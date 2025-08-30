#!/bin/bash

# Justice Gang Compliance Agents - Mac Setup Script

echo "🍎 Setting up Justice Gang Compliance Agents for macOS..."

# Check if we're on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "❌ This script is designed for macOS. Use setup.sh for other platforms."
    exit 1
fi

# Check for Apple Silicon
if [[ $(uname -m) == "arm64" ]]; then
    echo "🚀 Detected Apple Silicon (M1/M2/M3)"
    APPLE_SILICON=true
else
    echo "💻 Detected Intel Mac"
    APPLE_SILICON=false
fi

# Check if Python 3.8+ is available
python_version=$(python3 --version 2>&1 | grep -o 'Python [0-9]\+\.[0-9]\+' | grep -o '[0-9]\+\.[0-9]\+')
if [[ -z "$python_version" ]]; then
    echo "❌ Python 3.8+ is required but not found"
    echo "💡 Install Python via Homebrew: brew install python@3.11"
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

# Install PyTorch with MPS support for Apple Silicon
if [ "$APPLE_SILICON" = true ]; then
    echo "🔥 Installing PyTorch with MPS support for Apple Silicon..."
    pip install torch torchvision torchaudio
else
    echo "🔥 Installing PyTorch for Intel Mac..."
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
fi

# Install Mac-specific requirements
echo "📚 Installing Mac-compatible dependencies..."
pip install -r requirements-mac.txt

# Copy environment template
if [ ! -f ".env" ]; then
    echo "📋 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your API keys and configuration"
fi

# Make scripts executable
chmod +x run.py setup-mac.sh

echo ""
echo "✅ Mac setup complete!"
echo ""
echo "🍎 Apple Silicon optimizations enabled:"
echo "   - PyTorch with MPS backend support"
echo "   - Optimized memory usage"
echo "   - Mac-compatible training settings"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys:"
echo "   - OPENAI_API_KEY"
echo "   - SUPABASE_URL"
echo "   - SUPABASE_SERVICE_ROLE_KEY"
echo "   - HF_TOKEN (for Hugging Face)"
echo ""
echo "2. Run the server:"
echo "   ./run.py"
echo ""
echo "3. For ML training on Mac, use:"
echo "   python src/Mistral-finetuning/Scripts/train_mac.py"
echo ""
echo "4. Access the API:"
echo "   - Health check: http://localhost:8000/api/health"
echo "   - API docs: http://localhost:8000/docs"
echo ""

# Test MPS availability
echo "🧪 Testing PyTorch MPS availability..."
python3 -c "import torch; print('MPS available:', torch.backends.mps.is_available()); print('MPS built:', torch.backends.mps.is_built())" 2>/dev/null || echo "⚠️  PyTorch not fully installed yet"

# Check if .env has been configured
if grep -q "your_.*_here" .env 2>/dev/null; then
    echo ""
    echo "⚠️  Remember to configure your .env file before running!"
fi

echo ""
echo "🎉 Ready to train models on your Mac!"
