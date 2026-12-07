from pathlib import Path
import yaml


class PolicyStore:
    """Loads the complete, file-based Atlas Guardrails policy set."""

    def __init__(self, policy_dir: Path):
        self.policy_dir = Path(policy_dir).expanduser().resolve()
        self.allowed = self._load("allowed-actions.yml")
        self.denied = self._load("denied-actions.yml")
        self.rate_limits = self._load("rate-limits.yml")
        self.path_policy = self._load("path-policy.yml")
        self.tool_policy = self._load("tool-policy.yml")

    def _load(self, filename):
        path = self.policy_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required policy file not found: {path}")
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        if not isinstance(data, dict):
            raise ValueError(f"Policy must be a YAML object: {path}")
        return data

    def is_allowed(self, action_id: str) -> bool:
        if not isinstance(action_id, str) or not action_id:
            return False
        denied = {
            item.get("id")
            for item in self.denied.get("denied_actions", [])
            if isinstance(item, dict)
        }
        if action_id in denied:
            return False
        allowed = {
            item.get("id")
            for item in self.allowed.get("allowed_actions", [])
            if isinstance(item, dict)
        }
        # Explicit default-deny; never infer permissions from tool declarations.
        return action_id in allowed

    def requires_approval(self, action_id: str) -> bool:
        for item in self.allowed.get("allowed_actions", []):
            if isinstance(item, dict) and item.get("id") == action_id:
                return bool(item.get("requires_approval", False))
        return False

    def get_tool(self, tool_name: str):
        tools = self.tool_policy.get("tools", {})
        return tools.get(tool_name) if isinstance(tools, dict) else None

    def allowed_paths_for(self, access: str):
        section = self.path_policy.get(access, {})
        if not isinstance(section, dict):
            return []
        return section.get("allowed", []) or []

    def denied_paths(self):
        return self.path_policy.get("denied", []) or []
