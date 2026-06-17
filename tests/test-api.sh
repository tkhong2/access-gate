#!/bin/bash

# Test API endpoints for Access Gate Service
# Usage: ./test-api.sh

BASE_URL="http://localhost:8000"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "======================================"
echo "  Access Gate Service - API Tests"
echo "======================================"
echo ""

# Function to test endpoint
test_endpoint() {
    local method=$1
    local endpoint=$2
    local data=$3
    local desc=$4
    
    echo -n "Testing: $desc ... "
    
    if [ "$method" == "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "$BASE_URL$endpoint")
    else
        response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL$endpoint" \
            -H "Content-Type: application/json" \
            -d "$data")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [ "$http_code" == "200" ] || [ "$http_code" == "201" ]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $http_code)"
        echo "  Response: $(echo $body | head -c 100)..."
    else
        echo -e "${RED}✗ FAIL${NC} (HTTP $http_code)"
        echo "  Response: $body"
    fi
    echo ""
}

# Test 1: Root endpoint
test_endpoint "GET" "/" "" "GET / - Service info"

# Test 2: Health check
test_endpoint "GET" "/health" "" "GET /health - Health check"

# Test 3: Access check - Valid UID
test_endpoint "POST" "/access/check" \
    '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}' \
    "POST /access/check - Valid UID (ALLOW)"

# Test 4: Access check - Invalid UID
test_endpoint "POST" "/access/check" \
    '{"cardId":"7A:9B:11:22:33:04","gateId":"gate-a"}' \
    "POST /access/check - Invalid UID (DENY)"

# Test 5: Recent logs
test_endpoint "GET" "/access/logs/recent?limit=5" "" \
    "GET /access/logs/recent - Get recent logs"

# Test 6: Gate status
test_endpoint "GET" "/gates/gate-a/status" "" \
    "GET /gates/gate-a/status - Gate status"

# Test 7: Card info
test_endpoint "GET" "/cards/04:A1:B2:C3:D4:03" "" \
    "GET /cards/{cardId} - Card info"

echo "======================================"
echo "  Test Summary"
echo "======================================"
echo ""
echo "All endpoints tested!"
echo ""
echo "To view detailed logs:"
echo "  docker compose logs -f"
echo ""
echo "To view Swagger UI:"
echo "  open http://localhost:8000/docs"
echo ""
