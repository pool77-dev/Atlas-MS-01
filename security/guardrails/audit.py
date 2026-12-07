from datetime import datetime, timezone
from pathlib import Path
import json
import os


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
        status: str = None,
        tool: str = None,
        principal: str = None,
    ):
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "action": action,
            "allowed": bool(allowed),
            "status": status or ("authorized" if allowed else "denied"),
            "reason": reason,
        }
        if tool is not None:
            event["tool"] = tool
        if principal is not None:
            event["principal"] = principal

        log_file = self.log_dir / "guardrails.jsonl"
        fd = os.open(log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False, allow_nan=False) + "\n")
            f.flush()
        try:
            os.chmod(log_file, 0o600)
        except OSError:
            pass
        return event
