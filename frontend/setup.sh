#!/bin/bash
# MedMate Frontend Setup Script

set -e

echo "╔══════════════════════════════════════════════════════════╗"
echo "║     MedMate React Frontend - Automated Setup            ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed"
    echo ""
    echo "Please install Node.js first:"
    echo "  macOS: brew install node"
    echo "  Or download from: https://nodejs.org/"
    echo ""
    exit 1
fi

echo "✅ Node.js found: $(node --version)"
echo "✅ npm found: $(npm --version)"
echo ""

# Check if backend is running
if ! curl -s http://localhost:8000/ping > /dev/null 2>&1; then
    echo "⚠️  Backend API is not running"
    echo ""
    echo "Please start the backend first:"
    echo "  cd /Users/sreejit/Documents/medmate"
    echo "  python3 -m uvicorn project:app --reload --port 8000"
    echo ""
    echo "Press Enter to continue anyway, or Ctrl+C to exit..."
    read
else
    echo "✅ Backend API is running"
    echo ""
fi

# Navigate to frontend directory
cd "$(dirname "$0")"

# Install dependencies
echo "📦 Installing dependencies..."
echo "   This may take a few minutes..."
echo ""
npm install

echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║              ✅ Setup Complete!                          ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 To start the development server:"
echo "   npm run dev"
echo ""
echo "📖 Then open: http://localhost:5173"
echo ""
echo "🔐 Demo Accounts:"
echo "   Caregiver: demo@medmate.com / demo123456"
echo "   Patient: bob.patient@medmate.com / patient123"
echo ""
echo "📚 For more info, see SETUP_GUIDE.md"
echo ""
