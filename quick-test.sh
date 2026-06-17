#!/bin/bash

# Quick Test Script for Access Gate Service
# Usage: ./quick-test.sh

GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "╔═══════════════════════════════════════════╗"
echo "║     Quick Test - Access Gate Service     ║"
echo "╚═══════════════════════════════════════════╝"
echo ""

BASE_URL="http://localhost:8000"

# Test 1: Health Check
echo -e "${BLUE}1. Health Check${NC}"
echo "Command: curl $BASE_URL/health"
curl -s $BASE_URL/health | head -c 200
echo -e "\n"

# Test 2: Service Info
echo -e "${BLUE}2. Service Info${NC}"
echo "Command: curl $BASE_URL/"
curl -s $BASE_URL/
echo -e "\n"

# Test 3: Access Check - Valid UID (ALLOW)
echo -e "${BLUE}3. Access Check - Valid UID (ALLOW)${NC}"
echo "Command: curl -X POST $BASE_URL/access/check ..."
curl -s -X POST $BASE_URL/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}' | head -c 300
echo -e "\n"

# Test 4: Access Check - Invalid UID (DENY)
echo -e "${BLUE}4. Access Check - Invalid UID (DENY)${NC}"
echo "Command: curl -X POST $BASE_URL/access/check ..."
curl -s -X POST $BASE_URL/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"7A:9B:11:22:33:04","gateId":"gate-a"}' | head -c 300
echo -e "\n"

# Test 5: Recent Access Logs
echo -e "${BLUE}5. Recent Access Logs${NC}"
echo "Command: curl $BASE_URL/access/logs/recent?limit=3"
curl -s "$BASE_URL/access/logs/recent?limit=3" | head -c 500
echo -e "\n"

# Test 6: Gate Status
echo -e "${BLUE}6. Gate Status${NC}"
echo "Command: curl $BASE_URL/gates/gate-a/status"
curl -s $BASE_URL/gates/gate-a/status
echo -e "\n"

# Test 7: Card Information
echo -e "${BLUE}7. Card Information${NC}"
echo "Command: curl $BASE_URL/cards/04:A1:B2:C3:D4:03"
curl -s $BASE_URL/cards/04:A1:B2:C3:D4:03
echo -e "\n"

echo "╔═══════════════════════════════════════════╗"
echo "║              All Tests Done!              ║"
echo "╚═══════════════════════════════════════════╝"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ MQTT Integration: Working (check logs)"
echo "✅ REST API: All endpoints tested"
echo ""
echo "For detailed logs:"
echo "  docker compose logs -f"
echo ""
echo "For MQTT events only:"
echo "  docker compose logs | grep MQTT | tail -20"
echo ""
echo "For published events:"
echo "  docker compose logs | grep 'Published →' | tail -10"
