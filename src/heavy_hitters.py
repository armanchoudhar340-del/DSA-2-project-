"""Heavy-hitter detection. Report every label whose count is > n/k (strictly)."""


def validate_k(k):
    if not isinstance(k, int) or isinstance(k, bool) or k < 2:
        raise ValueError("k must be an integer >= 2")


def exact_counts(stream):
    """Baseline: one counter per distinct label."""
    counts, n = {}, 0
    for x in stream:
        counts[x] = counts.get(x, 0) + 1
        n += 1
    return counts, n


def exact_heavy_hitters(stream, k):
    validate_k(k)
    counts, n = exact_counts(stream)
    # c > n/k written as c*k > n: integer only, no float rounding
    return {x: c for x, c in counts.items() if c * k > n}


def misra_gries(stream, k, stats=None):
    """Pass 1: at most k-1 counters. Returns (candidates, n).
    Guarantee: f(x) - n/k <= estimate(x) <= f(x)."""
    validate_k(k)
    counters, n, decrements = {}, 0, 0
    for x in stream:
        n += 1
        if x in counters:
            counters[x] += 1
        elif len(counters) < k - 1:
            counters[x] = 1
        else:
            decrements += 1
            for key in list(counters):
                counters[key] -= 1
                if counters[key] == 0:
                    del counters[key]
    if stats is not None:
        stats["decrement_rounds"] = decrements
        stats["counters_left"] = len(counters)
    return counters, n


def verify(stream, candidates, n, k):
    """Pass 2: exact count of candidates only."""
    true = dict.fromkeys(candidates, 0)
    for x in stream:
        if x in true:
            true[x] += 1
    return {x: c for x, c in true.items() if c * k > n}


def mg_heavy_hitters(stream, k):
    """Two passes, so the input must be re-readable (list, file wrapper)."""
    if iter(stream) is stream:
        raise TypeError("stream must be re-iterable; a one-shot iterator cannot be verified")
    candidates, n = misra_gries(stream, k)
    return verify(stream, candidates, n, k)
