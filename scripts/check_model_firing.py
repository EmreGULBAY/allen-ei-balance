"""Download an Allen biophysical model, compile it, and check that it fires.

Run one stage at a time, and run each cell in its own process. NEURON loads
the compiled channel library from the working directory, so two models cannot
safely share one Python process.

Examples:
    python scripts/check_model_firing.py download rbp4
    python scripts/check_model_firing.py compile rbp4
    python scripts/check_model_firing.py simulate rbp4
"""

from __future__ import annotations

import argparse
import os
import subprocess

from project_config import cell_record, load_config, model_dir


def download(name: str) -> None:
    from allensdk.api.queries.biophysical_api import BiophysicalApi

    directory = model_dir(name)
    directory.mkdir(parents=True, exist_ok=True)
    api = BiophysicalApi()
    # The morphology, fit, and channel files are enough for a current pulse.
    # The recorded NWB file is large and is fetched by download_experiment.py.
    api.cache_stimulus = False
    model_id = cell_record(name)["neuronal_model_id"]
    print(f"Downloading {name} model {model_id} to {directory}", flush=True)
    api.cache_data(model_id, working_directory=str(directory))
    print(f"Downloaded {name}", flush=True)


def compile_mechanisms(name: str) -> None:
    directory = model_dir(name)
    if not (directory / "modfiles").exists():
        raise SystemExit(f"Missing {directory / 'modfiles'}. Download the model first.")
    print(f"Compiling mechanisms for {name}", flush=True)
    subprocess.run(["nrnivmodl", "modfiles"], cwd=directory, check=True)


def simulate(name: str) -> None:
    directory = model_dir(name)
    # The import below loads x86_64/libnrnmech.so from the current directory.
    os.chdir(directory)

    from allensdk.model.biophys_sim.config import Config
    from allensdk.model.biophysical.utils import create_utils

    settings = load_config()["firing_check"]
    description = Config().load(str(directory / "manifest.json"))
    # Newer all-active models were fit with the reconstructed axon replaced by
    # a 60 um stub of 1 um diameter. The comma in "axon_morph," is the section
    # name AllenSDK expects.
    description.update_data({"axon_type": "stub"}, "biophys")
    description.fix_unary_sections(
        ["passive", "axon_morph,", "conditions", "fitting"]
    )
    utils = create_utils(description)
    neuron = utils.h
    utils.generate_morphology(description.manifest.get_path("MORPHOLOGY"))
    utils.load_cell_parameters()

    # IClamp.amp is nanoamps. The configured values 0.3–0.7 nA are 300–700 pA.
    stimulus = neuron.IClamp(neuron.soma[0](0.5))
    stimulus.delay = settings["delay_ms"]
    stimulus.dur = settings["duration_ms"]
    neuron.tstop = settings["stop_ms"]
    threshold = settings["spike_threshold_mV"]
    print(
        f"{name}: celsius={neuron.celsius:g} v_init={neuron.v_init:g} "
        f"gbar_NaV={neuron.soma[0](0.5).gbar_NaV:g} dt={neuron.dt:g}",
        flush=True,
    )
    voltage = neuron.Vector().record(neuron.soma[0](0.5)._ref_v)
    time = neuron.Vector().record(neuron._ref_t)
    for amplitude in settings["amplitudes_nA"]:
        stimulus.amp = amplitude
        voltage.resize(0)
        time.resize(0)
        neuron.finitialize()
        neuron.run()
        samples = list(zip(time, voltage))
        spikes = 0
        was_below = True
        peak_slope = 0.0
        previous_time, previous_voltage = samples[0]
        for milliseconds, millivolts in samples[1:]:
            is_above = millivolts >= threshold
            if is_above and was_below:
                spikes += 1
            was_below = not is_above
            step = milliseconds - previous_time
            if step > 0:
                peak_slope = max(peak_slope, (millivolts - previous_voltage) / step)
            previous_time = milliseconds
            previous_voltage = millivolts
        resting = next(
            millivolts for milliseconds, millivolts in samples if milliseconds >= 50.0
        )
        peak = max(millivolts for _, millivolts in samples)
        print(
            f"{name}: {amplitude * 1000:.0f} pA resting_mV={resting:.2f} "
            f"peak_mV={peak:.2f} max_dvdt_mV_per_ms={peak_slope:.1f} spikes={spikes}",
            flush=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["download", "compile", "simulate"])
    parser.add_argument("cell", choices=["rbp4", "pvalb"])
    args = parser.parse_args()
    {"download": download, "compile": compile_mechanisms, "simulate": simulate}[args.stage](
        args.cell
    )


if __name__ == "__main__":
    main()
