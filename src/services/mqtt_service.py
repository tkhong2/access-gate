"""
MQTT Service:
  - Subscribe: smart-campus/raw/access/rfid-uid
  - Xử lý UID → lookup whitelist
  - Publish: smart-campus/events/access
  - Report to Core Business (async)
"""
import ssl
import json
import uuid
import logging
import os
import asyncio
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from src.services.whitelist import lookup_uid
from src.services.log_store import append_log
from src.services.core_business_client import get_core_client
from src.models.schemas import AccessEvent, AccessResult

logger = logging.getLogger(__name__)

_client: mqtt.Client = None


# ── Callbacks ────────────────────────────────────────────────────────────────

def _on_connect(client, userdata, flags, reason_code, properties=None):
    topic_in = os.getenv("MQTT_TOPIC_INPUT", "smart-campus/raw/access/rfid-uid")
    if reason_code == 0:
        logger.info(f"[MQTT] Connected. Subscribing to {topic_in}")
        client.subscribe(topic_in, qos=1)
    else:
        logger.error(f"[MQTT] Connection failed: reason_code={reason_code}")


def _on_message(client, userdata, message):
    topic_out = os.getenv("MQTT_TOPIC_OUTPUT", "smart-campus/events/access")
    try:
        payload_str = message.payload.decode("utf-8")
        logger.info(f"[MQTT] Received on {message.topic}: {payload_str}")

        raw = json.loads(payload_str)

        # ── Validate bắt buộc ────────────────────────────────────────────────
        required_fields = ["event_id", "event_type", "timestamp", "uid", "door_id", "direction"]
        missing = [f for f in required_fields if f not in raw]
        if missing:
            logger.warning(f"[MQTT] Missing fields: {missing} — skipping")
            return

        uid = raw["uid"]
        student = lookup_uid(uid)

        if student:
            access_result = AccessResult.GRANTED
            reason = "uid_matched"
            status_log = "ALLOW"
        else:
            access_result = AccessResult.DENIED
            reason = "uid_not_found"
            status_log = "DENY"
            student = {"student_id": None, "full_name": None, "class_name": None}

        # ── Tạo event output ─────────────────────────────────────────────────
        event = AccessEvent(
            event_id=f"access-event-{uuid.uuid4().hex[:8]}",
            timestamp=datetime.now(timezone.utc).isoformat(),
            raw_event_id=raw["event_id"],
            uid=uid,
            student_id=student["student_id"],
            full_name=student["full_name"],
            class_name=student["class_name"],
            door_id=raw["door_id"],
            location=raw.get("location"),
            direction=raw["direction"],
            access_result=access_result,
            reason=reason,
        )

        # ── Ghi log ──────────────────────────────────────────────────────────
        append_log(
            card_id=uid,
            gate_id=raw["door_id"],
            direction=raw["direction"],
            status=status_log,
        )

        # ── Publish ──────────────────────────────────────────────────────────
        out_payload = event.model_dump_json()
        client.publish(topic_out, out_payload, qos=1)
        logger.info(f"[MQTT] Published → {topic_out}: result={access_result.value}, uid={uid}")

        # ── Report to Core Business (optional, best effort) ──────────────────
        # Note: MQTT callback runs in separate thread without event loop
        # Core Business reporting is optional and won't block MQTT processing
        try:
            _report_to_core_sync(event)
        except Exception as e:
            logger.debug(f"[Core Client] Skipped reporting (optional): {e}")

    except json.JSONDecodeError:
        logger.error("[MQTT] Invalid JSON payload")
    except Exception as e:
        logger.exception(f"[MQTT] Unexpected error: {e}")


def _report_to_core_sync(event: AccessEvent) -> None:
    """
    Report access event to Core Business Service (synchronous).
    This is called from MQTT callback which runs in a separate thread.
    Uses new event loop for the call.
    """
    if not os.getenv("CORE_SERVICE_ENABLED", "true").lower() == "true":
        return
    
    try:
        # Create new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            core_client = get_core_client()
            loop.run_until_complete(core_client.report_access_event(
                event_id=event.event_id,
                uid=event.uid,
                access_result=event.access_result.value,
                door_id=event.door_id,
                student_id=event.student_id,
            ))
        finally:
            loop.close()
    except Exception as e:
        # Log nhưng không crash service nếu Core Business không available
        logger.debug(f"[Core Client] Failed to report to Core Business: {e}")


def _on_disconnect(client, userdata, disconnect_flags, reason_code, properties=None):
    logger.warning(f"[MQTT] Disconnected: reason_code={reason_code}")


# ── Public API ───────────────────────────────────────────────────────────────

def start_mqtt() -> None:
    global _client

    host = os.getenv("MQTT_HOST", "f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud")
    port = int(os.getenv("MQTT_PORT", "8883"))
    username = os.getenv("MQTT_USERNAME", "DVKN2026")
    password = os.getenv("MQTT_PASSWORD", "ThaiBao12A@")

    _client = mqtt.Client(protocol=mqtt.MQTTv5)
    _client.username_pw_set(username, password)
    _client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)

    _client.on_connect = _on_connect
    _client.on_message = _on_message
    _client.on_disconnect = _on_disconnect

    try:
        _client.connect(host, port)
        _client.loop_start()          # chạy background thread
        logger.info(f"[MQTT] Connecting to {host}:{port} ...")
    except Exception as e:
        logger.error(f"[MQTT] Could not connect: {e}")


def stop_mqtt() -> None:
    if _client:
        _client.loop_stop()
        _client.disconnect()
        logger.info("[MQTT] Disconnected cleanly")
