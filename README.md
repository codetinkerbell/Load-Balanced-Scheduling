# Load-Balanced CPU Scheduling for Multi-Core Systems

Operating Systems project - Phase 1 (static baseline) and Phase 2 (predictive dynamic load balancing).
A tick-based simulator that compares **static** task distribution with a **dynamic, prediction-driven** balancer on balanced and skewed workloads.

## Approach
| Phase | What it does |
|---|---|
| Phase 1 - Baseline | Tasks are distributed statically (round-robin on arrival) and never migrate |
| Phase 2 - Improvement | Predicts each core's future load (EWMA of queued work + trend), then migrates waiting tasks from the hottest to the coolest core *before* severe imbalance occurs |

Each core runs Round-Robin (quantum = 4). Every migration costs 1 tick.

## Repository structure
```
load-balanced-scheduling/
├── scheduler/
│   ├── config.py                # cores, quantum, thresholds, EWMA/lookahead, migration cost
│   ├── models.py                # Task and Core
│   ├── balancers.py             # load predictor + dynamic migration (Phase 2)
│   └── simulator.py             # static / dynamic simulation + metrics
├── workloads/
│   └── workload_generator.py    # balanced and skewed workloads
├── evaluation/
│   └── run_experiments.py       # runs all experiments, writes results/
├── results/
│   ├── results.csv              # all metrics, both workloads, both schedulers
│   ├── core_load_over_time.png  # per-core queued work over time
│   └── metrics_comparison.png   # static vs dynamic bar charts
└── requirements.txt
```

## Run
```bash
pip install -r requirements.txt     # matplotlib, only needed for charts
python -m evaluation.run_experiments
```
Run from the repository root.

## Workloads
- **Balanced:** uniform burst times (8-12), evenly spread arrivals.
- **Skewed:** every 4th task is heavy (30-45) while the rest are short (2-6), and because round-robin placement ignores task size, heavy tasks end up unevenly spread across cores.

## Evaluation metrics
Load imbalance, speedup, efficiency, throughput, response time, turnaround time, CPU utilization, migration count.

## Results (4 cores, 120 tasks, seed 1)
| Metric | Balanced (Static / Dynamic) | Skewed (Static / Dynamic) |
|---|---|---|
| Load imbalance | 0.228 / 0.196 | 1.457 / 0.305 |
| Makespan (ticks) | 312 / 312 | 488 / 377 |
| Speedup | 3.88 / 3.88 | 2.99 / 3.87 |
| Efficiency | 97.1% / 97.1% | 74.8% / 96.8% |
| Throughput (tasks/tick) | 0.385 / 0.385 | 0.246 / 0.318 |
| CPU utilization | 97.1% / 97.8% | 74.8% / 97.7% |
| Avg response time | 45.5 / 46.4 | 26.3 / 27.5 |
| Migrations | 0 / 8 | 0 / 13 |

![Core load over time](results/core_load_over_time.png)
![Metrics comparison](results/metrics_comparison.png)

## Findings and limitations
- On the skewed workload, dynamic balancing cuts makespan by about 23% and raises utilization from 74.8% to 97.7%.
- On the balanced workload it is roughly neutral, because the threshold and minimum-gap guards prevent needless migrations.
- Response time rises slightly with dynamic balancing because of migration overhead.
- Results come from a single seed in a simplified simulation. Run multiple seeds and workload sizes before drawing strong conclusions.

## Tunable parameters
Edit `scheduler/config.py`: `NUM_CORES`, `QUANTUM`, `BALANCE_INTERVAL`, `ALPHA`, `LOOKAHEAD`, `THRESHOLD`, `MIN_GAP`, `MIGRATION_COST`, `NUM_TASKS`, `SEED`.
