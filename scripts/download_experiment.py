"""Download the recorded electrophysiology file for one selected model.

Allen stores the experiment in Neurodata Without Borders (NWB) format. The
model download names that file in manifest.json but does not fetch it.
"""

from __future__ import annotations

import argparse

from allensdk.api.queries.biophysical_api import BiophysicalApi

from project_config import add_config_argument, cell_record, experiment_path, use_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_config_argument(parser)
    parser.add_argument("cell")
    args = parser.parse_args()
    use_config(args.config)

    destination = experiment_path(args.cell)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        print(f"Already present: {destination} ({destination.stat().st_size} bytes)")
        return

    model_id = cell_record(args.cell)["neuronal_model_id"]
    api = BiophysicalApi()
    stimulus_files = api.get_well_known_file_ids(model_id)["stimulus"]
    file_id, _filename = next(iter(stimulus_files.items()))
    url = api.construct_well_known_file_download_url(file_id)
    print(f"Downloading {args.cell} experiment to {destination}", flush=True)
    api.retrieve_file_over_http(url, str(destination))
    print(f"Ready: {destination.stat().st_size} bytes", flush=True)


if __name__ == "__main__":
    main()
