"""Drive one Allen model with a fixed synaptic event pool at several E/I balances.

Run each cell in its own process. NEURON loads compiled channels from the
working directory.

    python scripts/run_ei_balance.py rbp4
    python scripts/run_ei_balance.py pvalb

Excitation and inhibition are conductance synapses on the soma, not positive
and negative injected current. Both synapses use the same event times, weight,
and kinetics. A larger excitatory_fraction only relabels more of those events
from inhibition to excitation. The soma is used for both cells because the
Pvalb model has no apical dendrite.
"""

from __future__ import annotations

import argparse
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml

from project_config import RESULTS_DIR, ROOT, model_dir


def load_experiment() -> dict:
    path = ROOT / "config" / "experiment.yaml"
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)["ei_balance"]


def split_events(settings: dict, fraction: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Return excitatory and inhibitory event times for one balance.

    The random draws depend on the seed and the total rate, not on the
    fraction. Comparing the same draws with a higher fraction keeps every
    event time and moves some events from inhibition to excitation.
    """
    rng = np.random.default_rng(seed)
    duration_s = settings["duration_ms"] / 1000.0
    count = int(rng.poisson(settings["total_rate_hz"] * duration_s))
    offsets_ms = np.sort(rng.random(count) * settings["duration_ms"])
    times_ms = settings["delay_ms"] + offsets_ms
    excitatory = rng.random(count) < fraction
    return times_ms[excitatory], times_ms[~excitatory]


class ConductanceSynapse:
    """One Exp2Syn whose events are delivered again after every finitialize."""

    def __init__(self, neuron, section, reversal_mv: float, tau_rise: float, tau_decay: float, weight: float, times_ms: np.ndarray):
        self.synapse = neuron.Exp2Syn(section(0.5))
        self.synapse.e = reversal_mv
        self.synapse.tau1 = tau_rise
        self.synapse.tau2 = tau_decay
        self.connection = neuron.NetCon(None, self.synapse)
        self.connection.weight[0] = weight
        self.times_ms = [float(time) for time in times_ms]
        self._handler = neuron.FInitializeHandler(self.deliver)

    def deliver(self) -> None:
        for time in self.times_ms:
            self.connection.event(time)


def simulate(name: str) -> list[dict]:
    directory = model_dir(name)
    os.chdir(directory)

    from allensdk.model.biophys_sim.config import Config
    from allensdk.model.biophysical.utils import create_utils

    settings = load_experiment()
    description = Config().load(str(directory / "manifest.json"))
    description.update_data({"axon_type": "stub"}, "biophys")
    description.fix_unary_sections(
        ["passive", "axon_morph,", "conditions", "fitting"]
    )
    utils = create_utils(description)
    neuron = utils.h
    utils.generate_morphology(description.manifest.get_path("MORPHOLOGY"))
    utils.load_cell_parameters()
    neuron.tstop = settings["stop_ms"]
    threshold = settings["spike_threshold_mV"]
    voltage = neuron.Vector().record(neuron.soma[0](0.5)._ref_v)
    time = neuron.Vector().record(neuron._ref_t)

    # Create each synapse once. Replacing only its event list keeps old
    # synapses from firing again on the next balance.
    excitatory = ConductanceSynapse(
        neuron,
        neuron.soma[0],
        settings["excitatory_reversal_mV"],
        settings["tau_rise_ms"],
        settings["tau_decay_ms"],
        settings["weight_uS"],
        [],
    )
    inhibitory = ConductanceSynapse(
        neuron,
        neuron.soma[0],
        settings["inhibitory_reversal_mV"],
        settings["tau_rise_ms"],
        settings["tau_decay_ms"],
        settings["weight_uS"],
        [],
    )
    rows = []
    for seed in settings["seeds"]:
        for fraction in settings["excitatory_fraction"]:
            excitatory_times, inhibitory_times = split_events(settings, fraction, seed)
            excitatory.times_ms = [float(time) for time in excitatory_times]
            inhibitory.times_ms = [float(time) for time in inhibitory_times]
            voltage.resize(0)
            time.resize(0)
            neuron.finitialize()
            neuron.run()
            samples = list(zip(time, voltage))
            spikes = 0
            was_below = True
            first_spike_ms = None
            for milliseconds, millivolts in samples:
                is_above = millivolts >= threshold
                if is_above and was_below:
                    spikes += 1
                    if first_spike_ms is None:
                        first_spike_ms = milliseconds
                was_below = not is_above
            peak = max(millivolts for _, millivolts in samples)
            row = {
                "seed": seed,
                "fraction": fraction,
                "excitatory_events": len(excitatory_times),
                "inhibitory_events": len(inhibitory_times),
                "spikes": spikes,
                "first_spike_ms": first_spike_ms,
                "peak_mV": peak,
                "time_ms": [sample[0] for sample in samples],
                "voltage_mV": [sample[1] for sample in samples],
            }
            rows.append(row)
            latency = "none" if first_spike_ms is None else f"{first_spike_ms:.1f} ms"
            print(
                f"{name}: seed={seed} excitatory_fraction={fraction:.2f} "
                f"E={row['excitatory_events']} I={row['inhibitory_events']} "
                f"spikes={spikes} first_spike={latency} peak_mV={peak:.2f}",
                flush=True,
            )
    return rows


def save_counts(name: str, rows: list[dict]) -> None:
    destination = RESULTS_DIR / "ei"
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"{name}_counts.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "seed",
                "excitatory_fraction",
                "excitatory_events",
                "inhibitory_events",
                "spikes",
                "first_spike_ms",
                "peak_mV",
            ],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "seed": row["seed"],
                    "excitatory_fraction": row["fraction"],
                    "excitatory_events": row["excitatory_events"],
                    "inhibitory_events": row["inhibitory_events"],
                    "spikes": row["spikes"],
                    "first_spike_ms": "" if row["first_spike_ms"] is None else f"{row['first_spike_ms']:.1f}",
                    "peak_mV": f"{row['peak_mV']:.2f}",
                }
            )
    print(f"Wrote {path}", flush=True)


def save_figure(name: str, rows: list[dict]) -> None:
    threshold = load_experiment()["spike_threshold_mV"]
    destination = RESULTS_DIR / "ei"
    destination.mkdir(parents=True, exist_ok=True)
    seeds = []
    for row in rows:
        if row["seed"] not in seeds:
            seeds.append(row["seed"])
    for seed in seeds:
        figure, axis = plt.subplots(figsize=(8, 4.5))
        for row in rows:
            if row["seed"] != seed:
                continue
            axis.plot(
                row["time_ms"],
                row["voltage_mV"],
                label=f"{row['fraction']:.0%} excitation, {row['spikes']} spikes",
            )
        axis.axhline(threshold, color="0.4", linestyle="--", linewidth=1, label=f"{threshold:.0f} mV threshold")
        axis.set_xlabel("Time (ms)")
        axis.set_ylabel("Soma voltage (mV)")
        axis.set_title(f"{name} E/I balance, seed {seed}")
        axis.legend(frameon=False)
        figure.tight_layout()
        path = destination / f"{name}_pilot_seed{seed}.png"
        figure.savefig(path, dpi=150)
        plt.close(figure)
        print(f"Wrote {path}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cell", choices=["rbp4", "pvalb"])
    args = parser.parse_args()
    rows = simulate(args.cell)
    save_counts(args.cell, rows)
    save_figure(args.cell, rows)


if __name__ == "__main__":
    main()
