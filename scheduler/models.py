"""Task and Core data models."""
from collections import deque
from dataclasses import dataclass, field


@dataclass
class Task:
    pid: int
    arrival: int
    burst: int
    remaining: int = field(init=False)
    first_run: int = -1
    finish: int = -1

    def __post_init__(self):
        self.remaining = self.burst


class Core:
    def __init__(self, cid):
        self.cid = cid
        self.queue = deque()
        self.current = None
        self.slice_left = 0
        self.busy_ticks = 0
        self.recent_exec = 0     # execution rate since last balance round
        self.ewma = 0.0          # smoothed queued work
        self.prev_ewma = 0.0
        self.trace = []          # queued work per tick (for plotting)

    def queued_work(self):
        work = sum(t.remaining for t in self.queue)
        if self.current:
            work += self.current.remaining
        return work

    def queue_len(self):
        return len(self.queue) + (1 if self.current else 0)
