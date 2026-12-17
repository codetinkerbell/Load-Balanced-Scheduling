"""Tick-based multi-core scheduler simulation (static vs dynamic)."""
import statistics

from . import config as cfg
from .balancers import dynamic_balance
from .models import Core, Task


def simulate(tasks, mode):
    """mode: 'static' (Phase 1 baseline) or 'dynamic' (Phase 2 improvement)."""
    tasks = [Task(t.pid, t.arrival, t.burst) for t in tasks]   # fresh copy
    pending = sorted(tasks, key=lambda t: t.arrival)
    cores = [Core(i) for i in range(cfg.NUM_CORES)]
    t_now, done, migrations, rr = 0, 0, 0, 0
    imbalance_samples = []

    while done < len(tasks):
        # Static initial placement (round-robin) used by BOTH modes
        while pending and pending[0].arrival <= t_now:
            cores[rr % cfg.NUM_CORES].queue.append(pending.pop(0))
            rr += 1

        if mode == "dynamic" and t_now % cfg.BALANCE_INTERVAL == 0:
            migrations += dynamic_balance(cores)
            for c in cores:
                c.recent_exec = 0

        for c in cores:
            if c.current is None and c.queue:
                c.current = c.queue.popleft()
                c.slice_left = cfg.QUANTUM
                if c.current.first_run < 0:
                    c.current.first_run = t_now
            if c.current:
                c.current.remaining -= 1
                c.slice_left -= 1
                c.busy_ticks += 1
                c.recent_exec += 1
                if c.current.remaining <= 0:
                    c.current.finish = t_now + 1
                    done += 1
                    c.current = None
                elif c.slice_left == 0:
                    c.queue.append(c.current)
                    c.current = None
            c.trace.append(c.queued_work())

        loads = [c.queued_work() for c in cores]
        if sum(loads) > 0:
            mean = statistics.mean(loads)
            imbalance_samples.append((max(loads) - mean) / mean)
        t_now += 1

    makespan = t_now
    total_work = sum(t.burst for t in tasks)
    busy = [c.busy_ticks for c in cores]
    speedup = total_work / makespan
    return {
        "mode": mode,
        "makespan": makespan,
        "load_imbalance": statistics.mean(imbalance_samples) if imbalance_samples else 0.0,
        "busy_cv": statistics.pstdev(busy) / statistics.mean(busy),
        "speedup": speedup,
        "efficiency": speedup / cfg.NUM_CORES,
        "throughput": len(tasks) / makespan,
        "avg_response": statistics.mean(t.first_run - t.arrival for t in tasks),
        "avg_turnaround": statistics.mean(t.finish - t.arrival for t in tasks),
        "cpu_util": sum(busy) / (cfg.NUM_CORES * makespan) * 100,
        "migrations": migrations,
        "per_core_busy": busy,
        "traces": [c.trace for c in cores],
    }
