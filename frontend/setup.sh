#!/bin/bash

# Frontend Setup Script
# Initializes and starts the React chatbot frontend

set -e

echo "🚀 Healthcare Chatbot Frontend Setup"
echo "===================================="

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Please install Node.js 16+"
    exit 1
fi

echo "✅ Node.js $(node --version)"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
npm install

# Create .env if not exists
if [ ! -f .env.local ]; then
    echo ""
    echo "📝 Creating .env.local with defaults..."
    cp .env.example .env.local
    echo "✅ Config created at .env.local"
    echo ""
    echo "Update .env.local if your backend is running on a different URL"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Start development server:"
echo "  npm run dev"
echo ""
echo "Build for production:"
echo "  npm run build"
echo ""
echo "Frontend will open at http://localhost:3000"
echo "Make sure backend is running at http://localhost:8000"
