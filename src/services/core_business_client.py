"""
Core Business Client:
  - Gọi Core Business Service để report access events
  - Sync policies hoặc config (optional)
  - Timeout handling
"""
import httpx
import logging
import os
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class CoreBusinessClient:
    """HTTP client để gọi Core Business Service"""

    def __init__(self):
        self.base_url = os.getenv("CORE_SERVICE_URL", "http://core-business:8000")
        self.timeout = float(os.getenv("CORE_SERVICE_TIMEOUT", "5.0"))
        self.enabled = os.getenv("CORE_SERVICE_ENABLED", "true").lower() == "true"

    async def report_access_event(
        self,
        event_id: str,
        uid: str,
        access_result: str,
        door_id: str,
        student_id: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Report access event sang Core Business Service.
        Core Business có thể dùng để:
        - Apply business rules
        - Trigger notifications
        - Analytics aggregation
        """
        if not self.enabled:
            logger.debug("[Core Client] Core Business integration disabled")
            return None

        url = f"{self.base_url}/api/v1/events/access"
        payload = {
            "event_id": event_id,
            "uid": uid,
            "access_result": access_result,
            "door_id": door_id,
            "student_id": student_id,
            "source": "access-gate",
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    json=payload,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                logger.info(
                    f"[Core Client] Reported event {event_id} to Core Business: {response.status_code}"
                )
                return response.json()

        except httpx.TimeoutException:
            logger.warning(
                f"[Core Client] Timeout calling Core Business ({self.timeout}s)"
            )
            return None
        except httpx.HTTPStatusError as e:
            logger.error(
                f"[Core Client] Core Business returned error: {e.response.status_code}"
            )
            return None
        except httpx.RequestError as e:
            logger.error(f"[Core Client] Request error to Core Business: {e}")
            return None
        except Exception as e:
            logger.exception(f"[Core Client] Unexpected error: {e}")
            return None

    async def check_gate_policy(self, gate_id: str) -> Optional[Dict[str, Any]]:
        """
        Lấy policy của gate từ Core Business.
        Ví dụ: gate có đang active không, time restrictions, etc.
        """
        if not self.enabled:
            return None

        url = f"{self.base_url}/api/v1/policies/gates/{gate_id}"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=self.timeout)
                response.raise_for_status()
                logger.info(f"[Core Client] Got policy for gate {gate_id}")
                return response.json()

        except httpx.TimeoutException:
            logger.warning(f"[Core Client] Timeout getting gate policy")
            return None
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.warning(f"[Core Client] Gate {gate_id} not found in Core")
            else:
                logger.error(f"[Core Client] Error getting policy: {e.response.status_code}")
            return None
        except httpx.RequestError as e:
            logger.error(f"[Core Client] Request error: {e}")
            return None
        except Exception as e:
            logger.exception(f"[Core Client] Unexpected error: {e}")
            return None

    async def health_check(self) -> bool:
        """
        Kiểm tra Core Business Service có sống không.
        Dùng để verify integration trước khi report events.
        """
        if not self.enabled:
            return True  # Not required, consider healthy

        url = f"{self.base_url}/health"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=3.0)
                return response.status_code == 200
        except Exception as e:
            logger.warning(f"[Core Client] Core Business health check failed: {e}")
            return False


# Singleton instance
_core_client: Optional[CoreBusinessClient] = None


def get_core_client() -> CoreBusinessClient:
    """Get singleton instance of Core Business client"""
    global _core_client
    if _core_client is None:
        _core_client = CoreBusinessClient()
    return _core_client
