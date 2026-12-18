"""Regenerates test inputs and expected outputs. The oracle is collections.Counter,
which is independent of our implementation."""
import random
from collections import Counter
from pathlib import Path

D = Path(__file__).parent / "data"
D.mkdir(exist_ok=True)


def shuffled(xs, seed=1):
    xs = list(xs)
    random.Random(seed).shuffle(xs)
    return xs


CASES = {  # name: (labels, k)
    "hand_example": (list("AABCADAEAB"), 3),
    "normal_skewed": (shuffled(["a"] * 400 + ["b"] * 250 + ["c"] * 120 + [f"u{i}" for i in range(230)]), 5),
    "dominant": (shuffled(["x"] * 900 + [f"u{i}" for i in range(100)]), 10),
    "all_unique": ([f"u{i}" for i in range(1000)], 10),
    "tie_at_threshold": (shuffled(["t"] * 100 + ["above"] * 101 + [f"u{i}" for i in range(799)]), 10),
    "reordered_hitter_last": ([f"u{i}" for i in range(700)] + ["late"] * 300, 5),
    "reordered_hitter_first": (["late"] * 300 + [f"u{i}" for i in range(700)], 5),
    "empty": ([], 5),
    "single": (["only"], 2),
}

for name, (labels, k) in CASES.items():
    (D / f"{name}.txt").write_text("".join(x + "\n" for x in labels), encoding="utf-8")
    n = len(labels)
    exp = sorted(((x, c) for x, c in Counter(labels).items() if c * k > n), key=lambda t: (-t[1], t[0]))
    (D / f"{name}.k{k}.expected").write_text(
        f"# verified heavy hitters (count > n/{k})\n" + "".join(f"{x}\t{c}\n" for x, c in exp), encoding="utf-8")
