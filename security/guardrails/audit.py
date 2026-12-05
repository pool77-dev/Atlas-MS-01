from datetime import datetime, timezone
from pathlib import Path
import json


class AuditLogger:
    def __init__(self, log_dir: Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def record(
        self,
        action: str,
        allowed: bool,
        reason: str,
        source: str = "atlas-guardrails",
    ):
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "action": action,
            "allowed": allowed,
            "reason": reason,
        }

        log_file = self.log_dir / "guardrails.jsonl"

        with log_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")

        return event
