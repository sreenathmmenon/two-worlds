#!/bin/zsh
set -eu
cd "${0:A:h}"
if curl -fsS --max-time 2 http://127.0.0.1:8746/ready 2>/dev/null | grep -q '"ready": true'; then
 open http://127.0.0.1:8746/
 exit 0
fi
if ! test -x .venv/bin/python; then
 uv venv --python 3.12 .venv
 uv pip install --python .venv/bin/python -r requirements-mlx.txt
fi
.venv/bin/python fetch_model.py
exec .venv/bin/python server.py --open
