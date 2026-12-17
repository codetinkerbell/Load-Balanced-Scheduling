"""Run static vs dynamic on balanced and skewed workloads.

Usage (from repo root):  python -m evaluation.run_experiments
Writes results/results.csv and charts into results/.
"""
import csv
import os

from scheduler.simulator import simulate
from workloads.workload_generator import balanced_workload, skewed_workload

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

OUT = os.path.join(os.path.dirname(__file__), "..", "results")
ROWS = [
    ("Load imbalance (avg (max-mean)/mean)", "load_imbalance", "{:.3f}"),
    ("Per-core busy-time CV", "busy_cv", "{:.3f}"),
    ("Makespan (ticks)", "makespan", "{}"),
    ("Speedup", "speedup", "{:.2f}"),
    ("Efficiency", "efficiency", "{:.2%}"),
    ("Throughput (tasks/tick)", "throughput", "{:.3f}"),
    ("Avg response time", "avg_response", "{:.2f}"),
    ("Avg turnaround time", "avg_turnaround", "{:.2f}"),
    ("CPU utilization (%)", "cpu_util", "{:.1f}"),
    ("Migrations", "migrations", "{}"),
]


def print_table(name, s, d):
    print(f"\n=== {name.upper()} WORKLOAD ===")
    print(f"{'Metric':40s}{'Static':>12s}{'Dynamic':>12s}")
    print("-" * 64)
    for label, key, fmt in ROWS:
        print(f"{label:40s}{fmt.format(s[key]):>12s}{fmt.format(d[key]):>12s}")
    print(f"{'Per-core busy (static)':40s}{str(s['per_core_busy']):>24s}")
    print(f"{'Per-core busy (dynamic)':40s}{str(d['per_core_busy']):>24s}")


def save_csv(results):
    path = os.path.join(OUT, "results.csv")
    keys = [k for _, k, _ in ROWS]
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["workload", "scheduler"] + keys)
        for name, (s, d) in results.items():
            for res in (s, d):
                w.writerow([name, res["mode"]] + [round(res[k], 4) for k in keys])
    print(f"\nSaved {os.path.normpath(path)}")


def make_plots(results):
    if plt is None:
        print("(matplotlib not installed - skipping charts)")
        return
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for col, (name, (s, d)) in enumerate(results.items()):
        for row, (res, label) in enumerate([(s, "Static"), (d, "Dynamic")]):
            ax = axes[row][col]
            for i, tr in enumerate(res["traces"]):
                ax.plot(tr, label=f"Core {i}", linewidth=1)
            ax.set_title(f"{name.title()} - {label}")
            ax.set_xlabel("Time (ticks)")
            ax.set_ylabel("Queued work")
            if row == 0 and col == 0:
                ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "core_load_over_time.png"), dpi=130)

    metrics = [("load_imbalance", "Load imbalance"), ("avg_response", "Avg response"),
               ("speedup", "Speedup"), ("efficiency", "Efficiency")]
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.6))
    for ax, (key, title) in zip(axes, metrics):
        names = list(results)
        x = range(len(names))
        ax.bar([i - 0.2 for i in x], [results[n][0][key] for n in names], 0.4, label="Static")
        ax.bar([i + 0.2 for i in x], [results[n][1][key] for n in names], 0.4, label="Dynamic")
        ax.set_xticks(list(x)); ax.set_xticklabels(names); ax.set_title(title)
    axes[0].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "metrics_comparison.png"), dpi=130)
    print("Saved charts to results/")


def main():
    os.makedirs(OUT, exist_ok=True)
    workloads = {"balanced": balanced_workload(), "skewed": skewed_workload()}
    results = {}
    for name, tasks in workloads.items():
        s, d = simulate(tasks, "static"), simulate(tasks, "dynamic")
        results[name] = (s, d)
        print_table(name, s, d)
    save_csv(results)
    make_plots(results)


if __name__ == "__main__":
    main()
