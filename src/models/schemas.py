from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class Direction(str, Enum):
    IN = "in"
    OUT = "out"


class AccessResult(str, Enum):
    GRANTED = "granted"
    DENIED = "denied"


class GateStatus(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    MAINTENANCE = "MAINTENANCE"


class CardStatus(str, Enum):
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"
    EXPIRED = "EXPIRED"


# ── Raw RFID event from HiveMQ ──────────────────────────────────────────────
class RawRfidEvent(BaseModel):
    event_id: str
    event_type: str
    source_service: str
    device_id: Optional[str] = None
    timestamp: str
    uid: str
    door_id: str
    location: Optional[str] = None
    direction: str


# ── Processed access event published to smart-campus/events/access ──────────
class AccessEvent(BaseModel):
    event_id: str
    event_type: str = "access.swipe.processed"
    source_service: str = "team-gate"
    timestamp: str
    raw_event_id: str
    uid: str
    student_id: Optional[str] = None
    full_name: Optional[str] = None
    class_name: Optional[str] = None
    door_id: str
    location: Optional[str] = None
    direction: str
    access_result: AccessResult
    reason: str


# ── REST API schemas (theo openapi.txt) ─────────────────────────────────────
class AccessCheckRequest(BaseModel):
    cardId: str
    gateId: str
    timestamp: Optional[datetime] = None


class AccessLog(BaseModel):
    logId: str
    cardId: str
    gateId: str
    direction: str          # IN | OUT
    status: str             # ALLOW | DENY
    timestamp: str
    operatorNote: Optional[str] = None


class CardInfo(BaseModel):
    cardId: str
    ownerName: str
    cardStatus: CardStatus
    expiresAt: Optional[str] = None


class GateStatusModel(BaseModel):
    gateId: str
    status: GateStatus
    lastUpdated: Optional[str] = None


class HealthStatus(BaseModel):
    status: str = "OK"
    service: str = "access-gate"
    version: str = "1.0.0"
    timestamp: str
