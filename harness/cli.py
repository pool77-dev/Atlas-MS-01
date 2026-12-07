"""Atlas Harness CLI: bounded runtime plus explicit human approval console."""
import argparse
import getpass
import json
import os
from pathlib import Path

from security.guardrails.approval_store import ApprovalStore
from security.guardrails.audit import AuditLogger

ROOT = Path('/home/atlas/atlas')
MAX_INPUT_BYTES = 1_048_576


def store_from_env():
    path = os.environ.get('ATLAS_APPROVAL_DB', str(ROOT / 'data/guardrails/approvals.sqlite3'))
    return ApprovalStore(path)


def _load_trusted_json(raw_path: str, trusted_dir: Path):
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ValueError('input_path_required')
    supplied = Path(raw_path).expanduser()
    candidate = supplied if supplied.is_absolute() else trusted_dir / supplied
    # Reject symlinks in every existing component before resolving the path.
    cursor = Path(candidate.anchor)
    for part in candidate.parts[1:]:
        cursor = cursor / part
        if cursor.is_symlink():
            raise PermissionError('symlink_input_denied')
    candidate = candidate.resolve(strict=True)
    root = trusted_dir.resolve(strict=True)
    if candidate != root and root not in candidate.parents:
        raise PermissionError('input_outside_trusted_directory')
    if not candidate.is_file() or candidate.is_symlink():
        raise ValueError('regular_non_symlink_json_required')
    if candidate.stat().st_size > MAX_INPUT_BYTES:
        raise ValueError('input_too_large')
    with candidate.open('r', encoding='utf-8') as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError('json_root_must_be_object')
    return value


def run_runtime(args):
    from harness.runtime import HarnessRuntime
    from harness.tool_registry import get_handlers

    contracts = ROOT / 'harness' / 'contracts'
    plans = ROOT / 'harness' / 'plans'
    agent = _load_trusted_json(args.agent, contracts)
    plan = _load_trusted_json(args.plan, plans)
    steps = plan.get('steps')
    if not isinstance(steps, list):
        raise ValueError('plan_must_contain_steps_array')

    handlers = get_handlers()
    allowed = (agent.get('agent', agent).get('tools') or {}).get('allowed', [])
    if not isinstance(allowed, list) or not all(isinstance(x, str) for x in allowed):
        raise ValueError('agent_allowed_tools_must_be_string_array')
    unavailable = sorted(set(allowed) - set(handlers))
    if unavailable:
        raise RuntimeError('No trusted handler registered for: ' + ', '.join(unavailable))

    redis_password = os.environ.get('REDIS_PASSWORD')
    if not redis_password:
        raise RuntimeError('REDIS_PASSWORD is missing; runtime refuses to start')
    runtime = HarnessRuntime(
        tool_handlers=handlers,
        approval_db=Path(os.environ.get('ATLAS_APPROVAL_DB', str(ROOT / 'data/guardrails/approvals.sqlite3'))),
        audit_dir=Path(os.environ.get('ATLAS_AUDIT_DIR', str(ROOT / 'security/guardrails/audit/logs'))),
        redis_host=os.environ.get('REDIS_HOST', 'atlas-redis-guardrails'),
        redis_port=int(os.environ.get('REDIS_PORT', '6379')),
        redis_password=redis_password,
    )
    try:
        result = runtime.run(
            agent, steps,
            principal=os.environ.get('ATLAS_PRINCIPAL', 'atlas-operator'),
            verifier=lambda output: isinstance(output, dict) and output.get('ok') is True,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get('status') == 'completed' else (3 if result.get('status') == 'pending_approval' else 1)
    finally:
        runtime.close()


def main():
    parser = argparse.ArgumentParser(description='Atlas Harness runtime and human approval console')
    sub = parser.add_subparsers(dest='command', required=True)

    run = sub.add_parser('run', help='Run one trusted JSON plan through Guardrails')
    run.add_argument('--agent', required=True, help='JSON contract inside harness/contracts')
    run.add_argument('--plan', required=True, help='JSON plan inside harness/plans')

    sub.add_parser('pending', help='List pending human approval requests')
    show = sub.add_parser('show', help='Show one approval request')
    show.add_argument('request_id')
    approve = sub.add_parser('approve', help='Approve one exact pending request')
    approve.add_argument('request_id')
    reject = sub.add_parser('reject', help='Reject one pending request')
    reject.add_argument('request_id')

    args = parser.parse_args()
    if args.command == 'run':
        return run_runtime(args)

    store = store_from_env()
    if args.command == 'pending':
        print(json.dumps(store.list_pending(), ensure_ascii=False, indent=2))
        return 0

    row = store.get(args.request_id)
    if not row:
        print('Request not found')
        return 1
    if args.command == 'show':
        row['payload'] = json.loads(row.pop('payload_json'))
        row.pop('payload_sha256', None)
        print(json.dumps(row, ensure_ascii=False, indent=2))
        return 0

    approver = os.environ.get('ATLAS_APPROVER') or getpass.getuser()
    audit_dir = Path(os.environ.get('ATLAS_AUDIT_DIR', str(ROOT / 'security/guardrails/audit/logs')))
    audit = AuditLogger(audit_dir)
    if args.command == 'approve':
        print('ACTION:', row['action'])
        print('TOOL:', row['tool'])
        print('PRINCIPAL:', row['principal'])
        print('PAYLOAD:', json.dumps(json.loads(row['payload_json']), ensure_ascii=False, indent=2))
        print('Approval is exact, one-time, and expires automatically.')
        if input(f'Type APPROVE {args.request_id[:8]} to authorize: ') != f'APPROVE {args.request_id[:8]}':
            print('Approval cancelled')
            return 2
        ok, reason = store.approve(args.request_id, approver)
    else:
        if input(f'Type REJECT {args.request_id[:8]} to reject: ') != f'REJECT {args.request_id[:8]}':
            print('Rejection cancelled')
            return 2
        ok, reason = store.reject(args.request_id, approver)

    audit.record(
        action='approval.decide', allowed=ok, reason=reason,
        source='atlas-human-approval',
        status='approved' if ok and args.command == 'approve' else 'rejected' if ok else 'decision_failed',
        tool=row['tool'], principal=approver,
    )
    print(reason)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
