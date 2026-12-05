from pathlib import Path
import yaml


class PolicyStore:
    def __init__(self, policy_dir: Path):
        self.policy_dir = Path(policy_dir)

        self.allowed = self._load(
            self.policy_dir / "allowed-actions.yml"
        )

        self.denied = self._load(
            self.policy_dir / "denied-actions.yml"
        )

        self.rate_limits = self._load(
            self.policy_dir / "rate-limits.yml"
        )

    @staticmethod
    def _load(path: Path):
        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    def is_allowed(self, action_id: str) -> bool:
        denied = {
            item["id"]
            for item in self.denied.get("denied_actions", [])
        }

        if action_id in denied:
            return False

        allowed = {
            item["id"]
            for item in self.allowed.get("allowed_actions", [])
        }

        return action_id in allowed

    def requires_approval(self, action_id: str) -> bool:
        for item in self.allowed.get("allowed_actions", []):
            if item["id"] == action_id:
                return bool(item.get("requires_approval", False))

        return False
