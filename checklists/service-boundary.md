# Service Boundary — Access Gate Service

## 1. Vai trò trong hệ thống

**Access Gate Service** là service xử lý kiểm soát ra/vào trong Smart Campus Operations Platform. Service nhận dữ liệu quẹt thẻ RFID từ thiết bị thực tế (qua MQTT), đối chiếu với danh sách whitelist, sau đó publish kết quả xử lý và cung cấp REST API cho các service khác.

---

## 2. Service Boundary Diagram

```text
┌────────────────────────────────────────────────────────────────────┐
│                         EXTERNAL ACTORS                             │
└────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ UID RFID events (MQTT)
                                  ▼
            ┌──────────────────────────────────────────┐
            │  Pi RFID Simulator (Giảng viên vận hành) │
            │  Topic: smart-campus/raw/access/rfid-uid │
            └──────────────────────────────────────────┘
                                  │
                                  │ MQTTS/TLS (8883)
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      ACCESS GATE SERVICE                            │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  MQTT Subscriber                                           │   │
│  │  - Subscribe: smart-campus/raw/access/rfid-uid            │   │
│  │  - Validate payload                                        │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  UID Validation Engine                                      │   │
│  │  - Load uid_whitelist.csv at startup                       │   │
│  │  - Lookup UID → Student Info                               │   │
│  │  - Decision: GRANTED / DENIED                              │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  Event Publisher                                            │   │
│  │  - Publish: smart-campus/events/access                     │   │
│  │  - Include: student info, result, reason                   │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  REST API (FastAPI)                                         │   │
│  │  - /health                                                  │   │
│  │  - /access/check (for Core Business)                       │   │
│  │  - /access/logs/recent (for Analytics/Audit)               │   │
│  │  - /access/sync (manual sync with Core)                    │   │
│  │  - /gates/{gateId}/status                                  │   │
│  │  - /cards/{cardId}                                          │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  Log Store (In-memory)                                      │   │
│  │  - Store all access events (ALLOW/DENY)                    │   │
│  │  - Provide recent logs API                                 │   │
│  └────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │  Core Business Client (Async)                               │   │
│  │  - Report events to Core Business                          │   │
│  │  - Non-blocking, graceful degradation                      │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ MQTT publish
                                  ▼
            ┌──────────────────────────────────────────┐
            │         HiveMQ Cloud Broker              │
            │  Topic: smart-campus/events/access       │
            └──────────────────────────────────────────┘
                                  │
                   ┌──────────────┼──────────────┐
                   │              │              │
                   ▼              ▼              ▼
        ┌────────────────┐ ┌─────────────┐ ┌──────────────┐
        │ Core Business  │ │ Analytics   │ │ Notification │
        │ Service        │ │ Service     │ │ Service      │
        └────────────────┘ └─────────────┘ └──────────────┘
                   │                              ▲
                   │ REST API (audit, query)      │
                   ▼                              │
        ┌─────────────────────────────┐          │
        │ Access Gate REST API        │          │
        │ - GET /access/logs/recent   │          │
        │ - POST /access/check        │          │
        │ - POST /access/sync         │          │
        └─────────────────────────────┘          │
                   │                              │
                   │ Async Report Events          │
                   │ POST /api/v1/events/access   │
                   └──────────────────────────────┘
```

---

## 3. Input — Nhận gì?

### 3.1. MQTT Input (Từ Pi RFID Simulator)

**Topic:** `smart-campus/raw/access/rfid-uid`  
**Protocol:** MQTTS over TLS (port 8883)  
**QoS:** 1 (At least once delivery)  
**Frequency:** Mỗi 10 giây một event

**Payload Schema:**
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

### 3.2. REST API Input (Từ Core Business)

**Endpoint:** `POST /access/check`  
**Purpose:** Core Business kiểm tra quyền truy cập real-time

**Request Schema:**
```json
{
  "cardId": "04:A1:B2:C3:D4:03",
  "gateId": "gate-a",
  "timestamp": "2026-06-16T10:30:00Z"
}
```

### 3.3. Data Source

**File:** `uid_whitelist.csv`  
**Format:** CSV  
**Loaded:** At service startup  
**Structure:**
```csv
student_id,full_name,class_name,uid
SV001,Nguyen Van An,CNTT-K19,04:A1:B2:C3:D4:01
SV003,Le Minh Cuong,CNTT-K19,04:A1:B2:C3:D4:03
...
```

---

## 4. Output — Trả gì?

### 4.1. MQTT Output (Publish processed events)

**Topic:** `smart-campus/events/access`  
**QoS:** 1  
**Consumers:** Core Business, Analytics, Notification

**Payload khi GRANTED:**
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

**Payload khi DENIED:**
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

### 4.2. REST API Output

**Endpoint:** `POST /access/check`  
**Response (ALLOW):**
```json
{
  "decisionType": "ALLOW",
  "decisionId": "550e8400-e29b-41d4-a716-446655440000",
  "allow": true,
  "policyId": "POLICY-SV003",
  "studentInfo": {
    "student_id": "SV003",
    "full_name": "Le Minh Cuong",
    "class_name": "CNTT-K19"
  },
  "logId": "c9a8b7d6-e5f4-3210-9876-543210fedcba",
  "expiresAt": null
}
```

**Response (DENY):**
```json
{
  "decisionType": "DENY",
  "decisionId": "660e8400-e29b-41d4-a716-446655440001",
  "allow": false,
  "reasonCode": "CARD_NOT_IN_WHITELIST",
  "logId": "d1b2c3e4-f5a6-7890-abcd-ef1234567890"
}
```

---

## 5. Upstream Dependencies — Gọi ai?

Access Gate Service gọi **Core Business Service** để report access events:

| Service | Endpoint | Purpose | Async/Sync |
|---------|----------|---------|------------|
| **Core Business** | `POST /api/v1/events/access` | Report access events (ALLOW/DENY) | Async (non-blocking) |
| **Core Business** | `GET /api/v1/policies/gates/{gateId}` | Get gate policy (optional) | Async |
| **Core Business** | `GET /health` | Health check | Async |

**Integration Pattern:**
- Access Gate processes MQTT events → publishes to MQTT → **asynchronously reports to Core Business**
- Core Business integration is **optional** (can be disabled via `CORE_SERVICE_ENABLED=false`)
- If Core Business unavailable, Access Gate logs warning but continues operating
- Manual sync endpoint `/access/sync` available for re-syncing logs when Core restarts

**Configuration:**
```bash
CORE_SERVICE_URL=http://core-business:8000
CORE_SERVICE_TIMEOUT=5.0
CORE_SERVICE_ENABLED=true
```

**Dependencies Overview:**
- MQTT events từ Pi RFID Simulator (external actor)
- Static whitelist file (`uid_whitelist.csv`)
- Core Business Service (upstream REST API, optional)

---

## 6. Downstream Dependencies — Ai gọi mình?

### 6.1. MQTT Subscribers (Event-driven)

| Service | Subscribe Topic | Purpose |
|---------|----------------|---------|
| **Core Business** | `smart-campus/events/access` | Nhận events để áp dụng business rules, tạo alerts |
| **Analytics** | `smart-campus/events/access` | Tổng hợp thống kê lượt ra/vào, phát hiện pattern |
| **Notification** | `smart-campus/events/access` (gián tiếp qua Core) | Gửi thông báo khi có event bất thường |

### 6.2. REST API Consumers

| Service | Endpoint | Purpose |
|---------|----------|---------|
| **Core Business** | `POST /access/check` | Kiểm tra quyền truy cập real-time khi cần validate |
| **Core Business** | `GET /access/logs/recent` | Audit trail, dispute resolution |
| **Analytics** | `GET /access/logs/recent` | Historical data analysis |
| **Core Business** | `GET /gates/{gateId}/status` | Kiểm tra gate availability |
| **Core Business** | `GET /cards/{cardId}` | Tra cứu thông tin chủ thẻ |

---

## 7. Data Owner

**Access Gate Service** sở hữu và quản lý:

1. **Access Logs**
   - Mỗi event quẹt thẻ (ALLOW/DENY) được ghi log
   - Log bao gồm: logId, cardId, gateId, direction, status, timestamp
   - Lưu trữ in-memory (trong demo), production có thể dùng PostgreSQL

2. **UID Whitelist Mapping**
   - Mapping từ UID → Student Info
   - Source of truth: `uid_whitelist.csv` (do giảng viên cung cấp)
   - Reload khi service restart

3. **Gate Status** (mock data)
   - Trạng thái các gate: OPEN, CLOSED, MAINTENANCE
   - Trong demo: hard-coded, production: sync từ IoT gateway

**Lưu ý:** Access Gate **KHÔNG** sở hữu:
- Thông tin sinh viên chi tiết (chỉ cache từ whitelist)
- Business rules về quyền truy cập (thuộc Core Business)
- Analytics metrics (thuộc Analytics Service)

---

## 8. Service Contract Summary

| Aspect | Detail |
|--------|--------|
| **Service Name** | Access Gate |
| **Team** | Nhóm B3 |
| **Product** | Product B |
| **Technology** | Python 3.11 + FastAPI + Paho MQTT |
| **Port (REST)** | 8000 |
| **MQTT Input** | `smart-campus/raw/access/rfid-uid` |
| **MQTT Output** | `smart-campus/events/access` |
| **OpenAPI Spec** | `openapi.yaml` |
| **Docker Support** | ✅ Dockerfile + docker-compose.yml |
| **Health Check** | `GET /health` (mandatory) |

---

## 9. Error Handling

Access Gate xử lý các trường hợp lỗi:

### 9.1. MQTT Connection Issues
- **Scenario:** HiveMQ không khả dụng hoặc mất kết nối
- **Handling:** Auto-reconnect với exponential backoff, log error
- **Impact:** Không nhận được events mới, nhưng REST API vẫn hoạt động

### 9.2. Invalid MQTT Payload
- **Scenario:** Payload thiếu field bắt buộc hoặc invalid JSON
- **Handling:** Log warning, skip message, không crash service
- **Impact:** Event đó bị bỏ qua, không ảnh hưởng events khác

### 9.3. Whitelist File Missing
- **Scenario:** `uid_whitelist.csv` không tồn tại khi service khởi động
- **Handling:** Log error, service vẫn start nhưng mọi UID sẽ bị DENY
- **Impact:** Không có UID nào được phép

### 9.4. REST API Timeout
- **Scenario:** Core Business gọi `/access/check` nhưng service quá tải
- **Handling:** FastAPI timeout default (30s), trả 503 nếu không kịp
- **Impact:** Core Business cần retry hoặc fallback

---

## 10. Performance Characteristics

| Metric | Target | Notes |
|--------|--------|-------|
| MQTT Event Processing | < 100ms per event | From receive to publish |
| REST API Latency | < 200ms (p95) | `/access/check` endpoint |
| Whitelist Lookup | O(1) | In-memory dict |
| Throughput | ~100 events/second | Limited by MQTT QoS 1 |
| Memory Usage | < 512MB | In-memory log storage grows over time |
| Startup Time | < 5 seconds | Load whitelist + connect MQTT |

---

## 11. Security Considerations

1. **MQTT Credentials:** Stored in `.env`, not committed to Git
2. **TLS/SSL:** All MQTT traffic encrypted (port 8883)
3. **REST API:** Bearer token support (optional in demo)
4. **Input Validation:** Validate all MQTT payloads before processing
5. **Log PII:** UIDs are logged, comply with data protection policies
6. **Rate Limiting:** Not implemented in demo, required for production

---

## 12. Future Enhancements

- [ ] Persistent log storage (PostgreSQL/SQLite)
- [ ] Real-time gate status sync from IoT devices
- [ ] Dynamic whitelist reload without restart
- [ ] Advanced access rules (time-based, location-based)
- [ ] Duplicate detection (same card multiple swipes in short time)
- [ ] Integration with biometric systems
- [ ] Webhook notifications for critical events

---

**Document Version:** 1.0.0  
**Last Updated:** 2026-06-16  
**Maintained By:** Nhóm B3 — Access Gate Service
