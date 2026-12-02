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

`simulate` injects the currents listed in `firing_check.amplitudes_nA` into the soma. That list is shared by both cells, so change it to the list for the cell you are checking. Current-clamp amplitude inside NEURON is nanoamps: `0.210` is 210 pA. The pulse waits 100 ms, lasts 1 second, and the run stops at 1200 ms. Each current calls `finitialize` before it starts. A spike is a crossing of −20 mV. These model traces peak near 0 mV, so a threshold at 0 mV misses spikes whose upstroke is still several hundred millivolts per millisecond.

`compare_model_to_recording.py` replays Rbp4 sweep 54, the 230 pA long-square sweep used to fit that model. The recorded current is used as-is, including the baseline and the brief electrode test pulse. The fit file's junction potential is −14 mV. The script subtracts it from the model voltage before counting spikes and plotting, which puts the model in the recording's voltage frame. The figure is written to `results/recordings/rbp4_sweep54_comparison.png`. On the reference run the recording has 8 spikes and the model has 7. The recorded spikes reach about +40 mV. The model spikes are much shorter.

## Rheobase

Rheobase here is the smallest 1-second somatic current that produces at least one spike. Both models use the pulse and the −20 mV rule above. The reported experimental rheobase of both recorded cells is 190 pA. The model estimates are stored in `config/models.yaml` as `model_rheobase_pA`: 210 pA for Rbp4 and 279 pA for Pvalb. The commands below rebuild the 1 pA searches and the confirmation figures.

For Rbp4, set the shared amplitude list to the 201–210 pA steps:

```yaml
amplitudes_nA: [0.201, 0.202, 0.203, 0.204, 0.205, 0.206, 0.207, 0.208, 0.209, 0.210]
```

```bash
python scripts/check_model_firing.py simulate rbp4
```

On the reference run, 201–209 pA produce 0 spikes and 210 pA produces 1 spike. The coarser runs that found this interval were 200, 240, 280, and 300 pA (0, 8, 12, and 14 spikes), then 210, 220, 230, and 240 pA (1, 4, 7, and 8 spikes).

For Pvalb, set the list to the 261–280 pA steps. This is the list currently saved in `config/models.yaml`:

```yaml
amplitudes_nA: [0.261, 0.262, 0.263, 0.264, 0.265, 0.266, 0.267, 0.268, 0.269, 0.270, 0.271, 0.272, 0.273, 0.274, 0.275, 0.276, 0.277, 0.278, 0.279, 0.280]
```

```bash
python scripts/check_model_firing.py simulate pvalb
```

On the reference run, 261–278 pA produce 0 spikes, and 279 pA and 280 pA produce 1 spike each. The coarser run was 200, 240, 260, 280, and 300 pA (0, 0, 0, 1, and 1 spike). The SWC warning about more than one tree, and the warning that this cell has no apical dendrite, are expected for this reconstruction.

The confirmation figures do not use the amplitude list. They read `model_rheobase_pA` and plot that current beside the current 1 pA below it:

```bash
python scripts/plot_rheobase_confirmation.py rbp4
python scripts/plot_rheobase_confirmation.py pvalb
```

The figures are `results/rheobase/rbp4_confirmation.png` and `results/rheobase/pvalb_confirmation.png`. Rbp4's single spike comes late in the 210 pA pulse. Pvalb's single spike comes just after the 279 pA pulse begins.

The extra current relative to the recorded 190 pA is a difference between the released model and the recorded cell. Allen's input resistances are 96.9 MΩ for the Rbp4 cell and 178.9 MΩ for the Pvalb cell. At 200 pA both models rise about 16 mV, which is about 80 MΩ, so both released models are leakier than the recorded cells. Pvalb is much leakier relative to its recording, and its rheobase gap is larger. The recorded Rbp4 long-square pulses used for this comparison have a 0 pA baseline: a sweep labeled 190 pA plateaus at 190 pA.

## Excitation and inhibition

Both cells receive the same synaptic protocol. Two conductance synapses sit on the soma. Excitation reverses at 0 mV and inhibition at −75 mV. Both use a 0.2 ms rise, a 2.0 ms decay, and a 0.02 µS peak conductance. A smaller weight, 0.0005 µS, moved the Rbp4 voltage by about 1 mV and is not part of the reported result. One seeded pool of about 100 events in one second is split between the synapses. The excitatory share is 0, 10, 20, 50, 80, or 100 percent. Seeds 1, 2, and 3 repeat that split. Because the barrage lasts one second, the spike count is also the firing rate in spikes per second.

```bash
python scripts/run_ei_balance.py rbp4
python scripts/run_ei_balance.py pvalb
python scripts/plot_ei_summary.py
```

`run_ei_balance.py` writes `results/ei/rbp4_counts.csv` and `results/ei/pvalb_counts.csv`. `plot_ei_summary.py` reads those files, redraws `results/ei/spike_count_summary.png`, and writes `results/ei/spike_count_summary.csv`. It does not run NEURON, and the spike counts are not typed into the script. On the reference run the mean and the lowest-to-highest seed are:

| Excitatory share | Rbp4 | Pvalb |
|---:|---|---|
| 0% | 0 (0–0) | 0 (0–0) |
| 10% | 4.33 (3–5) | 7.00 (4–10) |
| 20% | 5.67 (4–7) | 15.00 (11–18) |
| 50% | 14.00 (13–15) | 39.67 (38–42) |
| 80% | 26.00 (22–30) | 64.33 (61–69) |
| 100% | 33.33 (30–36) | 76.00 (71–79) |

In every seed, and at every share above 0%, the Pvalb model fires more than the Rbp4 model. The pooled ranges overlap only at 10%. From 20% upward they are separate. Each seed draws its own event count, so 100% means every event in that seed is excitatory.

## Figures

| Result | File |
|---|---|
| Rbp4 rheobase, 209 pA silent and 210 pA one spike | `docs/figures/rbp4_rheobase.png` |
| Pvalb rheobase, 278 pA silent and 279 pA one spike | `docs/figures/pvalb_rheobase.png` |
| Rbp4 sweep 54, 8 recorded spikes and 7 model spikes | `docs/figures/rbp4_sweep54_comparison.png` |
| E/I spike-count summary | `docs/figures/ei_spike_count_summary.png` |

### E/I balance

The points are individual seeds, the lines are three-seed means, and the shaded regions show the minimum-to-maximum seed range.

![E/I spike-count summary](docs/figures/ei_spike_count_summary.png)

### Rheobase confirmation

![Rbp4 rheobase confirmation](docs/figures/rbp4_rheobase.png)

![Pvalb rheobase confirmation](docs/figures/pvalb_rheobase.png)

### Recorded and modeled Allen response

![Rbp4 sweep 54 comparison](docs/figures/rbp4_sweep54_comparison.png)

The per-seed voltage traces in `results/ei/` show the raw barrages. The summary table is the result to report.

To inspect the whole catalog that led to this pair:

```bash
python scripts/screen_candidate_models.py
```

That writes `data/selection/mouse_biophysical_candidates.csv`. Every all-active model in this pull also has a perisomatic model, so the table has one row per model rather than one row per neuron.

## Human pair

A second analysis uses two human perisomatic models from the same frontal-lobe donor. The same scripts run that pair when `NEURO_CONFIG` points at `human/config/models.yaml`. Downloads go to `data/human/` and figures to `results/human/`, so the mouse results above stay separate. Commands and the report are in [human/README.md](human/README.md).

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
| `scripts/plot_rheobase_confirmation.py` | Plot the silent step and the first spiking step |
| `config/experiment.yaml` | Synaptic weight, reversals, event rate, E/I fractions, and seeds |
| `scripts/run_ei_balance.py` | Replay one event pool at several excitation fractions |
| `scripts/plot_ei_summary.py` | Plot the three-seed spike counts and write their summary table |
| `report/assignment13_report.md` | Short report answering all five questions |
| `human/` | Human config, figures, and report. The scripts are the ones above. |
| `scripts/neuron_cell.py` | Load either an all-active or a perisomatic model |
| `scripts/find_rheobase.py` | 1 pA rheobase search for the selected config |

`data/` and `results/` are local outputs.
