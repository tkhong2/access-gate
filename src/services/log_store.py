"""
In-memory store cho access logs.
Trong production có thể thay bằng PostgreSQL/SQLite.
"""
import uuid
from datetime import datetime, timezone
from typing import List, Optional
from src.models.schemas import AccessLog

_logs: List[AccessLog] = []


def append_log(
    card_id: str,
    gate_id: str,
    direction: str,
    status: str,           # ALLOW | DENY
    operator_note: Optional[str] = None,
) -> AccessLog:
    log = AccessLog(
        logId=str(uuid.uuid4()),
        cardId=card_id,
        gateId=gate_id,
        direction=direction.upper(),
        status=status.upper(),
        timestamp=datetime.now(timezone.utc).isoformat(),
        operatorNote=operator_note,
    )
    _logs.append(log)
    return log


def get_recent(limit: int = 10) -> List[AccessLog]:
    return list(reversed(_logs))[:limit]


def get_by_id(log_id: str) -> Optional[AccessLog]:
    for log in _logs:
        if log.logId == log_id:
            return log
    return None
