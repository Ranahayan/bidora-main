#!/bin/bash

# Bidora Stop Script
# This script stops both the Django backend and Nuxt frontend

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Stopping Bidora services...${NC}"

# Stop Django
pkill -f "manage.py runserver" 2>/dev/null && echo -e "${GREEN}Django backend stopped.${NC}" || echo -e "${YELLOW}Django backend was not running.${NC}"

# Stop Nuxt
pkill -f "nuxt" 2>/dev/null && echo -e "${GREEN}Nuxt frontend stopped.${NC}" || echo -e "${YELLOW}Nuxt frontend was not running.${NC}"

# Wait a moment
sleep 1

echo -e "${GREEN}Bidora services stopped.${NC}"
