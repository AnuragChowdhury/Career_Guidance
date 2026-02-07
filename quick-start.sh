#!/bin/bash

# Stranger Things Career Coach - Quick Start Script
# This script sets up and runs both backend and frontend

echo "🔮 STRANGER THINGS CAREER COACH - QUICK START"
echo "=============================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python
echo -e "${YELLOW}Checking Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 not found. Please install Python 3.8+${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python found: $(python3 --version)${NC}"

# Check Node
echo -e "${YELLOW}Checking Node.js...${NC}"
if ! command -v node &> /dev/null; then
    echo -e "${RED}✗ Node.js not found. Please install Node.js 16+${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Node.js found: $(node --version)${NC}"

# Setup Backend
echo ""
echo -e "${YELLOW}Setting up Backend...${NC}"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -q -r requirements.txt

echo "Creating .env file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${YELLOW}⚠ Edit .env file with your database credentials${NC}"
fi

echo -e "${GREEN}✓ Backend setup complete${NC}"

# Setup Frontend
echo ""
echo -e "${YELLOW}Setting up Frontend...${NC}"
if [ ! -d "frontend/node_modules" ]; then
    mkdir -p frontend
    cp StrangerThingsCareerCoach.jsx frontend/App.jsx
    cp StrangerThingsCareerCoach.css frontend/App.css
    cp package.json frontend/
    
    cd frontend
    npm install -q
    cd ..
    echo -e "${GREEN}✓ Frontend setup complete${NC}"
else
    echo -e "${GREEN}✓ Frontend already set up${NC}"
fi

# Print startup instructions
echo ""
echo -e "${GREEN}=============================================="
echo "🎮 READY TO START!"
echo "============================================="${NC}
echo ""
echo -e "${YELLOW}To start the backend:${NC}"
echo "  source venv/bin/activate"
echo "  python3 app.py"
echo ""
echo -e "${YELLOW}To start the frontend (new terminal):${NC}"
echo "  cd frontend"
echo "  npm start"
echo ""
echo -e "${YELLOW}Then open in browser:${NC}"
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:5000"
echo ""
echo -e "${YELLOW}Default test user:${NC}"
echo "  Email: student@christ.edu"
echo "  Password: Test123"
echo ""
