"""python benchmarks/run_benchmarks.py [--quick]
Writes raw_measurements.csv, summary.csv, environment.txt into benchmarks/results."""
import argparse
import csv
import gc
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc
from itertools import accumulate
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from heavy_hitters import exact_counts, exact_heavy_hitters, misra_gries, verify

SEED = 135


def generate(kind, n, k):
    r = random.Random(SEED)
    if kind == "uniform":
        return [f"L{r.randrange(100000)}" for _ in range(n)]
    if kind == "zipf":
        cum = list(accumulate(1 / (i ** 1.2) for i in range(1, 100001)))
        return [f"L{i}" for i in r.choices(range(100000), cum_weights=cum, k=n)]
    if kind == "unique":
        return [f"L{i}" for i in range(n)]
    if kind == "few_labels":  # favours the baseline
        return [f"L{r.randrange(5)}" for _ in range(n)]
    if kind == "churn":  # stresses Misra-Gries: fill k-1 counters, then 1 new label wipes them
        out, i = [], 0
        while len(out) < n:
            out += [f"c{i}_{j}" for j in range(k - 1)] + [f"z{i}"]
            i += 1
        return out[:n]
    raise ValueError(kind)


def peak_bytes(fn, kind, n, k):
    """Memory of fn on a LAZY stream: labels are created inside the traced region,
    so the labels an algorithm retains are counted and discarded ones are not."""
    blob = "\n".join(generate(kind, n, k))
    gc.collect()

    def lazy():
        start = 0
        while start < len(blob):
            end = blob.find("\n", start)
            if end < 0:
                end = len(blob)
            yield blob[start:end]
            start = end + 1

    tracemalloc.start()
    fn(lazy())
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def run(sizes, repeats):
    rows = []
    kinds = ["zipf", "uniform", "unique", "few_labels", "churn"]
    configs = [(kind, n, 100) for kind in kinds for n in sizes]
    configs += [(kind, sizes[-1], k) for kind in ("zipf", "uniform") for k in (10, 1000)]
    for kind, n, k in configs:
        data = generate(kind, n, k)
        truth = exact_heavy_hitters(data, k)
        distinct = len(set(data))
        stats = {}
        cand, _ = misra_gries(data, k, stats)
        found = verify(data, cand, n, k)
        recall = "" if not truth else len(set(truth) & set(cand)) / len(truth)
        precision = len(set(truth) & set(cand)) / len(cand) if cand else ""
        mem = {
            "exact": peak_bytes(exact_counts, kind, n, k),
            "mg": peak_bytes(lambda s: misra_gries(s, k), kind, n, k),
        }
        timings = {"exact": [], "mg_pass1": [], "mg_verify": []}
        for _ in range(repeats):
            gc.collect()
            t0 = time.perf_counter()
            exact_heavy_hitters(data, k)
            timings["exact"].append(time.perf_counter() - t0)
            gc.collect()
            t0 = time.perf_counter()
            c, m = misra_gries(data, k)
            t1 = time.perf_counter()
            verify(data, c, m, k)
            t2 = time.perf_counter()
            timings["mg_pass1"].append(t1 - t0)
            timings["mg_verify"].append(t2 - t1)
        timings["mg_total"] = [a + b for a, b in zip(timings["mg_pass1"], timings["mg_verify"])]
        for phase, ts in timings.items():
            exact = phase == "exact"
            for rep, t in enumerate(ts, 1):
                rows.append(dict(stream=kind, n=n, k=k, approach=phase, run=rep, seconds=t,
                                 distinct=distinct, peak_bytes=mem["exact" if exact else "mg"],
                                 counters=distinct if exact else min(k - 1, distinct),
                                 decrement_rounds="" if exact else stats["decrement_rounds"],
                                 candidates="" if exact else len(cand),
                                 true_hitters=len(truth), recall="" if exact else recall,
                                 candidate_precision="" if exact else precision,
                                 correct=True if exact else (found == truth)))
        print(kind, n, k, "done", flush=True)
    return rows


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--quick", action="store_true")
    quick = p.parse_args().quick
    # quick mode writes elsewhere so it never overwrites the submitted evidence
    out = HERE / ("results_quick" if quick else "results")
    out.mkdir(exist_ok=True)
    sizes = [10000, 50000] if quick else [10000, 50000, 200000, 1000000]
    rows = run(sizes, 3 if quick else 7)
    write(out / "raw_measurements.csv", rows)
    groups = {}
    for r in rows:
        groups.setdefault((r["stream"], r["n"], r["k"], r["approach"]), []).append(r)
    summary = []
    for g in groups.values():
        ts = [r["seconds"] for r in g]
        row = {key: v for key, v in g[0].items() if key not in ("run", "seconds")}
        row.update(runs=len(ts), median_s=round(statistics.median(ts), 6), min_s=round(min(ts), 6),
                   max_s=round(max(ts), 6), items_per_s=round(row["n"] / statistics.median(ts)))
        summary.append(row)
    write(out / "summary.csv", summary)
    cpu = platform.processor()
    try:
        cpu = next(l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name"))
    except (OSError, StopIteration):
        pass
    (out / "environment.txt").write_text(
        f"Python: {platform.python_version()} ({platform.python_implementation()})\n"
        f"OS: {platform.platform()}\nCPU: {cpu}\nLogical cores: {os.cpu_count()}\nSeed: {SEED}\n")


if __name__ == "__main__":
    main()
