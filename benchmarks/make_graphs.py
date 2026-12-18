"""python benchmarks/make_graphs.py   (needs matplotlib)"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "results"
rows = list(csv.DictReader(open(OUT / "summary.csv")))


def plot(fname, stream, field, scale, ylabel, title, series):
    plt.figure(figsize=(6.5, 3.8))
    for approach, label, marker in series:
        pts = sorted((int(r["n"]), float(r[field]) * scale) for r in rows
                     if r["stream"] == stream and r["k"] == "100" and r["approach"] == approach)
        plt.plot(*zip(*pts), marker=marker, label=label)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("stream length n")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT / fname, dpi=160)
    plt.close()


both = [("exact", "Exact hash map", "o"), ("mg_total", "Misra-Gries + verify", "s")]
plot("memory_unique.png", "unique", "peak_bytes", 1 / 1024, "peak memory (KiB)",
     "Memory, all-unique stream, k=100", [both[0], ("mg_total", "Misra-Gries", "s")])
plot("time_zipf.png", "zipf", "median_s", 1, "median time (s)", "Runtime, skewed (Zipf) stream, k=100", both)
plot("time_uniform.png", "uniform", "median_s", 1, "median time (s)", "Runtime, uniform stream, k=100", both)
