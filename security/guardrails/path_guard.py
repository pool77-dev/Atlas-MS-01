from pathlib import Path


class PathGuard:
    """Fail-closed path guard with deny precedence and resolved-path checks."""

    def __init__(self, allowed_paths, denied_paths=None):
        self.allowed_paths = [
            Path(p).expanduser().resolve()
            for p in (allowed_paths or [])
        ]
        self.denied_paths = [
            Path(p).expanduser().resolve()
            for p in (denied_paths or [])
        ]

    @staticmethod
    def _is_within(target_path, root):
        try:
            target_path.relative_to(root)
            return True
        except ValueError:
            return False

    def is_allowed(self, target):
        if not isinstance(target, (str, Path)) or not str(target).strip():
            return False
        try:
            target_path = Path(target).expanduser().resolve()
        except (OSError, RuntimeError, ValueError):
            return False

        # Denials always take precedence, including a denied parent directory.
        if any(self._is_within(target_path, root) for root in self.denied_paths):
            return False

        return any(
            self._is_within(target_path, root)
            for root in self.allowed_paths
        )
