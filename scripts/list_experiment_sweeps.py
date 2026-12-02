"""List the stimulus types in one downloaded experiment.

A sweep is one recorded trial. Long Square trials hold a constant current for
one second. Their amplitudes and Allen spike counts are the practical index
for choosing a trace to reproduce.
"""

from __future__ import annotations

import argparse
from collections import Counter

from allensdk.core.nwb_data_set import NwbDataSet

from project_config import add_config_argument, experiment_path, use_config


def stimulus_name(metadata: dict) -> str:
    # Allen stores this field as bytes in the NWB file.
    name = metadata.get("aibs_stimulus_name") or b""
    if isinstance(name, bytes):
        return name.decode()
    return str(name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_config_argument(parser)
    parser.add_argument("cell")
    args = parser.parse_args()
    use_config(args.config)

    path = experiment_path(args.cell)
    if not path.exists():
        raise SystemExit(f"Missing {path}. Run scripts/download_experiment.py first.")
    experiment = NwbDataSet(str(path))
    sweep_numbers = experiment.get_sweep_numbers()
    print(f"{path.name}: {len(sweep_numbers)} sweeps")

    names: Counter[str] = Counter()
    long_squares = []
    for number in sweep_numbers:
        metadata = experiment.get_sweep_metadata(number)
        name = stimulus_name(metadata)
        names[name] += 1
        if name == "Long Square":
            long_squares.append(
                (
                    number,
                    metadata.get("aibs_stimulus_amplitude_pa"),
                    len(experiment.get_spike_times(number)),
                )
            )

    print("Stimulus types")
    for name, count in names.most_common():
        print(f"  {count:3}  {name}")
    print("Long Square: sweep, current (pA), recorded spikes")
    for number, amplitude, spike_count in long_squares:
        print(f"  {number:4}  {amplitude:8.1f}  {spike_count:4}")


if __name__ == "__main__":
    main()
