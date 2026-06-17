# Hướng Dẫn Chụp Screenshots (5-10 phút)

**Mục đích:** Lấy đầy đủ minh chứng cho rubric item G (1.5 điểm)

---

## ✅ CHUẨN BỊ

1. Service đang chạy:
```bash
cd ~/access-gate
docker compose up -d --build
```

2. Đợi 10 giây để MQTT connect

3. Tạo thư mục screenshots (nếu chưa có):
```bash
mkdir -p reports/evidence/screenshots
```

---

## 📸 SCREENSHOT 1: Health Check (Terminal)

**Lệnh:**
```bash
curl http://localhost:8000/health
```

**Chụp:**
- Full terminal window
- Thấy response: `{"status":"OK","service":"access-gate",...}`

**Lưu:** `reports/evidence/screenshots/01-health-check.png`

---

## 📸 SCREENSHOT 2: Swagger UI (Browser)

**Mở browser:**
```
http://localhost:8000/docs
```

**Chụp:**
- Full Swagger UI page
- Thấy tất cả 7 endpoints
- Có thể expand một vài endpoints cho đẹp

**Lưu:** `reports/evidence/screenshots/02-swagger-ui.png`

---

## 📸 SCREENSHOT 3: Docker Container Running

**Lệnh:**
```bash
docker compose ps
```

**Chụp:**
- Full terminal
- Thấy container "access-gate" với status "Up" và health "healthy"

**Lưu:** `reports/evidence/screenshots/03-container-running.png`

---

## 📸 SCREENSHOT 4: MQTT Events Flowing

**Lệnh:**
```bash
docker compose logs | grep "Published →" | tail -10
```

**Chụp:**
- Terminal với logs showing published events
- Thấy nhiều dòng: `[MQTT] Published → smart-campus/events/access: result=granted` hoặc `denied`

**Lưu:** `reports/evidence/screenshots/04-mqtt-events.png`

---

## 📸 SCREENSHOT 5: API Test - ALLOW (Valid UID)

**Lệnh:**
```bash
curl -X POST http://localhost:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"04:A1:B2:C3:D4:03","gateId":"gate-a"}'
```

**Chụp:**
- Terminal với request và response
- Response shows: `"status":"ALLOW"` và có student info

**Lưu:** `reports/evidence/screenshots/05-api-allow.png`

---

## 📸 SCREENSHOT 6: API Test - DENY (Invalid UID)

**Lệnh:**
```bash
curl -X POST http://localhost:8000/access/check \
  -H "Content-Type: application/json" \
  -d '{"cardId":"7A:9B:11:22:33:04","gateId":"gate-a"}'
```

**Chụp:**
- Terminal với request và response
- Response shows: `"status":"DENY"` và `"reason":"uid_not_found"`

**Lưu:** `reports/evidence/screenshots/06-api-deny.png`

---

## 📸 SCREENSHOT 7: Access Logs API

**Lệnh:**
```bash
curl http://localhost:8000/access/logs/recent?limit=5
```

**Chụp:**
- Terminal với response
- Thấy array of logs với timestamps, cardId, gateId, status

**Lưu:** `reports/evidence/screenshots/07-logs-api.png`

---

## 📸 SCREENSHOT 8 (Bonus): MQTT Connection Log

**Lệnh:**
```bash
docker compose logs | grep "MQTT.*Connected"
```

**Chụp:**
- Log line showing: `[MQTT] Connected. Subscribing to smart-campus/raw/access/rfid-uid`

**Lưu:** `reports/evidence/screenshots/08-mqtt-connected.png`

---

## ✅ KIỂM TRA

Sau khi chụp xong, check folder:

```bash
ls -la reports/evidence/screenshots/
```

Should see:
```
01-health-check.png
02-swagger-ui.png
03-container-running.png
04-mqtt-events.png
05-api-allow.png
06-api-deny.png
07-logs-api.png
08-mqtt-connected.png (optional)
```

---

## 💡 TIPS

1. **Terminal screenshots:**
   - Dùng font size lớn để dễ đọc
   - Chụp full window, có cả prompt
   - Đảm bảo text rõ ràng

2. **Browser screenshots:**
   - Zoom 100%
   - Full window or full page screenshot
   - Đảm bảo URL bar visible

3. **Naming convention:**
   - Use numbers: 01, 02, 03... để dễ sắp xếp
   - Use descriptive names
   - Lowercase, dashes

4. **Format:**
   - PNG preferred (lossless)
   - JPG okay nếu file size bé hơn
   - Avoid BMP, TIFF

---

## 📊 IMPACT

**Trước screenshots:** 9.0/10.0  
**Sau screenshots:** 9.5/10.0  
**Sau demo ngày mai:** 10.0/10.0 ✅

---

**Estimated time:** 5-10 minutes  
**Difficulty:** Easy ⭐

Good luck! 🚀
