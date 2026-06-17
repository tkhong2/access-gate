#!/bin/bash
IP=192.168.61.15

echo "=== 1. DOCKER STATUS ==="
docker compose ps

echo "=== 2. HEALTH CHECK ==="
curl -s http://$IP:8000/health | python3 -m json.tool

echo "=== 3. ACCESS CHECK - ALLOW ==="
curl -s -X POST http://$IP:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}' | python3 -m json.tool

echo "=== 4. ACCESS CHECK - DENY ==="
curl -s -X POST http://$IP:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"7A:9B:11:22:33:99","gateId":"gate-a"}' | python3 -m json.tool

echo "=== 5. ERROR 400 - MISSING cardId ==="
curl -s -X POST http://$IP:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"gateId":"gate-a"}' | python3 -m json.tool

echo "=== 6. AUDIT LOGS ==="
curl -s "http://$IP:8000/access/logs/recent?limit=5" | python3 -m json.tool

echo "=== 7. GATE STATUS ==="
curl -s http://$IP:8000/gates/gate-a/status | python3 -m json.tool

echo "=== 8. CARD INFO ==="
curl -s http://$IP:8000/cards/04:A1:B2:C3:D4:03 | python3 -m json.tool
