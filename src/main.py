"""CLI: python src/main.py FILE --k 10 --method mg|exact|candidates
Input: UTF-8 text, one label per line. Blank lines are ignored."""
import argparse
import sys

from heavy_hitters import exact_heavy_hitters, mg_heavy_hitters, misra_gries


class LabelFile:
    """Re-iterable file stream, so the file is never loaded fully into memory."""

    def __init__(self, path):
        self.path = path

    def __iter__(self):
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                label = line.strip()
                if label:
                    yield label


def main(argv=None):
    p = argparse.ArgumentParser(description="Find labels with count > n/k")
    p.add_argument("file")
    p.add_argument("--k", type=int, default=10)
    p.add_argument("--method", choices=["mg", "exact", "candidates"], default="mg")
    a = p.parse_args(argv)
    try:
        s = LabelFile(a.file)
        if a.method == "candidates":
            result, n = misra_gries(s, a.k)
            print(f"# UNVERIFIED candidates, n={n}, k={a.k} (counts are lower bounds)")
        else:
            fn = mg_heavy_hitters if a.method == "mg" else exact_heavy_hitters
            result = fn(s, a.k)
            print(f"# verified heavy hitters (count > n/{a.k})")
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    # output order: count descending, then label ascending
    for label, c in sorted(result.items(), key=lambda t: (-t[1], t[0])):
        print(f"{label}\t{c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
