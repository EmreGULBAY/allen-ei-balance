"""Find the 1 pA rheobase of one model.

    python scripts/find_rheobase.py rbp4
    NEURO_CONFIG=human/config/models.yaml python scripts/find_rheobase.py spiny

The pulse and the -20 mV rule come from the selected models.yaml. The search
keeps the last silent current and the first current that fires.
"""

from __future__ import annotations

import argparse
import csv

from neuron_cell import prepare
from project_config import add_config_argument, load_config, results_dir, use_config


def pulse_features(neuron, stimulus, voltage, time, amplitude_na: float, threshold: float, delay_ms: float, duration_ms: float):
    stimulus.amp = amplitude_na
    voltage.resize(0)
    time.resize(0)
    neuron.finitialize()
    neuron.run()
    spikes = 0
    was_below = True
    first_spike_ms = None
    resting_mv = None
    plateau_total = 0.0
    plateau_count = 0
    peak_mv = -1.0e9
    pulse_end = delay_ms + duration_ms
    for milliseconds, millivolts in zip(time, voltage):
        if resting_mv is None and milliseconds >= 50.0:
            resting_mv = millivolts
        if delay_ms + 400.0 <= milliseconds <= pulse_end - 100.0:
            plateau_total += millivolts
            plateau_count += 1
        peak_mv = max(peak_mv, millivolts)
        is_above = millivolts >= threshold
        if is_above and was_below:
            spikes += 1
            if first_spike_ms is None:
                first_spike_ms = milliseconds
        was_below = not is_above
    plateau_mv = plateau_total / plateau_count if plateau_count else None
    return spikes, resting_mv, peak_mv, first_spike_ms, plateau_mv


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_config_argument(parser)
    parser.add_argument("cell")
    args = parser.parse_args()
    use_config(args.config)

    settings = load_config()["firing_check"]
    _description, _utils, neuron = prepare(args.cell)
    threshold = settings["spike_threshold_mV"]
    stimulus = neuron.IClamp(neuron.soma[0](0.5))
    stimulus.delay = settings["delay_ms"]
    stimulus.dur = settings["duration_ms"]
    neuron.tstop = settings["stop_ms"]
    voltage = neuron.Vector().record(neuron.soma[0](0.5)._ref_v)
    time = neuron.Vector().record(neuron._ref_t)
    print(
        f"{args.cell}: celsius={neuron.celsius:g} v_init={neuron.v_init:g} dt={neuron.dt:g}",
        flush=True,
    )

    cache: dict[int, tuple] = {}

    def evaluate(picoamps: int):
        if picoamps not in cache:
            features = pulse_features(
                neuron,
                stimulus,
                voltage,
                time,
                picoamps / 1000.0,
                threshold,
                settings["delay_ms"],
                settings["duration_ms"],
            )
            cache[picoamps] = features
            spikes, resting, peak, first_spike, _plateau = features
            latency = "none" if first_spike is None else f"{first_spike:.1f} ms"
            print(
                f"{args.cell}: {picoamps} pA resting_mV={resting:.2f} "
                f"peak_mV={peak:.2f} spikes={spikes} first_spike={latency}",
                flush=True,
            )
        return cache[picoamps]

    if evaluate(0)[0] > 0:
        raise SystemExit(f"{args.cell} fires with no injected current.")

    high = 20
    while evaluate(high)[0] == 0:
        high *= 2
        if high > 2000:
            raise SystemExit(f"{args.cell} did not fire by 2000 pA.")
    low = 0
    while high - low > 1:
        mid = (low + high) // 2
        if evaluate(mid)[0] == 0:
            low = mid
        else:
            high = mid

    silent = evaluate(low)
    firing = evaluate(high)
    probe_pa = -100
    probe = evaluate(probe_pa)
    if probe[0] > 0 or probe[4] is None or probe[1] is None:
        resistance = ""
        delta = ""
    else:
        delta_mv = probe[4] - probe[1]
        # mV / nA is MΩ. The probe is -0.1 nA.
        resistance = f"{delta_mv / (probe_pa / 1000.0):.1f}"
        delta = f"{delta_mv:.2f}"

    destination = results_dir() / "rheobase"
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"{args.cell}_summary.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "cell",
                "silent_pA",
                "rheobase_pA",
                "rheobase_spikes",
                "rheobase_first_spike_ms",
                "rheobase_peak_mV",
                "resting_mV",
                "probe_pA",
                "probe_delta_mV",
                "probe_input_resistance_mohm",
                "v_init_mV",
                "celsius",
                "dt_ms",
            ],
        )
        writer.writeheader()
        writer.writerow(
            {
                "cell": args.cell,
                "silent_pA": low,
                "rheobase_pA": high,
                "rheobase_spikes": firing[0],
                "rheobase_first_spike_ms": f"{firing[3]:.1f}",
                "rheobase_peak_mV": f"{firing[2]:.2f}",
                "resting_mV": f"{silent[1]:.2f}",
                "probe_pA": probe_pa,
                "probe_delta_mV": delta,
                "probe_input_resistance_mohm": resistance,
                "v_init_mV": f"{neuron.v_init:.2f}",
                "celsius": f"{neuron.celsius:.0f}",
                "dt_ms": f"{neuron.dt:g}",
            }
        )
    print(
        f"{args.cell}: silent {low} pA ({silent[0]} spikes), "
        f"rheobase {high} pA ({firing[0]} spikes)",
        flush=True,
    )
    print(f"Wrote {path}", flush=True)


if __name__ == "__main__":
    main()
