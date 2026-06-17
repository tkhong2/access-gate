# Troubleshooting Guide - Access Gate Service

**Quick reference khi gặp vấn đề**

---

## 🚨 Service không start được

### Triệu chứng
```bash
docker compose up -d --build
# → Error hoặc container exit ngay
```

### Giải pháp

**1. Clean up và rebuild:**
```bash
docker compose down
docker compose up -d --build
```

**2. Xem logs để biết lỗi gì:**
```bash
docker compose logs
```

**3. Kiểm tra port 8000:**
```bash
# Linux/WSL
sudo lsof -ti:8000

# Nếu có process khác đang dùng, kill nó:
sudo lsof -ti:8000 | xargs kill -9

# Sau đó chạy lại:
docker compose up -d --build
```

**4. Kiểm tra .env file:**
```bash
cat .env
# Phải có đầy đủ các biến MQTT_*, APP_*, etc.
```

---

## 🔌 MQTT không connect

### Triệu chứng
```bash
docker compose logs | grep MQTT
# → Không thấy "Connected. Subscribing..."
# → Thấy "Connection failed"
```

### Giải pháp

**1. Kiểm tra credentials trong .env:**
```bash
cat .env | grep MQTT
```

Should see:
```
MQTT_HOST=f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud
MQTT_PORT=8883
MQTT_USERNAME=DVKN2026
MQTT_PASSWORD=ThaiBao12A@
```

**2. Kiểm tra internet connection:**
```bash
ping 8.8.8.8
curl https://www.google.com
```

**3. Test MQTT connection thủ công:**
```bash
# Vào container
docker compose exec access-gate bash

# Test trong container
python3 -c "
import ssl
from paho.mqtt import client as mqtt

def on_connect(client, userdata, flags, rc, properties=None):
    print(f'Connected with code: {rc}')
    if rc == 0:
        print('SUCCESS!')
    else:
        print('FAILED!')

client = mqtt.Client(protocol=mqtt.MQTTv5)
client.username_pw_set('DVKN2026', 'ThaiBao12A@')
client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)
client.on_connect = on_connect
client.connect('f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud', 8883)
client.loop_start()

import time
time.sleep(3)
"
```

**4. Restart service:**
```bash
docker compose restart
docker compose logs -f
```

---

## 📡 Không nhận được MQTT messages

### Triệu chứng
```bash
docker compose logs | grep "Received on"
# → Không có gì
```

### Giải pháp

**1. Kiểm tra đã connect chưa:**
```bash
docker compose logs | grep "MQTT.*Connected"
# Phải thấy: "[MQTT] Connected. Subscribing to..."
```

**2. Đợi thêm 1-2 phút:**
- Pi Simulator publish mỗi 10 giây
- Có thể đang trong pause giữa 2 events

**3. Kiểm tra topic name:**
```bash
cat .env | grep MQTT_TOPIC_INPUT
# Phải là: smart-campus/raw/access/rfid-uid
```

**4. Liên hệ giảng viên:**
- Có thể Pi Simulator tạm dừng
- Hoặc có thay đổi credentials

---

## 🌐 API không trả về dữ liệu

### Triệu chứng
```bash
curl http://localhost:8000/health
# → No response hoặc connection refused
```

### Giải pháp

**1. Kiểm tra container đang chạy:**
```bash
docker compose ps
# Status phải là "Up"
```

**2. Kiểm tra port mapping:**
```bash
docker compose ps
# Phải thấy: 0.0.0.0:8000->8000/tcp
```

**3. Test từ trong container:**
```bash
docker compose exec access-gate curl http://localhost:8000/health
# Nếu work → vấn đề ở network/firewall
# Nếu không work → vấn đề ở service
```

**4. Xem logs service:**
```bash
docker compose logs | grep "Uvicorn running"
# Phải thấy: "Uvicorn running on http://0.0.0.0:8000"
```

**5. Restart:**
```bash
docker compose restart
sleep 5
curl http://localhost:8000/health
```

---

## 🔥 Container keeps restarting

### Triệu chứng
```bash
docker compose ps
# Status: "Restarting"
```

### Giải pháp

**1. Xem lỗi gì:**
```bash
docker compose logs | tail -50
```

**2. Common errors:**

**Error: "ModuleNotFoundError"**
```bash
# Fix: Rebuild image
docker compose down
docker compose build --no-cache
docker compose up -d
```

**Error: "Port already in use"**
```bash
# Fix: Kill process on port 8000
sudo lsof -ti:8000 | xargs kill -9
docker compose up -d
```

**Error: "Permission denied" với uid_whitelist.csv**
```bash
# Fix: Check file exists và có quyền read
ls -la uid_whitelist.csv
# Nếu không tồn tại, restore từ backup hoặc tạo lại
```

**3. Nuclear option - clean everything:**
```bash
docker compose down -v
docker system prune -f
docker compose up -d --build
```

---

## 📊 Health check fails

### Triệu chứng
```bash
docker compose ps
# Health: "unhealthy"
```

### Giải pháp

**1. Xem lỗi health check:**
```bash
docker inspect access-gate | grep -A 10 Health
```

**2. Test health endpoint manually:**
```bash
docker compose exec access-gate curl http://localhost:8000/health
```

**3. Increase health check timeout:**
Edit `docker-compose.yml`:
```yaml
healthcheck:
  timeout: 10s  # Tăng từ 5s
  start_period: 20s  # Tăng từ 10s
```

```bash
docker compose down
docker compose up -d
```

---

## 🗂️ Whitelist không load

### Triệu chứng
```bash
docker compose logs | grep Whitelist
# → "Loaded 0 UIDs" hoặc không thấy log
```

### Giải pháp

**1. Kiểm tra file exists:**
```bash
ls -la uid_whitelist.csv
```

**2. Kiểm tra nội dung:**
```bash
head uid_whitelist.csv
# Phải có header: student_id,full_name,class_name,uid
# Và 10 dòng data
```

**3. Kiểm tra volume mount:**
```bash
docker compose exec access-gate ls -la /app/uid_whitelist.csv
# Nếu "No such file" → volume mount sai
```

**4. Fix volume mount:**
Edit `docker-compose.yml`:
```yaml
volumes:
  - ./uid_whitelist.csv:/app/uid_whitelist.csv:ro
```

```bash
docker compose down
docker compose up -d
```

---

## 🌍 Partner services không reach được

### Triệu chứng
```bash
./test-integration.sh
# → Core Business, Analytics offline
```

### Giải pháp

**1. Đây KHÔNG phải lỗi của bạn:**
- Core Business và Analytics là services của nhóm khác
- Họ có thể chưa start hoặc đang bảo trì

**2. Service của bạn vẫn OK:**
```bash
curl http://localhost:8000/health
# → Should work
```

**3. MQTT integration (quan trọng nhất) vẫn work:**
```bash
docker compose logs | grep "Published →" | tail -5
# → Should see events being published
```

**4. Trong demo:**
- Giải thích: "Partner services đang offline nhưng service của mình vẫn xử lý được MQTT events"
- Highlight: "Graceful degradation - không crash khi partner offline"

---

## 🖥️ Demo Day - Last Minute Issues

### Service không start trong lớp

**Option 1: Quick restart**
```bash
docker compose down
docker compose up -d --build
# Đợi 15 giây
curl http://localhost:8000/health
```

**Option 2: Check logs**
```bash
docker compose logs | tail -50
# Screenshot error nếu cần help từ giảng viên
```

**Option 3: Fallback - show pre-recorded evidence**
- Screenshots trong `reports/evidence/screenshots/`
- Logs trong `reports/evidence/logs/`
- Video backup (nếu có)

### Network issue - Không lấy được IP

**Get WSL IP:**
```bash
ip addr show eth0 | grep "inet "
# hoặc
hostname -I
```

**Get Windows IP:**
```cmd
ipconfig
# Tìm "Wireless LAN adapter Wi-Fi"
```

### MQTT suddenly stops working in class

**Possible reasons:**
1. Classroom WiFi blocking port 8883
2. Pi Simulator offline
3. Credentials changed

**Quick fix:**
```bash
# Restart container
docker compose restart

# If still fails, demo with localhost và explain:
"MQTT broker có thể bị block bởi classroom WiFi, 
nhưng trong môi trường production sẽ work"
```

**Backup plan:**
- Show logs from earlier when it was working
- Show screenshots
- Explain architecture and code

---

## 📞 Emergency Contacts

### During Demo Day

**If MQTT not working:**
→ Contact giảng viên về Pi Simulator status

**If Docker not starting:**
→ Check with TA về Docker daemon

**If network completely down:**
→ Demo với screenshots + code walkthrough

---

## ✅ Quick Diagnostic

**Run this one-liner để check tất cả:**
```bash
echo "=== Docker ===" && docker compose ps && \
echo -e "\n=== Health ===" && curl -s http://localhost:8000/health | head -c 100 && \
echo -e "\n\n=== MQTT ===" && docker compose logs | grep "MQTT.*Connected" | tail -1 && \
echo -e "\n=== Events ===" && docker compose logs | grep "Published →" | tail -3 && \
echo -e "\n=== Done ==="
```

**Expected output:**
```
=== Docker ===
access-gate   Up   healthy   0.0.0.0:8000->8000/tcp

=== Health ===
{"status":"OK","service":"access-gate",...

=== MQTT ===
[MQTT] Connected. Subscribing to smart-campus/raw/access/rfid-uid

=== Events ===
[MQTT] Published → smart-campus/events/access: result=granted, uid=...
[MQTT] Published → smart-campus/events/access: result=denied, uid=...
[MQTT] Published → smart-campus/events/access: result=granted, uid=...

=== Done ===
```

**If all of the above work → Service is PERFECT! ✅**

---

## 🎓 Remember

1. **MQTT is primary** - Quan trọng nhất là MQTT working
2. **REST is secondary** - API chỉ là bonus cho Core Business
3. **Show what works** - Highlight những gì working, giải thích những gì không work
4. **Graceful degradation** - Service design tốt nên không crash khi có issues
5. **Documentation** - Có docs tốt nên dễ troubleshoot

---

**Most important:** Stay calm, service đã test kỹ và working! 💪
