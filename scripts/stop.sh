#!/bin/bash
#
# RTL-SDR Advanced - Stop All Services
#

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo -e "🛑 Stopping RTL-SDR Advanced..."

# Stop server
if [ -f "$PROJECT_ROOT/server.pid" ]; then
    PID=$(cat "$PROJECT_ROOT/server.pid")
    if ps -p $PID > /dev/null 2>&1; then
        kill $PID 2>/dev/null
        echo -e "✅ Server stopped (PID: $PID)"
    else
        echo -e "⚠️  Server not running"
    fi
    rm -f "$PROJECT_ROOT/server.pid"
else
    # Try to find by process name
    PIDS=$(pgrep -f "python3.*app.py" 2>/dev/null)
    if [ -n "$PIDS" ]; then
        kill $PIDS 2>/dev/null
        echo -e "✅ Server stopped"
    else
        echo -e "⚠️  No running server found"
    fi
fi

# Clean up
rm -f "$PROJECT_ROOT/server.pid"

echo -e "✅ Done!"
