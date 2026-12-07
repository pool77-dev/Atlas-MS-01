"""Fail-closed, read-only tool handlers for the first Harness activation."""
from pathlib import Path

ROOT = Path('/home/atlas/atlas')
PROJECT_ROOTS = (ROOT / 'projects', ROOT / 'public')
MAX_READ_BYTES = 1_048_576


def _safe_file(raw_path: str) -> Path:
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ValueError('path_required')
    candidate = Path(raw_path).expanduser()
    # Reject symlinks in every existing component, including the final file.
    absolute = candidate if candidate.is_absolute() else ROOT / candidate
    cursor = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        cursor = cursor / part
        if cursor.is_symlink():
            raise PermissionError('symlink_path_denied')
    resolved = absolute.resolve(strict=True)
    if not any(resolved == root or root in resolved.parents for root in PROJECT_ROOTS):
        raise PermissionError('path_outside_project_roots')
    if not resolved.is_file():
        raise ValueError('regular_file_required')
    if resolved.stat().st_size > MAX_READ_BYTES:
        raise ValueError('file_too_large')
    return resolved


def read_project_file(payload: dict) -> dict:
    if not isinstance(payload, dict) or set(payload) != {'path'}:
        return {'ok': False, 'error': 'invalid_payload'}
    try:
        path = _safe_file(payload['path'])
        content = path.read_text(encoding='utf-8')
        return {'ok': True, 'path': str(path.relative_to(ROOT)), 'content': content}
    except Exception as exc:
        return {'ok': False, 'error': type(exc).__name__}


def get_handlers() -> dict:
    # No write, shell, network, secrets, or arbitrary filesystem handlers are
    # registered in this first activation. Unknown policy tools fail closed.
    return {'read_project_file': read_project_file}
