#!/bin/bash
# =============================================================================
# BongoSruti Development Script
# Runs both backend (FastAPI) and frontend (React) in development mode
# =============================================================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Create logs directory
mkdir -p logs

# Log file with timestamp
LOG_FILE="logs/dev_$(date +%Y%m%d_%H%M%S).log"

echo -e "${BLUE}=================================================${NC}"
echo -e "${BLUE}     BongoSruti Development Server${NC}"
echo -e "${BLUE}=================================================${NC}"
echo ""
echo -e "${YELLOW}Logs will be saved to: ${LOG_FILE}${NC}"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down servers...${NC}"
    
    # Kill background processes
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        echo -e "${GREEN}Backend server stopped${NC}"
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        echo -e "${GREEN}Frontend server stopped${NC}"
    fi
    
    # Kill any remaining child processes
    pkill -P $$ 2>/dev/null || true
    
    echo -e "${GREEN}All servers stopped. Goodbye!${NC}"
    exit 0
}

# Set trap to cleanup on Ctrl+C or script exit
trap cleanup SIGINT SIGTERM EXIT

# Check if virtual environment exists
if [ ! -d "env" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv env
    echo -e "${GREEN}Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source env/bin/activate

# Check if backend dependencies are installed
if ! pip show fastapi &>/dev/null; then
    echo -e "${YELLOW}Installing backend dependencies...${NC}"
    pip install -r backend/requirements.txt
    echo -e "${GREEN}Backend dependencies installed${NC}"
fi

# Check if frontend node_modules exists
if [ ! -d "frontend/node_modules" ]; then
    echo -e "${YELLOW}Installing frontend dependencies...${NC}"
    cd frontend
    npm install
    cd ..
    echo -e "${GREEN}Frontend dependencies installed${NC}"
fi

echo ""
echo -e "${GREEN}Starting servers...${NC}"
echo ""

# Start backend server
echo -e "${BLUE}[Backend] Starting FastAPI server on http://localhost:8000${NC}"
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 2>&1 | tee -a "../$LOG_FILE" &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 2

# Start frontend server
echo -e "${BLUE}[Frontend] Starting React dev server on http://localhost:3000${NC}"
cd frontend
BROWSER=none npm start 2>&1 | tee -a "../$LOG_FILE" &
FRONTEND_PID=$!
cd ..

echo ""
echo -e "${GREEN}=================================================${NC}"
echo -e "${GREEN}     Servers are running!${NC}"
echo -e "${GREEN}=================================================${NC}"
echo ""
echo -e "  ${BLUE}Frontend:${NC} http://localhost:3000"
echo -e "  ${BLUE}Backend API:${NC} http://localhost:8000"
echo -e "  ${BLUE}API Docs:${NC} http://localhost:8000/docs"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all servers${NC}"
echo ""

# Wait for both processes
wait
