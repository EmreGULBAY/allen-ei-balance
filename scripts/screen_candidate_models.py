"""Download the Allen biophysical-model catalog and write a local candidate table.

The output is data/selection/mouse_biophysical_candidates.csv. That directory is
not committed. Run this only to inspect or replace the cells in config/models.yaml.
The public Allen RMA API is the only dependency, so the project environment is
optional.
"""

from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

API = "http://api.brain-map.org/api/v2/data/query.json"
ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "selection"


def rma(criteria: str, num_rows: int = 2000, start_row: int = 0) -> dict:
    params = urllib.parse.urlencode(
        {"criteria": criteria, "num_rows": num_rows, "start_row": start_row}
    )
    with urllib.request.urlopen(f"{API}?{params}", timeout=120) as response:
        payload = json.load(response)
    if not payload.get("success"):
        raise RuntimeError(payload.get("msg"))
    return payload


def fetch_all(criteria: str, page_size: int = 2000) -> list[dict]:
    rows: list[dict] = []
    start = 0
    total = None
    while total is None or start < total:
        payload = rma(criteria, num_rows=page_size, start_row=start)
        total = int(payload["total_rows"])
        batch = payload["msg"]
        if not batch:
            break
        rows.extend(batch)
        start += len(batch)
    return rows


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    templates = fetch_all(
        "model::NeuronalModelTemplate,rma::criteria,[name$il'*iophys*']"
    )
    print("Biophysical-like templates:")
    for template in templates:
        print(f"  {template['id']}: {template['name']}")

    # Every all-active model in this database also has a perisomatic model, so
    # this filter keeps the cells without dropping the all-active subset. The
    # joined table has one row per model, not one row per neuron.
    specimens = fetch_all(
        "model::ApiCellTypesSpecimenDetail,"
        "rma::criteria,[donor__species$eq'Mus musculus']"
        "[nr__reconstruction_type$in'full','dendrite-only']"
        "[m__biophys_perisomatic$gt0],"
        "rma::options[num_rows$eq2000]"
    )
    by_id = {int(row["specimen__id"]): row for row in specimens}
    print(f"Mouse reconstructed specimens with a perisomatic model: {len(by_id)}")

    models = fetch_all(
        "model::NeuronalModel,"
        "rma::criteria,neuronal_model_template[name$il'*Biophysical*'],"
        "rma::include,neuronal_model_template"
    )
    print(f"Biophysical neuronal models returned: {len(models)}")

    wanted = [
        "line_name",
        "structure__acronym",
        "structure__layer",
        "tag__dendrite_type",
        "tag__apical",
        "nr__reconstruction_type",
        "ef__threshold_i_long_square",
        "ef__ri",
        "ef__f_i_curve_slope",
    ]
    shortlist = []
    for model in models:
        # The specimen table names this column specimen__id. The model record
        # names it specimen_id. Using the specimen-table name here would blank
        # the ID after the dictionary merge below.
        specimen_id = int(model["specimen_id"])
        specimen = by_id.get(specimen_id)
        if specimen is None:
            continue
        template = model.get("neuronal_model_template") or {}
        shortlist.append(
            {
                "neuronal_model_id": model["id"],
                "specimen_id": specimen_id,
                "model_name": template.get("name", ""),
                **{key: specimen.get(key) for key in wanted},
                "cell_url": f"https://celltypes.brain-map.org/mouse/experiment/electrophysiology/{specimen_id}",
            }
        )

    shortlist.sort(
        key=lambda row: (
            row["structure__acronym"] or "",
            row["structure__layer"] or "",
            row["tag__dendrite_type"] or "",
            row["neuronal_model_id"],
        )
    )
    csv_path = OUT_DIR / "mouse_biophysical_candidates.csv"
    json_path = OUT_DIR / "mouse_biophysical_candidates.json"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(shortlist[0].keys()))
        writer.writeheader()
        writer.writerows(shortlist)
    json_path.write_text(json.dumps(shortlist, indent=2), encoding="utf-8")

    print(f"Joined mouse candidates: {len(shortlist)}")
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main()
