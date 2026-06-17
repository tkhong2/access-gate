"""
REST endpoints theo openapi.txt:
  POST /access/check        → kiểm tra quyền truy cập
  GET  /access/logs/recent  → lấy log gần đây
  GET  /access/logs/{logId} → lấy log theo id
  POST /access/sync         → sync với Core Business (manual trigger)
"""
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from fastapi.security import HTTPBearer

from src.models.schemas import AccessCheckRequest, AccessLog
from src.services.whitelist import lookup_uid
from src.services.log_store import append_log, get_recent, get_by_id
from src.services.core_business_client import get_core_client

router = APIRouter(tags=["access"])
security = HTTPBearer(auto_error=False)


@router.post("/access/check")
def check_access(body: AccessCheckRequest):
    """
    Access Gate nhận cardId + gateId → quyết định ALLOW/DENY.
    cardId ở đây là UID dạng RFID (vd: 04:A1:B2:C3:D4:01).
    """
    student = lookup_uid(body.cardId)

    if student:
        status_log = "ALLOW"
        log = append_log(body.cardId, body.gateId, "IN", status_log)
        return {
            "decisionType": "ALLOW",
            "decisionId": str(uuid.uuid4()),
            "allow": True,
            "policyId": f"POLICY-{student['student_id']}",
            "studentInfo": student,
            "logId": log.logId,
            "expiresAt": None,
        }
    else:
        status_log = "DENY"
        log = append_log(body.cardId, body.gateId, "IN", status_log)
        return {
            "decisionType": "DENY",
            "decisionId": str(uuid.uuid4()),
            "allow": False,
            "reasonCode": "CARD_NOT_IN_WHITELIST",
            "logId": log.logId,
        }


@router.get("/access/logs/recent", response_model=list[AccessLog])
def get_recent_logs(limit: int = Query(default=10, ge=1, le=100)):
    return get_recent(limit)


@router.get("/access/logs/{log_id}", response_model=AccessLog)
def get_log_by_id(log_id: str):
    log = get_by_id(log_id)
    if not log:
        raise HTTPException(status_code=404, detail=f"Log {log_id} not found")
    return log


@router.post("/access/sync")
async def sync_with_core():
    """
    Manual trigger để sync recent logs với Core Business.
    Hữu ích khi Core Business restart hoặc cần re-sync data.
    """
    core_client = get_core_client()
    
    # Check Core Business health first
    is_healthy = await core_client.health_check()
    if not is_healthy:
        raise HTTPException(
            status_code=503,
            detail="Core Business Service is not available"
        )
    
    # Get recent logs
    recent_logs = get_recent(limit=50)
    synced_count = 0
    failed_count = 0
    
    # Send each log to Core Business
    for log in recent_logs:
        try:
            result = await core_client.report_access_event(
                event_id=log.logId,
                uid=log.cardId,
                access_result=log.status,
                door_id=log.gateId,
                student_id=None,  # We don't have this in log
            )
            if result:
                synced_count += 1
            else:
                failed_count += 1
        except Exception as e:
            failed_count += 1
            continue
    
    return {
        "message": "Sync completed",
        "total_logs": len(recent_logs),
        "synced": synced_count,
        "failed": failed_count,
        "core_business_url": core_client.base_url,
    }
