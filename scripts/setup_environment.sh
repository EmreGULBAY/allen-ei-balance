#!/usr/bin/env bash
set -euo pipefail

VENV="${VENV:-$HOME/.venvs/allen-neuro}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# allensdk 2.16.2 and NEURON 8.2.6 only install on Python 3.8-3.11.
# Set PYTHON to override the interpreter, e.g. PYTHON=python3.11.
if [[ -z "${PYTHON:-}" ]]; then
    for candidate in python3.10 python3.11; do
        if command -v "$candidate" >/dev/null 2>&1; then
            PYTHON="$candidate"
            break
        fi
    done
fi
if [[ -z "${PYTHON:-}" ]]; then
    echo "error: python3.10 or python3.11 not found. Install one, or set PYTHON=/path/to/python." >&2
    exit 1
fi
if ! "$PYTHON" -c 'import sys; sys.exit(not ((3, 8) <= sys.version_info[:2] <= (3, 11)))'; then
    echo "error: $PYTHON is $("$PYTHON" -V 2>&1); this environment needs Python 3.8-3.11." >&2
    exit 1
fi

# python -m venv keeps the interpreter of an existing venv, so refuse to reuse one built on the wrong Python.
want="$("$PYTHON" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
if [[ -x "$VENV/bin/python" ]]; then
    have="$("$VENV/bin/python" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo unknown)"
    if [[ "$have" != "$want" ]]; then
        echo "error: $VENV uses Python $have, not $want. Remove it (rm -rf \"$VENV\") and rerun." >&2
        exit 1
    fi
fi

"$PYTHON" -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install -r "$ROOT/requirements.txt"
"$VENV/bin/python" -m ipykernel install --user --name allen-neuro --display-name "Allen NEURON"
"$VENV/bin/python" -c 'from neuron import h; import allensdk; print("NEURON", h.nrnversion()); print("AllenSDK", allensdk.__version__)'
echo "Environment ready: $VENV"
echo "Activate it with: source \"$VENV/bin/activate\""
echo "To record the exact versions installed: \"$VENV/bin/python\" -m pip freeze > \"$ROOT/requirements.lock\""
