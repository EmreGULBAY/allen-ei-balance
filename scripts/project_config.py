"""Paths and selected-cell settings shared by the analysis scripts.

The default config is config/models.yaml, the mouse pair. Point NEURO_CONFIG
or --config at human/config/models.yaml to run the human pair with the same
scripts. Downloaded files are not committed.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
_config_path = ROOT / "config" / "models.yaml"


def use_config(path: str | None = None) -> None:
    """Select the models.yaml this process should read."""
    global _config_path
    chosen = path or os.environ.get("NEURO_CONFIG")
    if not chosen:
        _config_path = ROOT / "config" / "models.yaml"
        return
    candidate = Path(chosen)
    if not candidate.is_absolute():
        candidate = ROOT / candidate
    if not candidate.exists():
        raise SystemExit(f"Missing config {candidate}")
    _config_path = candidate


def add_config_argument(parser) -> None:
    parser.add_argument(
        "--config",
        default=None,
        help="models.yaml to use. Defaults to NEURO_CONFIG, then config/models.yaml.",
    )


def load_config() -> dict:
    with _config_path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def data_dir() -> Path:
    return ROOT / load_config().get("paths", {}).get("data", "data")


def results_dir() -> Path:
    return ROOT / load_config().get("paths", {}).get("results", "results")


def experiment_yaml() -> Path:
    return ROOT / load_config().get("paths", {}).get("experiment", "config/experiment.yaml")


def cell_names() -> list[str]:
    config = load_config()
    if config.get("cell_names"):
        return list(config["cell_names"])
    return list(config["primary"])


def summary_cells() -> list[str]:
    config = load_config()
    if config.get("summary_cells"):
        return list(config["summary_cells"])
    return cell_names()


def cell_record(name: str) -> dict:
    """Return the primary block for a command-line cell name."""
    config = load_config()
    aliases = config.get("cell_names") or {}
    key = aliases.get(name, name)
    primary = config["primary"]
    if key not in primary:
        choices = ", ".join(aliases or primary)
        raise SystemExit(f"Choose a cell: {choices}")
    return primary[key]


def model_dir(name: str) -> Path:
    return data_dir() / "models" / str(cell_record(name)["neuronal_model_id"])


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
