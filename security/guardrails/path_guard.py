from pathlib import Path


class PathGuard:
    def __init__(self, allowed_paths):
        self.allowed_paths = [
            Path(path).expanduser().resolve()
            for path in allowed_paths
        ]

    def is_allowed(self, target):
        target_path = Path(target).expanduser().resolve()

        for allowed in self.allowed_paths:
            try:
                target_path.relative_to(allowed)
                return True
            except ValueError:
                continue

        return False
