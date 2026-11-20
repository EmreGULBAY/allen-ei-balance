"""Replay one recorded current in its Allen model and compare the spikes.

The model receives the recorded current waveform, including the baseline and
the brief electrode test pulse. Allen's fit file stores a junction potential
of -14 mV. Subtracting that value from the model voltage puts it in the same
frame as the recorded trace.
"""

from __future__ import annotations

import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from allensdk.core.nwb_data_set import NwbDataSet

from project_config import RESULTS_DIR, cell_record, experiment_path, load_config, model_dir


def count_spikes(voltage_mv: np.ndarray, threshold_mv: float) -> int:
    spikes = 0
    was_below = True
    for millivolts in voltage_mv:
        is_above = millivolts >= threshold_mv
        if is_above and was_below:
            spikes += 1
        was_below = not is_above
    return spikes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cell", choices=["rbp4", "pvalb"])
    parser.add_argument(
        "--sweep",
        type=int,
        default=None,
        help="Sweep number. Defaults to comparison_sweep in config/models.yaml.",
    )
    args = parser.parse_args()

    record = cell_record(args.cell)
    sweep = args.sweep if args.sweep is not None else record.get("comparison_sweep")
    if sweep is None:
        raise SystemExit(f"config/models.yaml has no comparison_sweep for {args.cell}.")
    nwb_path = experiment_path(args.cell)
    if not nwb_path.exists():
        raise SystemExit(f"Missing {nwb_path}. Run scripts/download_experiment.py first.")

    directory = model_dir(args.cell)
    os.chdir(directory)
    from allensdk.model.biophys_sim.config import Config
    from allensdk.model.biophysical.utils import create_utils

    description = Config().load(str(directory / "manifest.json"))
    description.update_data({"axon_type": "stub"}, "biophys")
    description.fix_unary_sections(
        ["passive", "axon_morph,", "conditions", "fitting"]
    )
    utils = create_utils(description)
    neuron = utils.h
    utils.generate_morphology(description.manifest.get_path("MORPHOLOGY"))
    utils.load_cell_parameters()
    # setup_iclamp converts the recorded current from amperes to nanoamps and
    # plays the whole sweep into the soma.
    utils.setup_iclamp(str(nwb_path), sweep=sweep)

    model_voltage = neuron.Vector().record(neuron.soma[0](0.5)._ref_v)
    model_time = neuron.Vector().record(neuron._ref_t)
    print(
        f"{args.cell} sweep {sweep}: celsius={neuron.celsius:g} "
        f"v_init={neuron.v_init:g} tstop_ms={neuron.tstop:g}",
        flush=True,
    )
    neuron.finitialize()
    neuron.run()

    junction_mv = float(description.data["fitting"][0]["junction_potential"])
    model_time_ms = np.asarray(model_time, dtype=float)
    model_mv = np.asarray(model_voltage, dtype=float)
    model_in_recording_frame_mv = model_mv - junction_mv

    experiment = NwbDataSet(str(nwb_path))
    recorded = experiment.get_sweep(sweep)
    recorded_time_ms = (
        np.arange(len(recorded["response"])) * 1000.0 / recorded["sampling_rate"]
    )
    recorded_mv = np.asarray(recorded["response"], dtype=float) * 1000.0
    stimulus_pa = np.asarray(recorded["stimulus"], dtype=float) * 1.0e12
    allen_spikes = len(experiment.get_spike_times(sweep))
    threshold = load_config()["firing_check"]["spike_threshold_mV"]
    recorded_spikes = count_spikes(recorded_mv, threshold)
    model_spikes = count_spikes(model_in_recording_frame_mv, threshold)
    print(
        f"junction_mV={junction_mv:g} allen_spikes={allen_spikes} "
        f"recorded_spikes={recorded_spikes} model_spikes={model_spikes}",
        flush=True,
    )
    print(
        f"recorded_start_mV={recorded_mv[0]:.2f} model_start_mV={model_mv[0]:.2f} "
        f"model_shifted_start_mV={model_in_recording_frame_mv[0]:.2f}",
        flush=True,
    )

    output_dir = RESULTS_DIR / "recordings"
    output_dir.mkdir(parents=True, exist_ok=True)
    figure_path = output_dir / f"{args.cell}_sweep{sweep}_comparison.png"
    figure, axes = plt.subplots(2, 1, sharex=True, figsize=(8, 5))
    axes[0].plot(recorded_time_ms, stimulus_pa, color="black", linewidth=0.8)
    axes[0].set_ylabel("Current (pA)")
    axes[0].set_title(
        f"{record['line_name']} specimen {record['specimen_id']}, sweep {sweep}"
    )
    axes[1].plot(recorded_time_ms, recorded_mv, color="black", linewidth=0.6, label="Recorded")
    axes[1].plot(
        model_time_ms,
        model_in_recording_frame_mv,
        color="tab:blue",
        linewidth=0.6,
        label="Model",
    )
    axes[1].set_xlabel("Time (ms)")
    axes[1].set_ylabel("Voltage (mV)")
    axes[1].legend(frameon=False)
    figure.tight_layout()
    figure.savefig(figure_path, dpi=150)
    print(f"Wrote {figure_path}", flush=True)


if __name__ == "__main__":
    main()
