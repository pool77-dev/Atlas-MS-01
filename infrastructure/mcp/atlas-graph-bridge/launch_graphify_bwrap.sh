#!/usr/bin/env bash
set -euo pipefail

VENV="/home/atlas/.local/share/pipx/venvs/graphifyy"
GRAPH="/home/atlas/atlas/graphify-out"

test -x "$VENV/bin/python"
test -f "$VENV/bin/graphify-mcp"
test -f "$GRAPH/graph.json"
command -v bwrap >/dev/null 2>&1

exec bwrap \
  --die-with-parent \
  --new-session \
  --unshare-net \
  --ro-bind /usr /usr \
  --ro-bind /etc /etc \
  --ro-bind /lib /lib \
  --ro-bind /lib64 /lib64 \
  --ro-bind "$VENV" /opt/graphifyy \
  --ro-bind "$GRAPH" /graph \
  --proc /proc \
  --dev /dev \
  --tmpfs /tmp \
  --chdir /graph \
  --setenv HOME /tmp \
  --setenv PATH /opt/graphifyy/bin:/usr/bin:/bin \
  --setenv PYTHONDONTWRITEBYTECODE 1 \
  /opt/graphifyy/bin/python \
  /opt/graphifyy/bin/graphify-mcp \
  --transport stdio \
  --graph /graph/graph.json
