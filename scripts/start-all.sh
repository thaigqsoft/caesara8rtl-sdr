#!/bin/bash
#
# RTL-SDR Advanced - Start All Services
# พัฒนาโดย แพรวา (Praewa) - AI Assistant
#

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT/backend"
VENV_DIR="$BACKEND_DIR/venv"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║        🛰️ RTL-SDR Advanced - Start All Services       ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}⚠${NC} Creating virtual environment..."
    cd "$BACKEND_DIR"
    python3 -m venv venv
    source "$VENV_DIR/bin/activate"
    pip install flask flask-cors flask-socketio numpy scipy requests
    deactivate
    echo -e "${GREEN}✓${NC} Virtual environment created"
fi

# Start backend server
echo -e "${BLUE}🚀 Starting backend server...${NC}"
cd "$BACKEND_DIR"
source "$VENV_DIR/bin/activate"

# Check if already running
if [ -f "$PROJECT_ROOT/server.pid" ]; then
    PID=$(cat "$PROJECT_ROOT/server.pid")
    if ps -p $PID > /dev/null 2>&1; then
        echo -e "${YELLOW}⚠${NC} Server already running (PID: $PID)"
        echo -e "Use ${GREEN}./scripts/stop.sh${NC} to stop first"
        exit 1
    fi
fi

# Start server
python3 app.py --port 8080 > "$PROJECT_ROOT/server.log" 2>&1 &
SERVER_PID=$!
echo $SERVER_PID > "$PROJECT_ROOT/server.pid"

sleep 3

if ps -p $SERVER_PID > /dev/null 2>&1; then
    echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║           ✅ All Services Started Successfully!        ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${CYAN}📊 Access URLs:${NC}"
    echo -e "   Dashboard:  ${BLUE}http://localhost:8080/${NC}"
    echo -e "   ADS-B:      ${BLUE}http://localhost:8080/ads-b${NC}"
    echo -e "   NOAA:       ${BLUE}http://localhost:8080/noaa${NC}"
    echo -e "   ISS:        ${BLUE}http://localhost:8080/iss${NC}"
    echo -e "   Spectrum:   ${BLUE}http://localhost:8080/spectrum${NC}"
    echo ""
    echo -e "${YELLOW}📝 Log file: $PROJECT_ROOT/server.log${NC}"
    echo -e "${YELLOW}🛑 To stop:  ./scripts/stop.sh${NC}"
    echo ""
else
    echo -e "${RED}❌ Failed to start server${NC}"
    cat "$PROJECT_ROOT/server.log"
    exit 1
fi
