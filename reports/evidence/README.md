# Evidence — Minh chứng Demo

Thư mục này chứa các minh chứng để chứng minh service đã hoạt động đúng yêu cầu.

## 📁 Cấu trúc thư mục

```
evidence/
├── README.md                          # File này
├── screenshots/                       # Ảnh chụp màn hình
│   ├── docker-compose-ps.png         # Container đang chạy
│   ├── health-local.png              # /health từ localhost
│   ├── health-partner.png            # Core Business gọi /health
│   ├── mqtt-subscribe-evidence.png   # MQTT Explorer hoặc logs
│   ├── integration-evidence.png      # Request/response tích hợp
│   └── postman-tests-passed.png      # Postman test results
├── logs/                              # Log files
│   ├── docker-compose-logs.txt       # Output từ docker compose logs
│   ├── mqtt-messages.log             # MQTT messages received
│   └── api-test-results.log          # API test outputs
└── demo_video_link.txt                # Link video demo (nếu có)
```

---

## ✅ Checklist minh chứng cần thu thập

### 1. Service Running Evidence

- [ ] **docker-compose-ps.png**
  - Chạy: `docker compose ps`
  - Screenshot showing access-gate container UP
  - Status: "Up X seconds" với port 8000 exposed

- [ ] **docker-compose-logs.txt**
  - Chạy: `docker compose logs access-gate > evidence/logs/docker-compose-logs.txt`
  - Phải thấy:
    - `[MQTT] Connected`
    - `[MQTT] Subscribing to smart-campus/raw/access/rfid-uid`
    - `[Whitelist] Loaded X UIDs`
    - Uvicorn running on 0.0.0.0:8000

### 2. Health Check Evidence

- [ ] **health-local.png**
  - Chạy: `curl http://localhost:8000/health`
  - Hoặc mở browser: `http://localhost:8000/health`
  - Response: `{"status":"OK","service":"access-gate",...}`

- [ ] **health-partner.png**
  - Nhóm Core Business gọi từ máy khác
  - URL: `http://172.20.10.x:8000/health`
  - Chụp cả command và response

### 3. MQTT Integration Evidence

- [ ] **mqtt-subscribe-evidence.png**
  - Mở MQTT Explorer
  - Subscribe `smart-campus/raw/access/rfid-uid`
  - Subscribe `smart-campus/events/access`
  - Chụp màn hình có messages

- [ ] **mqtt-messages.log**
  - Từ service logs, filter MQTT:
    ```bash
    docker compose logs access-gate | grep MQTT > evidence/logs/mqtt-messages.log
    ```
  - Phải thấy:
    - Received messages từ simulator
    - Published messages sang output topic

### 4. REST API Testing Evidence

- [ ] **postman-tests-passed.png**
  - Chạy Postman collection
  - Screenshot kết quả: X/X tests passed
  - Highlight các test case quan trọng:
    - `POST /access/check` với valid UID → ALLOW
    - `POST /access/check` với invalid UID → DENY
    - `GET /access/logs/recent` → array of logs
    - `GET /gates/{gateId}/status` → gate status
    - `GET /cards/{cardId}` → card info

- [ ] **newman-report.html**
  - Chạy:
    ```bash
    newman run tests/postman_collection.json \
      --reporters html \
      --reporter-html-export evidence/newman-report.html
    ```

### 5. Integration với Core Business

- [ ] **integration-evidence.png**
  - Core Business gọi `POST /access/check`
  - Screenshot request + response
  - Hoặc log từ Core Business showing successful call

- [ ] **integration-flow.png**
  - Diagram hoặc screenshot showing:
    1. RFID Simulator → Access Gate (MQTT)
    2. Access Gate → Output topic (MQTT)
    3. Core Business → Access Gate (REST)

### 6. Demo Video (Optional)

- [ ] **demo_video_link.txt**
  - Upload video lên Google Drive/YouTube
  - Paste link vào file này
  - Video nên show:
    - Service starting up
    - MQTT messages flowing
    - REST API calls
    - Integration với Core Business

---

## 🎬 Hướng dẫn quay demo video

### Script đề xuất (2-3 phút):

**Intro (10s):**
> "Xin chào, em là [tên], nhóm B3 — Access Gate Service. Em sẽ demo service xử lý RFID access control."

**1. Service Running (20s):**
- Show terminal: `docker compose up`
- Show logs: service connected MQTT, loaded whitelist
- Show browser: `http://localhost:8000/docs`

**2. MQTT Flow (30s):**
- Show MQTT Explorer
- Point to input topic receiving messages
- Point to output topic publishing results
- Show logs in terminal matching with MQTT messages

**3. REST API (40s):**
- Open Postman
- Run test: `POST /access/check` với valid UID
- Show response: ALLOW + student info
- Run test: `POST /access/check` với invalid UID
- Show response: DENY + reason
- Run: `GET /access/logs/recent`
- Show logs array

**4. Integration (30s):**
- Show Core Business calling our API
- Screenshot/demo successful request
- Explain the integration flow

**Outro (10s):**
> "Service của em đã hoàn thành: nhận MQTT, xử lý whitelist, publish kết quả và cung cấp REST API. Cảm ơn!"

---

## 📋 Template cho demo_video_link.txt

```
=== ACCESS GATE SERVICE — DEMO VIDEO ===

Video Link:
https://drive.google.com/file/d/xxxxxxxxxxxxx

Hoặc:
https://youtu.be/xxxxxxxxxxxxx

Duration: 2:30
Recorded: 2026-06-16
Team: Nhóm B3 — Access Gate

Contents:
1. Service startup (Docker Compose)
2. MQTT integration (HiveMQ Cloud)
3. REST API testing (Postman)
4. Integration with Core Business
5. Evidence walkthrough

Notes:
- Video quality: 1080p
- Audio: Clear Vietnamese
- Captions: Available (if possible)
```

---

## 🔍 Kiểm tra minh chứng đầy đủ

Trước khi nộp, verify checklist:

```bash
# Check structure
ls -la evidence/screenshots/
ls -la evidence/logs/

# Check file sizes (không rỗng)
du -sh evidence/screenshots/*
du -sh evidence/logs/*

# Count items
echo "Screenshots: $(ls evidence/screenshots/ | wc -l)"
echo "Logs: $(ls evidence/logs/ | wc -l)"
```

Minimum requirements:
- Screenshots: >= 5 files
- Logs: >= 2 files
- README: This file
- Optional: demo_video_link.txt

---

## 📤 Submit Evidence

Khi nộp bài, đảm bảo:

1. ✅ Tất cả file ảnh có tên rõ ràng
2. ✅ Log files không chứa sensitive data (passwords)
3. ✅ Demo video accessible (public link hoặc unlisted)
4. ✅ README này updated với actual content
5. ✅ Evidence phản ánh đúng service version cuối cùng

---

**Last Updated:** 2026-06-16  
**Maintained By:** Nhóm B3 — Access Gate Service
