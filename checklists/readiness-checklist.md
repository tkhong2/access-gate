# Readiness Checklist — Access Gate Service

## 📋 Pre-Demo Checklist

### ✅ Environment Setup
- [ ] Docker và Docker Compose installed
- [ ] `.env` file created from `.env.example`
- [ ] MQTT credentials configured correctly
- [ ] `uid_whitelist.csv` file present
- [ ] Port 8000 available (not used by other services)

### ✅ Build & Run
- [ ] `docker compose build` successful
- [ ] `docker compose up` starts without errors
- [ ] Container is running: `docker compose ps`
- [ ] No error logs: `docker compose logs`

### ✅ Health Check
- [ ] `curl http://localhost:8000/health` returns 200 OK
- [ ] Response contains: `{"status":"OK","service":"access-gate",...}`
- [ ] Swagger UI accessible: http://localhost:8000/docs

### ✅ MQTT Integration
- [ ] Service connects to HiveMQ Cloud
- [ ] Logs show: `[MQTT] Connected. Subscribing to...`
- [ ] Can see messages from Pi RFID Simulator
- [ ] Events published to output topic
- [ ] Logs show: `[MQTT] Published → smart-campus/events/access`

### ✅ UID Validation
- [ ] Whitelist loaded: `[Whitelist] Loaded 10 UIDs`
- [ ] Valid UID → access_result: "granted"
- [ ] Invalid UID → access_result: "denied"
- [ ] Student info included for valid UIDs
- [ ] Null values for invalid UIDs

### ✅ REST API Endpoints
- [ ] `GET /` returns service info
- [ ] `GET /health` returns 200 OK
- [ ] `POST /access/check` (valid UID) → ALLOW
- [ ] `POST /access/check` (invalid UID) → DENY
- [ ] `GET /access/logs/recent` returns logs array
- [ ] `GET /access/logs/{logId}` returns specific log
- [ ] `GET /gates/{gateId}/status` returns gate status
- [ ] `GET /cards/{cardId}` returns card info

### ✅ Logging & Audit
- [ ] All access events logged
- [ ] Logs include timestamp, cardId, gateId, status
- [ ] Recent logs API returns correct data
- [ ] Log detail by ID works correctly

### ✅ Error Handling
- [ ] Missing fields in MQTT payload → warning logged, skipped
- [ ] Invalid JSON → error logged, no crash
- [ ] MQTT disconnect → auto-reconnect
- [ ] API validation errors → 422 response

### ✅ Documentation
- [ ] README.md comprehensive and up-to-date
- [ ] RUN_COMPOSE.md has clear instructions
- [ ] service-boundary.md complete
- [ ] OpenAPI spec valid (contracts/access-gate.openapi.yaml)

### ✅ Testing
- [ ] Postman collection imported successfully
- [ ] All tests pass (health, access check, logs, gates, cards)
- [ ] MQTT messages verified in MQTT Explorer
- [ ] Evidence screenshots collected

### ✅ Docker
- [ ] Dockerfile optimized (multi-stage if applicable)
- [ ] docker-compose.yml correct configuration
- [ ] Healthcheck configured and working
- [ ] Volume mount for uid_whitelist.csv
- [ ] Environment variables from .env

### ✅ Security
- [ ] No hardcoded credentials in code
- [ ] `.env` in `.gitignore`
- [ ] Sensitive data not committed to Git
- [ ] TLS/SSL for MQTT connection

### ✅ Demo Day Preparation
- [ ] Service runs from clean clone (no local dependencies)
- [ ] Can connect to iPhone hotspot
- [ ] IP address discoverable: `ifconfig` or `ipconfig`
- [ ] Other teams can access: `http://<IP>:8000/health`
- [ ] MQTT still works on different network
- [ ] Evidence folder populated (screenshots, logs)

---

## 🧪 Testing Commands

### Health Check
```bash
curl http://localhost:8000/health
```

### Access Check (Valid UID)
```bash
curl -X POST http://localhost:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}'
```

### Access Check (Invalid UID)
```bash
curl -X POST http://localhost:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"7A:9B:11:22:33:04","gateId":"gate-a"}'
```

### Get Recent Logs
```bash
curl http://localhost:8000/access/logs/recent?limit=5
```

### Get Gate Status
```bash
curl http://localhost:8000/gates/gate-a/status
```

### Get Card Info
```bash
curl http://localhost:8000/cards/04:A1:B2:C3:D4:03
```

---

## 🎯 Success Criteria

Service is ready when:
- ✅ All checklist items completed
- ✅ All API tests pass
- ✅ MQTT messages flowing correctly
- ✅ No errors in logs
- ✅ Health check returns 200 OK
- ✅ Can demo integration with Core Business
- ✅ Evidence collected and documented

---

## 🚨 Known Issues / Limitations

- In-memory storage (logs lost on restart)
- No authentication in demo mode
- Static whitelist (requires restart to reload)
- Mock gate status (not from real IoT devices)

---

**Last Updated:** 2026-06-16  
**Status:** Ready for Demo ✅
