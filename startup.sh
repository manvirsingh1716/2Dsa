#!/bin/bash
# Startup script for Manim Video Generator
# Runs both backend and frontend services

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     Manim Video Generator - Development Startup            ║"
echo "╚════════════════════════════════════════════════════════════╝"

# Configuration
BACKEND_DIR="./apps/api"
FRONTEND_DIR="./apps/web"
BACKEND_PORT=5000
FRONTEND_PORT=3000

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if we're in the right directory
if [ ! -d "$BACKEND_DIR" ] || [ ! -d "$FRONTEND_DIR" ]; then
    echo -e "${RED}❌ Error: Please run this script from the project root directory${NC}"
    exit 1
fi

# Check backend .env file
if [ ! -f "$BACKEND_DIR/.env" ]; then
    echo -e "${YELLOW}⚠️  Backend .env file not found${NC}"
    echo "Creating from example..."
    cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"
    echo -e "${YELLOW}Please edit $BACKEND_DIR/.env and add your GEMINI_API_KEY${NC}"
    echo "Then run this script again."
    exit 1
fi

# Check if GEMINI_API_KEY is set
if ! grep -q "GEMINI_API_KEY=" "$BACKEND_DIR/.env" || grep "GEMINI_API_KEY=your_gemini_api_key_here" "$BACKEND_DIR/.env" > /dev/null; then
    echo -e "${RED}❌ Error: GEMINI_API_KEY not properly configured in $BACKEND_DIR/.env${NC}"
    echo "Please edit the file and set your actual API key."
    exit 1
fi

echo -e "${GREEN}✓ Configuration checks passed${NC}\n"

# Install backend dependencies
if [ ! -d "$BACKEND_DIR/venv" ]; then
    echo -e "${YELLOW}Installing backend dependencies...${NC}"
    cd "$BACKEND_DIR"
    python3.11 -m venv venv
    source venv/bin/activate
    pip install -q -r requirements.txt
    deactivate
    cd - > /dev/null
    echo -e "${GREEN}✓ Backend dependencies installed${NC}\n"
else
    echo -e "${GREEN}✓ Backend venv found${NC}\n"
fi

# Install frontend dependencies
if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
    echo -e "${YELLOW}Installing frontend dependencies...${NC}"
    cd "$FRONTEND_DIR"
    pnpm install -q
    cd - > /dev/null
    echo -e "${GREEN}✓ Frontend dependencies installed${NC}\n"
else
    echo -e "${GREEN}✓ Frontend dependencies found${NC}\n"
fi

echo -e "${GREEN}════════════════════════════════════════════════════════════${NC}"
echo -e "Ready to start! Run these commands in separate terminals:\n"

echo -e "${YELLOW}Terminal 1 (Backend):${NC}"
echo "cd apps/api"
echo "source venv/bin/activate"
echo "python src/main.py"
echo ""

echo -e "${YELLOW}Terminal 2 (Frontend):${NC}"
echo "cd apps/web"
echo "pnpm dev"
echo ""

echo -e "${YELLOW}Then open:${NC} http://localhost:3000"
echo -e "${GREEN}════════════════════════════════════════════════════════════${NC}\n"

# Option to start services
read -p "Start services now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Starting backend...${NC}"
    cd "$BACKEND_DIR"
    source venv/bin/activate
    python src/main.py &
    BACKEND_PID=$!
    cd - > /dev/null
    
    sleep 3
    
    echo -e "${YELLOW}Starting frontend...${NC}"
    cd "$FRONTEND_DIR"
    pnpm dev &
    FRONTEND_PID=$!
    cd - > /dev/null
    
    echo -e "\n${GREEN}✓ Services started!${NC}"
    echo "Backend PID: $BACKEND_PID"
    echo "Frontend PID: $FRONTEND_PID"
    echo -e "\nPress Ctrl+C to stop both services\n"
    
    # Wait for user to stop
    wait
fi
