# Excitation and inhibition in two Allen neuron models

This repository compares two mouse visual-cortex neurons from the [Allen Cell Types Database](https://celltypes.brain-map.org/data). Both are layer 5, both use an all-active biophysical model, and both have a reported experimental rheobase of 190 pA. One is a spiny Rbp4 pyramidal cell. The other is an aspiny Pvalb interneuron. The cell IDs and the recording chosen for comparison live in [config/models.yaml](config/models.yaml).

Downloaded morphologies, channel files, NWB recordings, compiled mechanisms, and figures are created on each machine. They are not stored in git.

## Requirements

Use Linux, or Ubuntu under WSL on Windows. NEURON has to compile the Allen `.mod` files, and NEURON 9 rejects them, so the environment pins NEURON 8.2.6.

The environment needs Python 3.10 or 3.11. NEURON 8.2.6 and AllenSDK 2.16.2 (through its pins on pandas, numpy, and scipy) do not install on Python 3.12 or newer. The setup script looks for `python3.10`, then `python3.11`, and stops if it finds neither.

On Ubuntu 22.04, Python 3.10 is the system Python:

```bash
sudo apt update
sudo apt install -y python3.10-venv python3.10-dev build-essential
bash scripts/setup_environment.sh
source "$HOME/.venvs/allen-neuro/bin/activate"
```

On Ubuntu 24.04 and later, the default Python is too new. Install 3.10 from the deadsnakes PPA first:

```bash
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.10 python3.10-venv python3.10-dev build-essential
bash scripts/setup_environment.sh
```

On Debian and other non-Ubuntu distributions, which do not package Python 3.10 or 3.11, install one into your home folder with [uv](https://docs.astral.sh/uv/). This leaves the system Python untouched:

```bash
sudo apt install -y build-essential
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"
uv python install 3.10
PYTHON="$(uv python find 3.10)" bash scripts/setup_environment.sh
source "$HOME/.venvs/allen-neuro/bin/activate"
```

`build-essential` provides the C compiler NEURON uses to compile the `.mod` files. It does not lift the NEURON 8.2.6 or Python version limits.

To use a specific interpreter, set `PYTHON`, for example `PYTHON=/opt/python3.11/bin/python3.11 bash scripts/setup_environment.sh`.
## Reproduce the current analysis

From the repository root, with the environment active:

```bash
python scripts/check_model_firing.py download rbp4
python scripts/check_model_firing.py compile rbp4
python scripts/check_model_firing.py simulate rbp4

python scripts/check_model_firing.py download pvalb
python scripts/check_model_firing.py compile pvalb
python scripts/check_model_firing.py simulate pvalb

python scripts/download_experiment.py rbp4
python scripts/list_experiment_sweeps.py rbp4
python scripts/compare_model_to_recording.py rbp4
```

Compile each model before simulating it. Simulate the two cells in separate commands. NEURON loads the compiled channels from the model directory, so the cells do not share one Python process.

`simulate` injects 300, 400, 500, and 700 pA into the soma for 1 second. Current-clamp amplitude inside NEURON is nanoamps; the scripts convert from the values in `config/models.yaml`. A spike is a crossing of −20 mV. These model traces peak near 0 mV, so a threshold at 0 mV misses spikes whose upstroke is still several hundred millivolts per millisecond.

`compare_model_to_recording.py` replays Rbp4 sweep 54, the 230 pA long-square sweep used to fit that model. The recorded current is used as-is, including the baseline and the brief electrode test pulse. The fit file's junction potential is −14 mV. The script subtracts it from the model voltage before counting spikes and plotting, which puts the model in the recording's voltage frame. The figure is written to `results/recordings/rbp4_sweep54_comparison.png`. On the reference run the recording has 8 spikes and the model has 7. The recorded spikes reach about +40 mV. The model spikes are much shorter.

To inspect the whole catalog that led to this pair:

```bash
python scripts/screen_candidate_models.py
```

That writes `data/selection/mouse_biophysical_candidates.csv`. Every all-active model in this pull also has a perisomatic model, so the table has one row per model rather than one row per neuron.

## Layout

| Path | Purpose |
|---|---|
| `config/models.yaml` | Selected specimens, model IDs, pulse settings, and the comparison sweep |
| `scripts/setup_environment.sh` | Create the NEURON and AllenSDK environment |
| `scripts/screen_candidate_models.py` | Rebuild the candidate table from the Allen API |
| `scripts/check_model_firing.py` | Download, compile, and drive a model with a square pulse |
| `scripts/download_experiment.py` | Download the NWB recording named by the model manifest |
| `scripts/list_experiment_sweeps.py` | Summarize stimulus types, currents, and recorded spike counts |
| `scripts/compare_model_to_recording.py` | Replay one recorded sweep and save the overlay |

`data/` and `results/` are local outputs.
