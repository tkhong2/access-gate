"""
Load uid_whitelist.csv khi service khởi động.
Cung cấp hàm lookup UID → thông tin sinh viên.
"""
import csv
import logging
import os
from typing import Optional, Dict

logger = logging.getLogger(__name__)

# Dict: uid (lower) → {student_id, full_name, class_name}
_uid_map: Dict[str, dict] = {}


def load_whitelist(path: str = None) -> None:
    global _uid_map
    _uid_map = {}

    if path is None:
        path = os.getenv("UID_WHITELIST_PATH", "uid_whitelist.csv")

    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                uid_key = row["uid"].strip().lower()
                _uid_map[uid_key] = {
                    "student_id": row["student_id"].strip(),
                    "full_name": row["full_name"].strip(),
                    "class_name": row["class_name"].strip(),
                }
        logger.info(f"[Whitelist] Loaded {len(_uid_map)} UIDs from {path}")
    except FileNotFoundError:
        logger.error(f"[Whitelist] File not found: {path}")
    except Exception as e:
        logger.error(f"[Whitelist] Error loading: {e}")


def lookup_uid(uid: str) -> Optional[dict]:
    """Trả về dict sinh viên nếu UID hợp lệ, None nếu không."""
    return _uid_map.get(uid.strip().lower())


def get_all_uids() -> list:
    return list(_uid_map.keys())
