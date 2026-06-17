#!/bin/bash

# Test Integration Between Services
# Usage: ./test-integration.sh

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "════════════════════════════════════════════════════════════"
echo "  Service Integration Test - Product B"
echo "════════════════════════════════════════════════════════════"
echo ""

# Service URLs
ACCESS_GATE="http://192.168.61.110:8000"
CORE_BUSINESS="http://192.168.61.27:8080"
ANALYTICS="http://192.168.61.91:8000"

# Function to test service health
test_service() {
    local name=$1
    local url=$2
    
    echo -n "Testing $name ($url) ... "
    
    response=$(curl -s -w "\n%{http_code}" --connect-timeout 3 "$url/health" 2>/dev/null)
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [ "$http_code" == "200" ]; then
        echo -e "${GREEN}✓ ONLINE${NC}"
        echo "  Response: $(echo $body | head -c 80)..."
        return 0
    else
        echo -e "${RED}✗ OFFLINE${NC} (HTTP $http_code)"
        return 1
    fi
}

# Function to test connectivity
test_connectivity() {
    local name=$1
    local ip=$2
    local port=$3
    
    echo -n "Ping test to $name ($ip:$port) ... "
    
    if ping -c 1 -W 1 $ip > /dev/null 2>&1; then
        echo -e "${GREEN}✓ REACHABLE${NC}"
        
        # Try port
        if timeout 1 bash -c "cat < /dev/null > /dev/tcp/$ip/$port" 2>/dev/null; then
            echo "  Port $port: ${GREEN}OPEN${NC}"
        else
            echo "  Port $port: ${YELLOW}CLOSED or FILTERED${NC}"
        fi
    else
        echo -e "${RED}✗ UNREACHABLE${NC}"
    fi
}

echo "═══════════════════════════════════════"
echo "  1. SERVICE HEALTH CHECKS"
echo "═══════════════════════════════════════"
echo ""

access_gate_ok=0
core_business_ok=0
analytics_ok=0

test_service "Access Gate" "$ACCESS_GATE" && access_gate_ok=1
echo ""
test_service "Core Business" "$CORE_BUSINESS" && core_business_ok=1
echo ""
test_service "Analytics" "$ANALYTICS" && analytics_ok=1
echo ""

echo "═══════════════════════════════════════"
echo "  2. NETWORK CONNECTIVITY"
echo "═══════════════════════════════════════"
echo ""

test_connectivity "Core Business" "192.168.61.27" "8080"
echo ""
test_connectivity "Analytics" "192.168.61.91" "8000"
echo ""

echo "═══════════════════════════════════════"
echo "  3. CROSS-SERVICE API CALLS"
echo "═══════════════════════════════════════"
echo ""

# Test Core Business calling Access Gate
echo -n "Core Business → Access Gate API ... "
if [ $access_gate_ok -eq 1 ]; then
    response=$(curl -s "$ACCESS_GATE/access/logs/recent?limit=3" 2>/dev/null)
    if [ ! -z "$response" ]; then
        echo -e "${GREEN}✓ SUCCESS${NC}"
        echo "  Core Business can query Access Gate logs"
    else
        echo -e "${RED}✗ FAILED${NC}"
    fi
else
    echo -e "${YELLOW}⊘ SKIPPED${NC} (Access Gate offline)"
fi
echo ""

# Test Access Gate calling Core Business
echo -n "Access Gate → Core Business API ... "
if [ $core_business_ok -eq 1 ]; then
    # Check if Access Gate can reach Core Business
    docker_running=$(docker compose ps -q access-gate 2>/dev/null)
    if [ ! -z "$docker_running" ]; then
        response=$(docker compose exec -T access-gate curl -s "$CORE_BUSINESS/health" 2>/dev/null)
        if [ ! -z "$response" ]; then
            echo -e "${GREEN}✓ SUCCESS${NC}"
            echo "  Access Gate can reach Core Business"
        else
            echo -e "${YELLOW}⚠ WARNING${NC}"
            echo "  Check CORE_SERVICE_URL in .env"
        fi
    else
        echo -e "${YELLOW}⊘ SKIPPED${NC} (Access Gate container not running)"
    fi
else
    echo -e "${YELLOW}⊘ SKIPPED${NC} (Core Business offline)"
fi
echo ""

# Test Access Gate calling Analytics
echo -n "Access Gate → Analytics API ... "
if [ $analytics_ok -eq 1 ]; then
    docker_running=$(docker compose ps -q access-gate 2>/dev/null)
    if [ ! -z "$docker_running" ]; then
        response=$(docker compose exec -T access-gate curl -s "$ANALYTICS/health" 2>/dev/null)
        if [ ! -z "$response" ]; then
            echo -e "${GREEN}✓ SUCCESS${NC}"
            echo "  Access Gate can reach Analytics"
        else
            echo -e "${YELLOW}⚠ WARNING${NC}"
            echo "  Check ANALYTICS_SERVICE_URL in .env"
        fi
    else
        echo -e "${YELLOW}⊘ SKIPPED${NC} (Access Gate container not running)"
    fi
else
    echo -e "${YELLOW}⊘ SKIPPED${NC} (Analytics offline)"
fi
echo ""

echo "═══════════════════════════════════════"
echo "  4. MQTT INTEGRATION"
echo "═══════════════════════════════════════"
echo ""

echo "Checking Access Gate MQTT connection..."
mqtt_logs=$(docker compose logs access-gate 2>/dev/null | grep -E "(MQTT|Connected|Subscribing)" | tail -5)

if echo "$mqtt_logs" | grep -q "Connected"; then
    echo -e "${GREEN}✓ MQTT CONNECTED${NC}"
    echo "$mqtt_logs" | grep "Connected" | tail -1
else
    echo -e "${RED}✗ MQTT NOT CONNECTED${NC}"
fi
echo ""

echo "Checking published events..."
published=$(docker compose logs access-gate 2>/dev/null | grep "Published →" | tail -3)

if [ ! -z "$published" ]; then
    echo -e "${GREEN}✓ EVENTS BEING PUBLISHED${NC}"
    echo "$published"
else
    echo -e "${YELLOW}⚠ NO EVENTS PUBLISHED YET${NC}"
    echo "  Wait for MQTT events from Pi Simulator"
fi
echo ""

echo "═══════════════════════════════════════"
echo "  5. INTEGRATION SUMMARY"
echo "═══════════════════════════════════════"
echo ""

total=0
passed=0

echo "Services Online:"
total=$((total + 1))
if [ $access_gate_ok -eq 1 ]; then
    echo -e "  ${GREEN}✓${NC} Access Gate (192.168.61.110:8000)"
    passed=$((passed + 1))
else
    echo -e "  ${RED}✗${NC} Access Gate (192.168.61.110:8000)"
fi

total=$((total + 1))
if [ $core_business_ok -eq 1 ]; then
    echo -e "  ${GREEN}✓${NC} Core Business (192.168.61.27:8080)"
    passed=$((passed + 1))
else
    echo -e "  ${RED}✗${NC} Core Business (192.168.61.27:8080)"
fi

total=$((total + 1))
if [ $analytics_ok -eq 1 ]; then
    echo -e "  ${GREEN}✓${NC} Analytics (192.168.61.91:8000)"
    passed=$((passed + 1))
else
    echo -e "  ${RED}✗${NC} Analytics (192.168.61.91:8000)"
fi

echo ""
echo "Integration Status: $passed/$total services online"
echo ""

if [ $passed -eq $total ]; then
    echo -e "${GREEN}═══════════════════════════════════════${NC}"
    echo -e "${GREEN}  ✓ ALL SERVICES INTEGRATED!${NC}"
    echo -e "${GREEN}═══════════════════════════════════════${NC}"
    exit 0
elif [ $passed -gt 0 ]; then
    echo -e "${YELLOW}═══════════════════════════════════════${NC}"
    echo -e "${YELLOW}  ⚠ PARTIAL INTEGRATION${NC}"
    echo -e "${YELLOW}═══════════════════════════════════════${NC}"
    echo ""
    echo "Some services are offline. Check with other teams."
    exit 1
else
    echo -e "${RED}═══════════════════════════════════════${NC}"
    echo -e "${RED}  ✗ INTEGRATION FAILED${NC}"
    echo -e "${RED}═══════════════════════════════════════${NC}"
    echo ""
    echo "No services reachable. Check network configuration."
    exit 2
fi
