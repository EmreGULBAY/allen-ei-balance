"""Plot the silent step and the first spiking step for one model.

Run each cell in its own process. NEURON loads the compiled channels from the
working directory, so rbp4 and pvalb cannot share one Python process.

    python scripts/plot_rheobase_confirmation.py rbp4
    python scripts/plot_rheobase_confirmation.py pvalb

The currents come from model_rheobase_pA in config/models.yaml. The figure
shows that current and the current 1 pA below it, using the same 1 s pulse
and -20 mV rule as the rheobase search.
"""

from __future__ import annotations

import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from project_config import RESULTS_DIR, cell_record, load_config, model_dir


def confirmation_traces(name: str) -> tuple[float, list[tuple[float, list[float], list[float], int]]]:
    directory = model_dir(name)
    os.chdir(directory)

    from allensdk.model.biophys_sim.config import Config
    from allensdk.model.biophysical.utils import create_utils

    settings = load_config()["firing_check"]
    rheobase_pa = float(cell_record(name)["model_rheobase_pA"])
    # One picoamp below the reported step must be silent for a 1 pA search.
    amplitudes_na = [(rheobase_pa - 1.0) / 1000.0, rheobase_pa / 1000.0]
    threshold = settings["spike_threshold_mV"]

    description = Config().load(str(directory / "manifest.json"))
    description.update_data({"axon_type": "stub"}, "biophys")
    description.fix_unary_sections(
        ["passive", "axon_morph,", "conditions", "fitting"]
    )
    utils = create_utils(description)
    neuron = utils.h
    utils.generate_morphology(description.manifest.get_path("MORPHOLOGY"))
    utils.load_cell_parameters()

    stimulus = neuron.IClamp(neuron.soma[0](0.5))
    stimulus.delay = settings["delay_ms"]
    stimulus.dur = settings["duration_ms"]
    neuron.tstop = settings["stop_ms"]
    voltage = neuron.Vector().record(neuron.soma[0](0.5)._ref_v)
    time = neuron.Vector().record(neuron._ref_t)

    traces = []
    for amplitude in amplitudes_na:
        stimulus.amp = amplitude
        voltage.resize(0)
        time.resize(0)
        neuron.finitialize()
        neuron.run()
        samples = list(zip(time, voltage))
        spikes = 0
        was_below = True
        for _milliseconds, millivolts in samples:
            is_above = millivolts >= threshold
            if is_above and was_below:
                spikes += 1
            was_below = not is_above
        traces.append(
            (
                amplitude * 1000.0,
                [sample[0] for sample in samples],
                [sample[1] for sample in samples],
                spikes,
            )
        )
    return threshold, traces


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cell", choices=["rbp4", "pvalb"])
    args = parser.parse_args()

    threshold, traces = confirmation_traces(args.cell)
    figure, axis = plt.subplots(figsize=(8, 4.5))
    for picoamps, time_ms, voltage_mv, spikes in traces:
        axis.plot(
            time_ms,
            voltage_mv,
            label=f"{picoamps:.0f} pA, {spikes} spikes",
        )
    axis.axhline(threshold, color="0.4", linestyle="--", linewidth=1, label=f"{threshold:.0f} mV threshold")
    axis.set_xlabel("Time (ms)")
    axis.set_ylabel("Soma voltage (mV)")
    axis.set_title(f"{args.cell} rheobase confirmation")
    axis.legend(frameon=False)
    figure.tight_layout()

    destination = RESULTS_DIR / "rheobase"
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"{args.cell}_confirmation.png"
    figure.savefig(path, dpi=150)
    print(f"Wrote {path}", flush=True)


if __name__ == "__main__":
    main()
