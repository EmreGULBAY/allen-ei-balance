"""Plot spike count against excitatory share from the saved balance runs.

The counts come from the csv files written by run_ei_balance.py, for the cells
named in summary_cells. This script does not run NEURON.

    python scripts/plot_ei_summary.py
    NEURO_CONFIG=human/config/models.yaml python scripts/plot_ei_summary.py
"""

from __future__ import annotations

import argparse
import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from project_config import add_config_argument, load_config, results_dir, summary_cells, use_config


def load_counts(cell: str) -> list[dict]:
    path = results_dir() / "ei" / f"{cell}_counts.csv"
    if not path.exists():
        raise SystemExit(
            f"Missing {path}. Run: python scripts/run_ei_balance.py {cell}"
        )
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit(f"{path} has no rows.")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_config_argument(parser)
    args = parser.parse_args()
    use_config(args.config)

    destination = results_dir() / "ei"
    destination.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(7, 4.5))
    summary = ["cell,excitatory_percent,mean_spikes,min_spikes,max_spikes"]
    for cell in summary_cells():
        rows = load_counts(cell)
        fractions = sorted({float(row["excitatory_fraction"]) for row in rows})
        means = []
        lows = []
        highs = []
        xs = []
        ys = []
        for fraction in fractions:
            spikes = np.array(
                [int(row["spikes"]) for row in rows if float(row["excitatory_fraction"]) == fraction]
            )
            means.append(spikes.mean())
            lows.append(spikes.min())
            highs.append(spikes.max())
            xs.extend([fraction * 100] * len(spikes))
            ys.extend(spikes.tolist())
            summary.append(
                f"{cell},{fraction * 100:.0f},{spikes.mean():.2f},{int(spikes.min())},{int(spikes.max())}"
            )
            print(
                f"{cell}: {fraction * 100:.0f}% mean={spikes.mean():.2f} "
                f"range={int(spikes.min())}-{int(spikes.max())}",
                flush=True,
            )
        line = axis.plot(np.array(fractions) * 100, means, marker="o", label=cell)[0]
        color = line.get_color()
        axis.fill_between(np.array(fractions) * 100, lows, highs, color=color, alpha=0.2)
        axis.scatter(xs, ys, s=18, color=color)
    axis.set_xlabel("Excitatory events (%)")
    axis.set_ylabel("Spikes in 1 second")
    axis.set_title(load_config().get("summary_title", "E/I balance, saved seeds"))
    axis.legend(frameon=False)
    figure.tight_layout()
    figure_path = destination / "spike_count_summary.png"
    figure.savefig(figure_path, dpi=150)
    summary_path = destination / "spike_count_summary.csv"
    summary_path.write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(f"Wrote {figure_path}", flush=True)
    print(f"Wrote {summary_path}", flush=True)


if __name__ == "__main__":
    main()
