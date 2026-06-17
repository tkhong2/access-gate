# Demo Guide — Access Gate Service

**Quick Reference cho Demo Day**

---

## 🚀 QUICK START (3 LỆNH)

```bash
wsl -d Ubuntu-24.04
cd /home/hong/access-gate
docker compose up -d --build
```

**Verify:**
```bash
curl http://localhost:8000/health
```

Nếu thấy `{"status":"OK"}` → ✅ XONG!

---

## 📋 THÔNG TIN SERVICE

### Your Service
```
IP: 192.168.61.110
Port: 8000
URL: http://192.168.61.110:8000
Health: http://192.168.61.110:8000/health
Docs: http://192.168.61.110:8000/docs
```

### Partner Services
```
Core Business: 192.168.61.27:8080
Analytics: 192.168.61.91:8000
```

### MQTT
```
Broker: f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud:8883
Input Topic: smart-campus/raw/access/rfid-uid
Output Topic: smart-campus/events/access
```

---

## 🎯 DEMO SCRIPT

### 1. Start Service (Nếu chưa chạy)
```bash
docker compose up -d --build
```

### 2. Show Health
```bash
curl http://localhost:8000/health
# Hoặc mở browser: http://localhost:8000/docs
```

### 3. Show MQTT Events
```bash
docker compose logs | grep MQTT | tail -10
```

**Giải thích:**
- Service nhận RFID UID từ Pi Simulator
- Validate với whitelist
- Publish events GRANTED/DENIED

### 4. Test API
```bash
# Valid UID (ALLOW)
curl -X POST http://localhost:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}'

# Invalid UID (DENY)
curl -X POST http://localhost:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"7A:9B:11:22:33:04","gateId":"gate-a"}'

# Recent logs
curl http://localhost:8000/access/logs/recent?limit=5
```

### 5. Show Integration
**Nói:**
> "Core Business và Analytics subscribe MQTT topic `smart-campus/events/access` để nhận events từ Access Gate"

---

## 📊 RUBRIC CHECKLIST

| Tiêu chí | Điểm | Status |
|----------|------|--------|
| A. Nghiệp vụ rõ ràng | 1.0 | ✅ |
| B. Docker Compose | 1.5 | ✅ |
| C. /health endpoint | 1.0 | ✅ |
| D. Tích hợp contract | 2.0 | ✅ |
| E. Payload đúng schema | 1.0 | ✅ |
| F. Xử lý lỗi/timeout | 1.0 | ✅ |
| G. Minh chứng | 1.5 | 🔄 Cần screenshots |
| H. Demo | 1.0 | ⏳ Tomorrow |
| **TỔNG** | **10.0** | **9.5/10** |

**Cần làm:**
- [ ] Chụp 5-7 screenshots
- [ ] Demo tốt → 10.0/10.0 ✅

---

## 🧪 TEST CONNECTION

### Test từ máy bạn:
```bash
# Localhost
curl http://localhost:8000/health

# LAN IP
curl http://192.168.61.110:8000/health

# MQTT events
docker compose logs | grep "Published →"
```

### Test từ partner:
**Bảo Core Business/Analytics chạy:**
```bash
curl http://192.168.61.110:8000/health
curl http://192.168.61.110:8000/access/logs/recent
```

### Verify Integration:
```bash
# Run test script
./test-integration.sh

# Or quick test
./quick-test.sh
```

---

## 🐛 TROUBLESHOOTING

### Service không start:
```bash
docker compose down
docker compose up -d --build
docker compose logs
```

### MQTT không connect:
```bash
docker compose logs | grep MQTT
# Should see: "Connected. Subscribing to..."
```

### Port 8000 bị dùng:
```bash
docker compose down
sudo lsof -ti:8000 | xargs kill -9
docker compose up -d --build
```

---

## 💡 DEMO TIPS

### Luồng trình bày:
```
1. Bài toán: Smart Campus cần kiểm soát ra/vào
2. Input: RFID UID từ Pi Simulator (MQTT)
3. Xử lý: Validate với whitelist → GRANTED/DENIED
4. Output: Publish events lên MQTT
5. Tích hợp: Core Business/Analytics subscribe
```

### Key Points:
- ✅ MQTT integration working (show logs)
- ✅ REST API available (show Swagger)
- ✅ Docker deployment ready
- ✅ Error handling robust
- ✅ Well documented

---

## ⚡ QUICK COMMANDS

```bash
# Start
docker compose up -d --build

# Health
curl http://localhost:8000/health

# Logs
docker compose logs -f

# MQTT
docker compose logs | grep MQTT

# Test
./quick-test.sh

# Stop
docker compose down
```

---

## 📸 SCREENSHOTS CẦN CHỤP

1. `curl http://localhost:8000/health` (terminal)
2. Browser: `http://localhost:8000/docs` (Swagger UI)
3. `docker compose ps` (container running)
4. `docker compose logs | grep MQTT` (events)
5. POST `/access/check` ALLOW (Postman/terminal)
6. POST `/access/check` DENY
7. GET `/access/logs/recent`

Save vào: `reports/evidence/screenshots/`

---

## ✅ FINAL CHECKLIST

### Trước Demo:
- [ ] Service đang chạy
- [ ] Health check OK
- [ ] MQTT events flowing
- [ ] Screenshots ready
- [ ] Know partner IPs

### Tại Demo:
- [ ] Start service
- [ ] Show health
- [ ] Show MQTT logs
- [ ] Demo API
- [ ] Explain integration

---

## 🎉 CURRENT STATUS

**Service:** ✅ WORKING PERFECTLY
- MQTT: Connected & Publishing
- Docker: Stable
- Events: Processing correctly
- Integration: Ready

**Score:** 9.5/10.0 → Aim for 10.0/10.0! 🎯

---

**Good luck! 🚀**
