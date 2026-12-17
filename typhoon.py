"""Typhoon, F6. A constructed selection problem and a miniature storm generator."""

from random import Random

# Integer hundredths keep the 0.60 / 0.90 tie exact at 0.75.
LABELS = "ABC"
CALIBRATION = (20, 60, 90)
PROBES = (35, 52, 77)
READERS = (30, 72, 56)
TARGET = 9 * 100 // 12


def nearest(scores, target):
    """Return the earliest index with the smallest absolute error."""
    return min(range(len(scores)), key=lambda i: abs(scores[i] - target))


def one_turn():
    """Select first. Open the independent reader's envelope afterward."""
    rows = {}
    for name, scores, cost in [("static", CALIBRATION, 1), ("adaptive", PROBES, 3)]:
        i = nearest(scores, TARGET)
        rows[name] = (LABELS[i], abs(PROBES[i] - TARGET) / 100,
                      abs(READERS[i] - TARGET) / 100, cost)
    return rows


# The generated token is an integer sea state. The winner becomes the next prefix.
ARC = (3, 6, 9, 12, 9, 6, 3)
POLICIES = ("single", "three-first", "three-best", "diverse-best")


def candidate(previous, config, rng):
    """Generate one sea state and score it with two independently noisy sensors."""
    def clip(value):
        return max(0, min(100, value))

    center = (2 * previous + 3 * CALIBRATION[config] + 2) // 5
    state = clip(center + rng.randint(-15, 15))
    probe = clip(state + rng.randint(-8, 8))
    reader = clip(state + rng.randint(-5, 5))
    return state, probe, reader


def choose(policy, target, previous, seeds):
    """Hold the three random draws per turn fixed across treatment arms."""
    fixed = nearest(CALIBRATION, target)
    configs = [fixed] if policy == "single" else [fixed] * 3
    if policy == "diverse-best":
        configs = [0, 1, 2]
    batch = [candidate(previous, c, Random(seeds[j])) for j, c in enumerate(configs)]
    scores = [row[1] for row in batch]
    i = 0 if policy in ("single", "three-first") else nearest(scores, target)
    return batch[i], len(batch)


def experiment(seed=8, runs=128):
    """Return probe MAE, reader MAE and total candidate count for each policy."""
    results = {}
    for policy in POLICIES:
        rng = Random(seed)
        probe_error = reader_error = cost = 0
        for _ in range(runs):
            previous = 25
            for force in ARC:
                target = force * 100 // 12
                seeds = [rng.getrandbits(64) for _ in range(3)]
                (state, probe, reader), count = choose(policy, target, previous, seeds)
                previous = state
                probe_error += abs(probe - target)
                reader_error += abs(reader - target)
                cost += count
        scale = 100 * runs * len(ARC)
        results[policy] = (probe_error / scale, reader_error / scale, cost)
    return results


if __name__ == "__main__":
    print("One turn        pick  probe error  reader error  candidates")
    for name, (label, pe, re, count) in one_turn().items():
        print(f"{name:15} {label:>4}  {pe:11.2f}  {re:12.2f}  {count:10}")
    print("\n128 arcs              probe MAE    reader MAE    candidates")
    rows = experiment()
    for name, (pe, re, count) in rows.items():
        print(f"{name:20}  {pe:11.4f}  {re:12.4f}  {count:10}")
    print("\nReader MAE reductions at equal cost")
    print("reranking repeats:", round(rows["three-first"][1] - rows["three-best"][1], 4))
    print("varying configs:  ", round(rows["three-best"][1] - rows["diverse-best"][1], 4))
