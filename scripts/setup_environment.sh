#!/usr/bin/env bash
set -euo pipefail

VENV="${VENV:-$HOME/.venvs/allen-neuro}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install -r "$ROOT/requirements.txt"
"$VENV/bin/python" -m ipykernel install --user --name allen-neuro --display-name "Allen NEURON"
"$VENV/bin/python" -c 'from neuron import h; import allensdk; print("NEURON", h.nrnversion()); print("AllenSDK", allensdk.__version__)'
echo "Environment ready: $VENV"
echo "Activate it with: source \"$VENV/bin/activate\""
