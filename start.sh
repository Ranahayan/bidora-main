#!/bin/bash

# Bidora Startup Script
# This script starts both the Django backend and Nuxt frontend

set -e

# Configuration
BACKEND_PORT=${BACKEND_PORT:-8000}
FRONTEND_PORT=${FRONTEND_PORT:-3000}
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}       Bidora Startup Script           ${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Function to check if a port is in use
check_port() {
    local port=$1
    if ss -tlnp 2>/dev/null | grep -q ":$port "; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Function to kill processes on a port
free_port() {
    local port=$1
    echo -e "${YELLOW}Freeing port $port...${NC}"

    # Kill any process using the port
    fuser -k -9 "$port/tcp" 2>/dev/null || true

    # Kill known conflicting processes
    pkill -9 -f "runserver.*$port" 2>/dev/null || true
    pkill -9 -f "gunicorn.*$port" 2>/dev/null || true

    # Wait a moment
    sleep 1

    # Check if port is still in use (might be Docker)
    if check_port "$port"; then
        echo -e "${RED}Warning: Port $port is still in use (possibly by Docker).${NC}"
        echo -e "${YELLOW}Attempting to kill Docker-related processes...${NC}"
        pkill -9 -f "docker-proxy.*$port" 2>/dev/null || true
        sleep 1

        if check_port "$port"; then
            echo -e "${RED}Could not free port $port. It may require sudo or stopping Docker.${NC}"
            echo -e "${YELLOW}Try: sudo docker stop \$(sudo docker ps -q)${NC}"
            return 1
        fi
    fi

    echo -e "${GREEN}Port $port is now free.${NC}"
    return 0
}

# Function to kill existing Bidora processes
cleanup_existing() {
    echo -e "${YELLOW}Cleaning up existing processes...${NC}"

    # Kill existing Bidora Django processes
    pkill -9 -f "manage.py runserver" 2>/dev/null || true

    # Kill existing Nuxt processes
    pkill -9 -f "nuxt" 2>/dev/null || true

    # Kill any buyluxury processes that might conflict
    pkill -9 -f "buyluxury" 2>/dev/null || true
    pkill -9 -f "gunicorn.*buyluxury" 2>/dev/null || true
    pkill -9 -f "celery.*buyluxury" 2>/dev/null || true

    sleep 2
    echo -e "${GREEN}Cleanup complete.${NC}"
}

# Function to check Node.js version
check_node() {
    echo -e "${YELLOW}Checking Node.js version...${NC}"

    # Source nvm if available
    if [ -f "$HOME/.nvm/nvm.sh" ]; then
        source "$HOME/.nvm/nvm.sh"

        # Try to use Node 22
        if nvm use 22 2>/dev/null; then
            echo -e "${GREEN}Using Node.js $(node -v)${NC}"
            return 0
        fi
    fi

    # Check current Node version
    local node_version=$(node -v 2>/dev/null | sed 's/v//' | cut -d. -f1)
    if [ "$node_version" -ge 20 ] 2>/dev/null; then
        echo -e "${GREEN}Using Node.js $(node -v)${NC}"
        return 0
    else
        echo -e "${RED}Node.js 20+ is required. Current: $(node -v 2>/dev/null || echo 'not found')${NC}"
        echo -e "${YELLOW}Try: nvm use 22${NC}"
        return 1
    fi
}

# Function to start Django backend
start_backend() {
    echo ""
    echo -e "${YELLOW}Starting Django backend on port $BACKEND_PORT...${NC}"

    cd "$BACKEND_DIR"

    # Check if we can free the port
    if check_port "$BACKEND_PORT"; then
        if ! free_port "$BACKEND_PORT"; then
            echo -e "${RED}Cannot start backend - port $BACKEND_PORT is not available.${NC}"
            return 1
        fi
    fi

    # Start Django
    python manage.py runserver "$BACKEND_PORT" > /tmp/bidora_backend.log 2>&1 &
    local pid=$!

    # Wait for startup
    sleep 3

    # Verify it's running
    if curl -s "http://localhost:$BACKEND_PORT/api/v1/products/" > /dev/null 2>&1; then
        echo -e "${GREEN}Django backend started successfully (PID: $pid)${NC}"
        echo -e "${GREEN}API: http://localhost:$BACKEND_PORT/api/v1/${NC}"
        return 0
    else
        echo -e "${RED}Django backend failed to start. Check /tmp/bidora_backend.log${NC}"
        cat /tmp/bidora_backend.log
        return 1
    fi
}

# Function to start Nuxt frontend
start_frontend() {
    echo ""
    echo -e "${YELLOW}Starting Nuxt frontend on port $FRONTEND_PORT...${NC}"

    cd "$FRONTEND_DIR"

    # Check if we can free the port
    if check_port "$FRONTEND_PORT"; then
        if ! free_port "$FRONTEND_PORT"; then
            echo -e "${RED}Cannot start frontend - port $FRONTEND_PORT is not available.${NC}"
            return 1
        fi
    fi

    # Update nuxt.config.ts to use correct ports
    sed -i "s|http://localhost:[0-9]*/api/v1|http://localhost:$BACKEND_PORT/api/v1|g" nuxt.config.ts 2>/dev/null || true
    sed -i "s|ws://localhost:[0-9]*/ws|ws://localhost:$BACKEND_PORT/ws|g" nuxt.config.ts 2>/dev/null || true
    sed -i "s|port: [0-9]*|port: $FRONTEND_PORT|g" nuxt.config.ts 2>/dev/null || true

    # Start Nuxt
    npm run dev > /tmp/bidora_frontend.log 2>&1 &
    local pid=$!

    # Wait for startup
    sleep 5

    # Verify it's running
    if curl -s "http://localhost:$FRONTEND_PORT/" > /dev/null 2>&1; then
        echo -e "${GREEN}Nuxt frontend started successfully (PID: $pid)${NC}"
        echo -e "${GREEN}Frontend: http://localhost:$FRONTEND_PORT/${NC}"
        return 0
    else
        # Check if it started on a different port
        local actual_port=$(grep -o "localhost:[0-9]*" /tmp/bidora_frontend.log 2>/dev/null | head -1 | cut -d: -f2)
        if [ -n "$actual_port" ] && curl -s "http://localhost:$actual_port/" > /dev/null 2>&1; then
            echo -e "${YELLOW}Nuxt started on port $actual_port instead of $FRONTEND_PORT${NC}"
            echo -e "${GREEN}Frontend: http://localhost:$actual_port/${NC}"
            FRONTEND_PORT=$actual_port
            return 0
        fi

        echo -e "${RED}Nuxt frontend failed to start. Check /tmp/bidora_frontend.log${NC}"
        tail -20 /tmp/bidora_frontend.log
        return 1
    fi
}

# Function to show status
show_status() {
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}       Bidora is running!              ${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "Backend:  ${GREEN}http://localhost:$BACKEND_PORT${NC}"
    echo -e "Frontend: ${GREEN}http://localhost:$FRONTEND_PORT${NC}"
    echo ""
    echo -e "Login:    ${YELLOW}http://localhost:$FRONTEND_PORT/auth/login${NC}"
    echo -e "Admin:    ${YELLOW}admin@bidora.com / admin123${NC}"
    echo ""
    echo -e "Logs:"
    echo -e "  Backend:  /tmp/bidora_backend.log"
    echo -e "  Frontend: /tmp/bidora_frontend.log"
    echo ""
    echo -e "${YELLOW}To stop: pkill -f 'manage.py runserver' && pkill -f 'nuxt'${NC}"
}

# Main execution
main() {
    # Cleanup existing processes
    cleanup_existing

    # Check Node.js
    if ! check_node; then
        exit 1
    fi

    # Start backend
    if ! start_backend; then
        echo -e "${RED}Failed to start backend. Exiting.${NC}"
        exit 1
    fi

    # Start frontend
    if ! start_frontend; then
        echo -e "${RED}Failed to start frontend. Exiting.${NC}"
        exit 1
    fi

    # Show status
    show_status
}

# Run main function
main
