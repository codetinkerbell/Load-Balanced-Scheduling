"""Tunable parameters for the multi-core scheduling simulation."""
NUM_CORES = 4
QUANTUM = 4              # Round-Robin time slice on each core (ticks)

# --- Dynamic balancer (Phase 2) ---
BALANCE_INTERVAL = 5     # how often the balancer runs (ticks)
ALPHA = 0.5              # EWMA smoothing factor for queued-work prediction
LOOKAHEAD = 3            # intervals the trend is projected ahead
THRESHOLD = 0.6          # migrate only if predicted imbalance > 60% of mean load
MIN_GAP = 20             # ...and the absolute gap (work units) exceeds this
MIGRATION_COST = 1       # extra ticks added to a migrated task

# --- Workloads ---
NUM_TASKS = 120
ARRIVAL_WINDOW = 100
SEED = 1
