"""Balanced and skewed (uneven) workload generators."""
import random

from scheduler import config as cfg
from scheduler.models import Task


def balanced_workload(n=cfg.NUM_TASKS, seed=cfg.SEED):
    """Uniform burst times, evenly spread arrivals."""
    rnd = random.Random(seed)
    return [Task(i, rnd.randint(0, cfg.ARRIVAL_WINDOW), rnd.randint(8, 12)) for i in range(n)]


def skewed_workload(n=cfg.NUM_TASKS, seed=cfg.SEED):
    """Every NUM_CORES-th task is heavy; round-robin placement ignores task size,
    so heavy tasks end up unevenly spread across cores."""
    rnd = random.Random(seed)
    tasks = []
    for i in range(n):
        burst = rnd.randint(30, 45) if i % cfg.NUM_CORES == 0 else rnd.randint(2, 6)
        tasks.append(Task(i, rnd.randint(0, cfg.ARRIVAL_WINDOW), burst))
    return tasks
