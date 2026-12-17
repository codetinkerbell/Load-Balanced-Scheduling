"""Phase 2: predictive dynamic load balancing."""
from . import config as cfg


def predict_load(core):
    """EWMA of queued work + projected trend (lightweight adaptive heuristic)."""
    now = core.queued_work()
    core.prev_ewma = core.ewma
    core.ewma = cfg.ALPHA * now + (1 - cfg.ALPHA) * core.ewma
    trend = core.ewma - core.prev_ewma
    return max(0.0, core.ewma + cfg.LOOKAHEAD * trend)


def dynamic_balance(cores):
    """Migrate waiting tasks from the predicted-hottest to the coolest core
    before severe imbalance occurs. Returns number of migrations."""
    preds = {c.cid: predict_load(c) for c in cores}
    mean = sum(preds.values()) / len(cores)
    if mean == 0:
        return 0
    migrations = 0
    for _ in range(len(cores) * 2):
        hi = max(cores, key=lambda c: preds[c.cid])
        lo = min(cores, key=lambda c: preds[c.cid])
        gap_total = preds[hi.cid] - preds[lo.cid]
        if gap_total / mean <= cfg.THRESHOLD or gap_total < cfg.MIN_GAP or not hi.queue:
            break
        gap = gap_total / 2
        cands = [t for t in hi.queue if t.remaining <= gap] or [min(hi.queue, key=lambda t: t.remaining)]
        task = max(cands, key=lambda t: t.remaining)
        hi.queue.remove(task)
        task.remaining += cfg.MIGRATION_COST
        lo.queue.append(task)
        preds[hi.cid] -= task.remaining
        preds[lo.cid] += task.remaining
        migrations += 1
    return migrations
