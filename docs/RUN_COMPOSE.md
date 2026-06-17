# Run with Docker Compose — Access Gate Service

## 🚀 Quick Start

### 1. Chuẩn bị môi trường

```bash
# Clone repository
git clone <repo-url>
cd access-gate

# Tạo .env từ template
cp .env.example .env
```

### 2. Chạy service

```bash
# Build và chạy
docker compose up --build

# Hoặc chạy background
docker compose up -d --build
```

### 3. Kiểm tra health

```bash
# Health check
curl http://localhost:8000/health

# Xem logs
docker compose logs -f access-gate
```

## 📋 Các lệnh thường dùng

### Quản lý service

```bash
# Start
docker compose up -d

# Stop
docker compose down

# Restart
docker compose restart

# Xem logs
docker compose logs -f

# Rebuild
docker compose up -d --build --force-recreate
```

### Kiểm tra trạng thái

```bash
# Xem running containers
docker compose ps

# Xem resource usage
docker stats

# Exec vào container
docker compose exec access-gate bash
```

## 🔍 Testing

### API Testing

```bash
# Health check
curl http://localhost:8000/health

# API docs
open http://localhost:8000/docs

# Check access (valid UID)
curl -X POST http://localhost:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}'

# Get recent logs
curl http://localhost:8000/access/logs/recent?limit=10
```

### MQTT Testing

Dùng **MQTT Explorer** để monitor:

```
Host: f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud
Port: 8883
Protocol: mqtts://
Username: DVKN2026
Password: ThaiBao12A@

Subscribe to:
- smart-campus/raw/access/rfid-uid (input)
- smart-campus/events/access (output)
```

## 🐛 Troubleshooting

### Service không start

```bash
# Check logs
docker compose logs

# Check port conflict
netstat -an | grep 8000

# Rebuild from scratch
docker compose down -v
docker compose up --build
```

### MQTT không kết nối được

```bash
# Check logs
docker compose logs access-gate | grep MQTT

# Verify credentials trong .env
cat .env | grep MQTT

# Test network
docker compose exec access-gate ping f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud
```

### Whitelist không load

```bash
# Check file exists
docker compose exec access-gate ls -la uid_whitelist.csv

# Check logs
docker compose logs access-gate | grep Whitelist
```

## 📦 Environment Variables

File `.env` cần có:

```bash
# MQTT HiveMQ
MQTT_HOST=f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud
MQTT_PORT=8883
MQTT_USERNAME=DVKN2026
MQTT_PASSWORD=ThaiBao12A@
MQTT_TOPIC_INPUT=smart-campus/raw/access/rfid-uid
MQTT_TOPIC_OUTPUT=smart-campus/events/access

# App
APP_PORT=8000
LOG_LEVEL=INFO
UID_WHITELIST_PATH=uid_whitelist.csv

# Core Business (optional)
CORE_SERVICE_URL=http://core-business:8000
CORE_SERVICE_TIMEOUT=5.0
CORE_SERVICE_ENABLED=true
```

## 🎯 Demo Day Setup

### Kết nối iPhone Hotspot

```bash
# 1. Connect máy demo vào iPhone hotspot Product B
# 2. Lấy IP của máy (172.20.10.x)
ifconfig | grep "inet " | grep -v 127.0.0.1

# 3. Start service
docker compose up -d --build

# 4. Verify từ máy khác trong LAN
curl http://172.20.10.x:8000/health
```

### Pre-Demo Checklist

- [ ] Docker và Docker Compose đã cài
- [ ] `.env` file đã tạo và đúng
- [ ] `docker compose up --build` chạy thành công
- [ ] Health check trả về 200 OK
- [ ] MQTT messages được nhận và publish
- [ ] API endpoints test với Postman pass
- [ ] Đã chụp screenshots evidence

## 📊 Monitoring

### View logs realtime

```bash
docker compose logs -f access-gate
```

### Save logs to file

```bash
docker compose logs access-gate > reports/evidence/access-gate.log
```

### Check health periodically

```bash
# Linux/Mac
watch -n 5 curl http://localhost:8000/health

# Windows PowerShell
while($true) { curl http://localhost:8000/health; sleep 5 }
```

---

**Version:** 1.0.0  
**Last Updated:** 2026-06-16  
**Maintained By:** Nhóm B3 — Access Gate Service
