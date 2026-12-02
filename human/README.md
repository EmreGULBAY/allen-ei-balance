# Two human perisomatic models

This folder is a second pair for the same assignment questions. It does not replace the mouse all-active results in the repository root.

Both cells are from donor H16.06.007, a 26-year-old man, frontal lobe layer 3, tumor surgery. One is spiny with an intact apical dendrite (specimen 531526539, model 626170583). The other is aspiny (specimen 531520637, model 626170592). Allen has no all-active human model and no biophysical model from a healthy donor. The cell IDs are in [config/models.yaml](config/models.yaml).

Set up the NEURON environment from the main [README](../README.md). These commands will not run in Windows PowerShell. On Windows, run them in the Ubuntu terminal from WSL, from the repository root, with the environment active. The first line selects this folder's config. After that, the commands are the shared scripts in `scripts/`. Run one cell per command. NEURON loads the compiled channels from that cell's directory.

```bash
export NEURO_CONFIG=human/config/models.yaml

python scripts/check_model_firing.py download spiny
python scripts/check_model_firing.py compile spiny
python scripts/find_rheobase.py spiny
python scripts/plot_rheobase_confirmation.py spiny
python scripts/download_experiment.py spiny
python scripts/compare_model_to_recording.py spiny
python scripts/run_ei_balance.py spiny

python scripts/check_model_firing.py download aspiny
python scripts/check_model_firing.py compile aspiny
python scripts/find_rheobase.py aspiny
python scripts/plot_rheobase_confirmation.py aspiny
python scripts/download_experiment.py aspiny
python scripts/compare_model_to_recording.py aspiny
python scripts/run_ei_balance.py aspiny

python scripts/plot_ei_summary.py
```

`find_rheobase.py` writes `results/human/rheobase/<cell>_summary.csv`. The confirmation figure reads `model_rheobase_pA` from this config. `run_ei_balance.py` writes `results/human/ei/<cell>_counts.csv`, and `plot_ei_summary.py` reads both count files. The spike counts are not typed into the plot script.

Downloads and compiled channels stay in `data/human/` and `results/human/`. Those directories are local. The figures linked below are the copies kept for the report.

## Rheobase

The pulse is the same 1 s step used for the mouse models, and a spike is still a crossing of −20 mV. The search reports the last silent picoamp and the first picoamp that fires.

On the reference run the spiny model is silent at 128 pA and fires once at 129 pA. The aspiny model is silent at 123 pA and fires twice at 124 pA. Allen's recorded long-square rheobase is 170 pA for the spiny cell and 290 pA for the aspiny cell. A −100 pA step in the models gives about 130 MΩ and about 200 MΩ. The recorded input resistances are 100 MΩ and 76 MΩ.

## Recorded sweeps

`compare_model_to_recording.py` replays the sweep named in each fit file. Spiny sweep 47 is 210 pA and has 9 recorded spikes; the model also fires 9. Aspiny sweep 50 is 410 pA and has 64 recorded spikes; the model fires 63. The junction potential subtracted from the model voltage is −14 mV. Both sweeps were used to fit the models.

The aspiny SWC file warns that it contains more than one tree. That warning is expected for this reconstruction.

## Excitation and inhibition

The settings in [config/experiment.yaml](config/experiment.yaml) match the mouse protocol: 0.02 µS, reversals at 0 mV and −75 mV, about 100 events in one second, and seeds 1, 2, and 3. On the reference run the mean and the lowest-to-highest seed are:

| Excitatory share | Spiny | Aspiny |
|---:|---|---|
| 0% | 0 (0–0) | 0 (0–0) |
| 10% | 0.67 (0–1) | 5.00 (4–7) |
| 20% | 2.67 (2–3) | 9.67 (8–11) |
| 50% | 7.00 (6–9) | 20.00 (18–24) |
| 80% | 14.33 (10–19) | 25.00 (21–28) |
| 100% | 22.00 (19–25) | 25.33 (22–28) |

## Figures

| Result | File |
|---|---|
| Spiny rheobase, 128 pA silent and 129 pA one spike | `docs/figures/spiny_rheobase.png` |
| Aspiny rheobase, 123 pA silent and 124 pA two spikes | `docs/figures/aspiny_rheobase.png` |
| Spiny sweep 47, 9 recorded spikes and 9 model spikes | `docs/figures/spiny_sweep47_comparison.png` |
| Aspiny sweep 50, 64 recorded spikes and 63 model spikes | `docs/figures/aspiny_sweep50_comparison.png` |
| E/I spike-count summary | `docs/figures/ei_spike_count_summary.png` |

![E/I spike-count summary](docs/figures/ei_spike_count_summary.png)

![Spiny rheobase](docs/figures/spiny_rheobase.png)

![Aspiny rheobase](docs/figures/aspiny_rheobase.png)

![Spiny sweep 47](docs/figures/spiny_sweep47_comparison.png)

![Aspiny sweep 50](docs/figures/aspiny_sweep50_comparison.png)

The written answers are in [report/assignment13_human.md](report/assignment13_human.md).
