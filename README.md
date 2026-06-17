# AccessGate Service — Smart Campus Operations Platform

[![OpenAPI](https://img.shields.io/badge/OpenAPI-3.1.0-green.svg)](openapi.yaml)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](Dockerfile)
[![Python](https://img.shields.io/badge/Python-3.11+-yellow.svg)](requirements.txt)

**Nhóm B3 — Product B**  
**Học phần:** FIT4110 — Dịch vụ kết nối và Công nghệ nền tảng  
**Giảng viên:** Ths. Lê Thái Bảo

---

## 📚 Quick Navigation

**🚀 Getting Started (Pick ONE):**
- [START.txt](START.txt) - Ultra quick (3 lệnh)
- [DEMO_CARD.txt](DEMO_CARD.txt) - Quick reference card
- [docs/RUN_COMPOSE.md](docs/RUN_COMPOSE.md) - Detailed Docker guide

**📋 Demo Day:**
- [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md) - Comprehensive demo guide
- [DEMO-CHECKLIST.txt](DEMO-CHECKLIST.txt) - Step-by-step checklist (print this!)
- [docs/CHUP-SCREENSHOTS.md](docs/CHUP-SCREENSHOTS.md) - Screenshot guide (5 phút)

**📊 Project Info:**
- [docs/SUMMARY.md](docs/SUMMARY.md) - Project summary & achievements
- [checklists/service-boundary.md](checklists/service-boundary.md) - Architecture diagram
- [contracts/access-gate.openapi.yaml](contracts/access-gate.openapi.yaml) - API contract

**🐛 If Problems:**
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) - Common issues & solutions

---

## 📋 Tổng quan

Nhóm **AccessGate** xây dựng service nhận dữ liệu quẹt thẻ RFID dạng **UID raw** từ HiveMQ, đối chiếu với bảng UID được giảng viên cung cấp, sau đó publish kết quả xử lý sang topic tiếp theo cho nhóm Core/Analytics/Notification.

Luồng tổng thể:

```text
Pi RFID Simulator
→ HiveMQ topic: smart-campus/raw/access/rfid-uid
→ AccessGate Service
→ Đối chiếu uid_whitelist.csv
→ HiveMQ topic: smart-campus/events/access
→ Nhóm Core / Analytics / Notification
```

---

## 2. Thông tin kết nối HiveMQ

```text
Broker Host:
f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud

MQTT Port:
8883

Protocol:
MQTTS / MQTT over TLS

Username:
DVKN2026

Password:
ThaiBao12A@

Input topic:
smart-campus/raw/access/rfid-uid

Output topic:
smart-campus/events/access
```

Nếu dùng MQTT qua WebSocket:

```text
WebSocket URL:
wss://f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud:8884/mqtt
```

> **Lưu ý bảo mật:** Credential trên dùng riêng cho nhóm AccessGate trong môi trường thực hành. Khi nộp bài, không commit mật khẩu thật vào Git công khai. Hãy dùng file `.env` và `.gitignore` đúng chuẩn.

---

## 3. Nguồn sinh data

Pi RFID Simulator do **giảng viên vận hành, chạy liên tục 24/7** và đẩy event mỗi 10 giây lên topic `smart-campus/raw/access/rfid-uid`.

```text
- Sinh viên KHÔNG cần tự build simulator.
- Sinh viên chỉ subscribe topic, xử lý event và publish kết quả.
- Nếu không nhận được data trong 1-2 phút, kiểm tra:
  1. Kết nối Internet và TLS cert.
  2. Username/password đã đúng chưa.
  3. Tên topic chính xác chưa.
  4. Nếu vẫn không nhận được data, liên hệ giảng viên kiểm tra simulator.
```

Simulator phát đủ các tình huống cần xử lý: UID nằm trong `uid_whitelist.csv`, UID lạ, UID có format khác thường. Tỷ lệ UID hợp lệ/lạ được giảng viên cấu hình để đảm bảo nhóm test được cả nhánh `granted` lẫn `denied`.

---

## 4. Dữ liệu đầu vào

AccessGate subscribe topic:

```text
smart-campus/raw/access/rfid-uid
```

Cứ khoảng **10 giây** sẽ có một sự kiện quẹt thẻ được gửi lên.

Payload mẫu:

```json
{
  "event_id": "raw-rfid-abc123",
  "event_type": "rfid.uid.scanned",
  "source_service": "pi-rfid-simulator",
  "device_id": "rfid-reader-gate-01",
  "timestamp": "2026-06-07T14:30:10+07:00",
  "uid": "04:A1:B2:C3:D4:03",
  "door_id": "gate-a",
  "location": "Main Gate A",
  "direction": "in"
}
```

Lưu ý quan trọng:

```text
- Payload raw chỉ có uid.
- Payload raw không có tên sinh viên.
- Payload raw không có access_result.
- AccessGate phải tự kiểm tra uid.
```

---

## 5. Bảng UID hợp lệ

Giảng viên cung cấp file:

```text
uid_whitelist.csv
```

Cấu trúc:

```csv
student_id,full_name,class_name,uid
SV001,Nguyen Van An,CNTT-K19,04:A1:B2:C3:D4:01
SV002,Tran Thi Binh,CNTT-K19,04:A1:B2:C3:D4:02
SV003,Le Minh Cuong,CNTT-K19,04:A1:B2:C3:D4:03
SV004,Pham Thu Dung,CNTT-K19,04:A1:B2:C3:D4:04
SV005,Hoang Van Hieu,CNTT-K19,04:A1:B2:C3:D4:05
SV006,Do Thi Lan,CNTT-K19,04:A1:B2:C3:D4:06
SV007,Bui Quang Minh,CNTT-K19,04:A1:B2:C3:D4:07
SV008,Vu Thanh Nam,CNTT-K19,04:A1:B2:C3:D4:08
SV009,Dang Phuong Thao,CNTT-K19,04:A1:B2:C3:D4:09
SV010,Nguyen Minh Quan,CNTT-K19,04:A1:B2:C3:D4:10
```

Yêu cầu:

```text
- Đọc danh sách UID hợp lệ từ uid_whitelist.csv.
- Không hard-code toàn bộ danh sách UID trong logic xử lý chính.
- Có thể load file khi service khởi động.
```

---

## 6. Logic xử lý bắt buộc

AccessGate cần thực hiện:

```text
1. Kết nối HiveMQ bằng MQTT over TLS.
2. Subscribe topic smart-campus/raw/access/rfid-uid.
3. Nhận payload JSON.
4. Validate các field bắt buộc:
   - event_id
   - event_type
   - timestamp
   - uid
   - door_id
   - direction
5. Đối chiếu uid với uid_whitelist.csv.
6. Nếu UID tồn tại:
   - access_result = granted
   - reason = uid_matched
   - gắn student_id, full_name, class_name
7. Nếu UID không tồn tại:
   - access_result = denied
   - reason = uid_not_found
   - student_id = null
   - full_name = null
   - class_name = null
8. Publish kết quả sang smart-campus/events/access.
9. Ghi log ra console hoặc database.
```

---

## 7. Dữ liệu đầu ra

AccessGate publish topic:

```text
smart-campus/events/access
```

### 7.1. Payload khi UID hợp lệ

```json
{
  "event_id": "access-event-001",
  "event_type": "access.swipe.processed",
  "source_service": "team-gate",
  "timestamp": "2026-06-07T14:30:11+07:00",
  "raw_event_id": "raw-rfid-abc123",
  "uid": "04:A1:B2:C3:D4:03",
  "student_id": "SV003",
  "full_name": "Le Minh Cuong",
  "class_name": "CNTT-K19",
  "door_id": "gate-a",
  "location": "Main Gate A",
  "direction": "in",
  "access_result": "granted",
  "reason": "uid_matched"
}
```

### 7.2. Payload khi UID lạ

```json
{
  "event_id": "access-event-002",
  "event_type": "access.swipe.processed",
  "source_service": "team-gate",
  "timestamp": "2026-06-07T14:30:11+07:00",
  "raw_event_id": "raw-rfid-xyz789",
  "uid": "7A:9B:11:22:33:04",
  "student_id": null,
  "full_name": null,
  "class_name": null,
  "door_id": "gate-a",
  "location": "Main Gate A",
  "direction": "in",
  "access_result": "denied",
  "reason": "uid_not_found"
}
```

---

## 8. Test nhận dữ liệu bằng Python

Cài thư viện:

```bash
pip install paho-mqtt
```

Code subscribe tối thiểu:

```python
import ssl
from paho.mqtt import client as mqtt

MQTT_HOST = "f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_USERNAME = "DVKN2026"
MQTT_PASSWORD = "ThaiBao12A@"

TOPIC = "smart-campus/raw/access/rfid-uid"


def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected:", reason_code)
    client.subscribe(TOPIC, qos=1)


def on_message(client, userdata, message):
    print("Topic:", message.topic)
    print("Payload:", message.payload.decode())


client = mqtt.Client(protocol=mqtt.MQTTv5)
client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)

client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_HOST, MQTT_PORT)
client.loop_forever()
```

Khi triển khai thực tế, nên đẩy credential vào `.env`:

```bash
# .env
MQTT_HOST=f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud
MQTT_PORT=8883
MQTT_USERNAME=DVKN2026
MQTT_PASSWORD=ThaiBao12A@
```

---

## 9. Cấu trúc dự án

```
access-gate/
├── README.md                          # Tài liệu chính
├── RUN_COMPOSE.md                     # Hướng dẫn chạy với Docker Compose
├── Makefile                           # Shortcuts cho các lệnh thường dùng
├── Dockerfile                         # Docker image definition
├── docker-compose.yml                 # Docker Compose stack
├── .dockerignore                      # Docker ignore patterns
├── .env.example                       # Environment template
├── .gitignore                         # Git ignore patterns
├── requirements.txt                   # Python dependencies
├── uid_whitelist.csv                  # UID whitelist database
│
├── src/                               # Source code
│   ├── main.py                        # FastAPI application entry
│   ├── routes/                        # API route handlers
│   │   ├── health.py                  # /health endpoint
│   │   ├── access.py                  # /access/* endpoints
│   │   └── gates.py                   # /gates/* endpoints
│   ├── services/                      # Business logic
│   │   ├── mqtt_service.py            # MQTT subscriber/publisher
│   │   ├── whitelist.py               # UID whitelist manager
│   │   ├── log_store.py               # Access log storage
│   │   └── core_business_client.py    # Core Business integration
│   └── models/                        # Pydantic schemas
│       └── schemas.py                 # Data models
│
├── contracts/                         # API contracts
│   └── access-gate.openapi.yaml       # OpenAPI 3.1.0 spec
│
├── postman/                           # Postman collections
│   ├── access-gate.postman_collection.json
│   └── environments/
│       └── _local.postman_environment.json
│
├── checklists/                        # Documentation & checklists
│   ├── service-boundary.md            # Service boundary diagram
│   └── readiness-checklist.md         # Pre-demo checklist
│
└── reports/                           # Evidence & reports
    └── evidence/
        ├── README.md                  # Evidence collection guide
        ├── screenshots/
        └── logs/
```

---

## 10. Artefacts bắt buộc (theo yêu cầu assignment)

✅ **Đã hoàn thành:**

- [x] `README.md` — Tài liệu service
- [x] `service_boundary.md` — Service boundary diagram
- [x] `openapi.yaml` — API contract (OpenAPI 3.1.0)
- [x] `Dockerfile` — Docker image
- [x] `docker-compose.yml` — Docker stack
- [x] `.env.example` — Environment template
- [x] `RUN_LOCAL.md` — Hướng dẫn chạy local
- [x] `tests/postman_collection.json` — Postman test collection
- [x] Source code hoàn chỉnh
- [x] `uid_whitelist.csv` — Data source

📝 **Cần bổ sung trước Demo Day:**

- [ ] `evidence/` — Screenshots, logs, demo video
- [ ] Test report (Newman HTML output)
- [ ] Integration evidence với Core Business
- [ ] Deployment diagram
- [ ] Architecture one-pager

---

## 11. Công nghệ sử dụng

| Component | Technology | Version |
|-----------|-----------|---------|
| **Language** | Python | 3.11+ |
| **Web Framework** | FastAPI | 0.111.0 |
| **Web Server** | Uvicorn | 0.29.0 |
| **MQTT Client** | Paho MQTT | 2.1.0 |
| **Data Validation** | Pydantic | 2.7.1 |
| **HTTP Client** | httpx | 0.27.0 |
| **Environment** | python-dotenv | 1.0.1 |
| **Container** | Docker | 20.10+ |
| **Orchestration** | Docker Compose | 2.0+ |
| **API Testing** | Postman | Latest |
| **MQTT Broker** | HiveMQ Cloud | - |

---

## 12. API Endpoints

Xem chi tiết trong `openapi.yaml`. Tóm tắt:

| Endpoint | Method | Purpose | Consumer |
|----------|--------|---------|----------|
| `/` | GET | Service info | All |
| `/health` | GET | Health check (bắt buộc) | All |
| `/access/check` | POST | Check access permission | Core Business |
| `/access/logs/recent` | GET | Get recent logs | Core Business, Analytics |
| `/access/logs/{logId}` | GET | Get log detail | Core Business |
| `/access/sync` | POST | Sync logs with Core Business | Core Business |
| `/gates/{gateId}/status` | GET | Get gate status | Core Business |
| `/cards/{cardId}` | GET | Get card info | Core Business |

**Interactive API Docs:** `http://localhost:8000/docs` (Swagger UI)

---

## 13. Service Integration

### 13.1. Upstream (Input Sources)

- **Pi RFID Simulator** (MQTT)
  - Topic: `smart-campus/raw/access/rfid-uid`
  - Frequency: Every 10 seconds
  - Protocol: MQTTS/TLS (port 8883)

- **uid_whitelist.csv** (Static Data)
  - Format: CSV
  - Loaded at startup

### 13.2. Downstream (Consumers)

**Via MQTT (Event-driven):**
- Core Business Service
- Analytics Service  
- Notification Service (indirect via Core)

**Via REST API (Request-Response):**
- Core Business Service
- Analytics Service

Topic published: `smart-campus/events/access`

### 13.3. Core Business Integration

AccessGate **actively reports** access events to Core Business Service:

**Integration Pattern:**
```text
1. MQTT Event → Process → Publish to MQTT
2. Async: Report to Core Business (non-blocking)
```

**Core Business Client Features:**
- Async HTTP calls (non-blocking)
- Graceful degradation if Core unavailable
- Configurable timeout (default 5s)
- Can be disabled via environment variable

**Configuration:**
```bash
CORE_SERVICE_URL=http://core-business:8000
CORE_SERVICE_TIMEOUT=5.0
CORE_SERVICE_ENABLED=true
```

**Manual Sync Endpoint:**
When Core Business restarts, use `/access/sync` to re-sync recent logs:

```bash
curl -X POST http://localhost:8000/access/sync
```

Response:
```json
{
  "message": "Sync completed",
  "total_logs": 50,
  "synced": 48,
  "failed": 2,
  "core_business_url": "http://core-business:8000"
}
```

**Integration Benefits:**
- Real-time event reporting to Core Business
- Automatic retry on transient failures
- Manual sync capability for disaster recovery
- Zero impact on MQTT processing if Core unavailable

---

## 14. Quick Start

### 🚀 Chạy bằng Docker Compose (Khuyến nghị)

```bash
# Clone repository
git clone <repo-url>
cd access-gate

# Create .env from template
cp .env.example .env

# Build and run
docker compose up --build

# Hoặc dùng Makefile
make up-d
```

### ✅ Verify

```bash
# Health check
curl http://localhost:8000/health

# Hoặc dùng Makefile
make health
```

### 📖 Chi tiết

Xem hướng dẫn đầy đủ trong [RUN_COMPOSE.md](RUN_COMPOSE.md)

---

## 15. Testing

### Postman Collection

```bash
# Import vào Postman
File: tests/postman_collection.json

# Hoặc chạy với Newman
npm install -g newman
newman run tests/postman_collection.json \
  --environment tests/environment_local.json \
  --reporters cli,html \
  --reporter-html-export tests/newman_report.html
```

### MQTT Testing

Dùng **MQTT Explorer** để monitor messages:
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

---

## 16. Chuẩn bị Demo Day (Buổi 6)

### Checklist trước khi đến lớp

- [ ] Máy demo đã cài Docker và test chạy service
- [ ] Đã chạy thử `docker compose up` thành công
- [ ] `/health` endpoint trả về 200 OK
- [ ] Đã test với Postman collection
- [ ] Đã verify nhận được MQTT messages từ simulator
- [ ] File `.env` đã tạo từ `.env.example`
- [ ] Đã chụp screenshots và lưu logs
- [ ] Không commit file `.env` vào Git
- [ ] README và documentation đầy đủ

### Tại lớp (Demo Day)

1. Kết nối iPhone hotspot Product B
2. Lấy IP máy demo (dải `172.20.10.x`)
3. Công bố IP cho nhóm khác
4. Chạy: `docker compose up -d --build`
5. Test: `curl http://localhost:8000/health`
6. Verify nhóm Core Business gọi được: `http://<IP>:8000/health`
7. Demo tích hợp với Core Business

---

## 17. Liên hệ

**Nhóm B3 — Access Gate Service**

- **Team Lead:** [Tên]
- **Members:** [Danh sách]
- **Email:** team-access-gate@campus.local
- **Repository:** [GitHub URL]

**Giảng viên:**
- Ths. Lê Thái Bảo
- Email: [email]

---

## 18. License

Dự án này được phát triển cho mục đích học tập trong học phần FIT4110.

**MIT License** — Copyright © 2026 Nhóm B3

---

**Last Updated:** 2026-06-16  
**Version:** 1.0.0
