"""
GET /gates/{gateId}/status  → trạng thái gate
GET /cards/{cardId}         → thông tin card/UID
"""
from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone
from src.models.schemas import GateStatusModel, GateStatus, CardInfo, CardStatus
from src.services.whitelist import lookup_uid

router = APIRouter()

# Mock gate registry (production: lưu DB)
_GATES = {
    "gate-a": {"status": GateStatus.OPEN},
    "gate-b": {"status": GateStatus.CLOSED},
    "GATE-01": {"status": GateStatus.OPEN},
    "GATE-02": {"status": GateStatus.MAINTENANCE},
}


@router.get("/gates/{gate_id}/status", response_model=GateStatusModel, tags=["gates"])
def get_gate_status(gate_id: str):
    gate = _GATES.get(gate_id) or _GATES.get(gate_id.lower())
    if not gate:
        raise HTTPException(status_code=404, detail=f"Gate {gate_id} not found")
    return GateStatusModel(
        gateId=gate_id,
        status=gate["status"],
        lastUpdated=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/cards/{card_id}", response_model=CardInfo, tags=["cards"])
def get_card_info(card_id: str):
    """
    cardId là UID dạng 04:A1:B2:C3:D4:01.
    Tra cứu trong whitelist để trả về thông tin chủ thẻ.
    """
    student = lookup_uid(card_id)
    if not student:
        raise HTTPException(status_code=404, detail=f"Card {card_id} not found in whitelist")
    return CardInfo(
        cardId=card_id,
        ownerName=student["full_name"],
        cardStatus=CardStatus.ACTIVE,
        expiresAt=None,
    )
