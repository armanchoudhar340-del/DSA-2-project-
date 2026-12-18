import io
import random
import sys
import unittest
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from heavy_hitters import exact_heavy_hitters, mg_heavy_hitters, misra_gries
from main import main


def oracle(s, k):
    return {x: c for x, c in Counter(s).items() if c * k > len(s)}


class Tests(unittest.TestCase):
    def test_files_match_expected(self):
        files = list((ROOT / "tests/data").glob("*.expected"))
        self.assertTrue(files, "run tests/make_data.py first")
        for exp in files:
            name, k = exp.stem.rsplit(".k", 1)
            for method in ("mg", "exact"):
                out = io.StringIO()
                with redirect_stdout(out):
                    code = main([str(exp.parent / f"{name}.txt"), "--k", k, "--method", method])
                self.assertEqual((code, out.getvalue()), (0, exp.read_text(encoding="utf-8")), (name, method))

    def test_random_against_oracle_and_invariants(self):
        r = random.Random(135)
        for _ in range(3000):
            s = [r.randrange(r.randint(1, 20)) for _ in range(r.randint(0, 200))]
            k = r.randint(2, 12)
            truth = oracle(s, k)
            cand, n = misra_gries(s, k)
            self.assertEqual(n, len(s))
            self.assertLessEqual(len(cand), k - 1)                # I1 memory bound
            self.assertTrue(set(truth) <= set(cand))              # I2 no false negatives
            f = Counter(s)
            for x in f:                                           # I3 error bound
                est = cand.get(x, 0)
                self.assertTrue(est <= f[x] and (f[x] - est) * k <= n)
            self.assertEqual(mg_heavy_hitters(s, k), truth)
            self.assertEqual(exact_heavy_hitters(s, k), truth)

    def test_candidate_can_be_false_positive(self):
        s = ["a", "a", "a", "b"]
        cand, _ = misra_gries(s, 3)
        self.assertIn("b", cand)
        self.assertNotIn("b", mg_heavy_hitters(s, 3))

    def test_invalid_inputs(self):
        for k in (1, 0, -3, 2.5, True):
            with self.assertRaises(ValueError):
                misra_gries(["a"], k)
        with self.assertRaises(TypeError):
            mg_heavy_hitters(iter(["a"]), 2)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["no_such_file.txt"]), 2)
            self.assertEqual(main([str(ROOT / "tests/data/single.txt"), "--k", "1"]), 2)


if __name__ == "__main__":
    unittest.main()
