import hashlib
import json
from datetime import datetime, timezone


def delivery_key(source_type: str, source_id: str, unit_id: str, profile_id: str) -> str:
    identity = json.dumps(
        [source_type, source_id, unit_id, profile_id],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


def get_delivery_record(
    manifest: dict,
    source_type: str,
    source_id: str,
    unit_id: str,
    profile_id: str,
) -> dict | None:
    ledger = manifest.get("delivery_ledger", {})
    if not isinstance(ledger, dict):
        return None
    record = ledger.get(delivery_key(source_type, source_id, unit_id, profile_id))
    return record if isinstance(record, dict) else None


def record_delivery(
    manifest: dict,
    source_type: str,
    source_id: str,
    unit_id: str,
    profile_id: str,
    status: str,
    post_id: str | None = None,
) -> None:
    if status not in {"queued", "unknown"}:
        raise ValueError("Only queued or unknown outcomes belong in the delivery ledger.")

    record = {
        "source_type": source_type,
        "source_id": source_id,
        "unit_id": unit_id,
        "channel_id": profile_id,
        "status": status,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    if post_id:
        record["post_id"] = str(post_id)

    manifest.setdefault("delivery_ledger", {})[
        delivery_key(source_type, source_id, unit_id, profile_id)
    ] = record
