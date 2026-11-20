"""Paths and selected-cell settings shared by the analysis scripts.

The repository stores cell IDs, not the downloaded Allen files. Every script
resolves its paths from the repository root so another machine can recreate
data/ and results/ locally.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "models.yaml"
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def cell_record(name: str) -> dict:
    """Return the config block for 'rbp4' or 'pvalb'."""
    config = load_config()
    try:
        return {"rbp4": config["primary"]["spiny"], "pvalb": config["primary"]["aspiny"]}[name]
    except KeyError as error:
        raise SystemExit("Choose a cell: rbp4 or pvalb") from error


def model_dir(name: str) -> Path:
    return DATA_DIR / "models" / str(cell_record(name)["neuronal_model_id"])


def experiment_path(name: str) -> Path:
    """Return the NWB recording named in the downloaded model manifest."""
    manifest_path = model_dir(name) / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit(
            f"No model manifest in {model_dir(name)}. "
            "Download the model before the experiment file."
        )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for entry in manifest["manifest"]:
        if entry.get("key") == "stimulus_path":
            return model_dir(name) / entry["spec"]
    raise SystemExit(f"{manifest_path} does not name a stimulus file.")
