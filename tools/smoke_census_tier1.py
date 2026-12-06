"""Re-run a prefix of the census and of one Tier 1 scenario; compare with the committed outputs.

    python tools/smoke_census_tier1.py                 # census 250 configs, A1a 100 configs
    python tools/smoke_census_tier1.py --census 50 --tier1 100

Writes only to a fresh temporary directory, never under results/. Exit 0 means:

- census: the first N configurations of `census_raw.jsonl` and their
  N x 24 rows of `census_pairs.csv.gz` are reproduced byte for byte by
  `tools/boundary_census.py` run on the frozen graph;
- Tier 1: `tier1 rows --scenario A1a --limit 100 --workers 3 --chunk 7`
  reproduces `robustness/A1a/gate_F_rerun/pairs.csv.gz` byte for byte after
  decompression. Those are the settings Gate F used, so this is the same check
  Gate F ran, repeated on a fresh checkout. `--tier1` other than 100 is
  compared against the first rows of `robustness/A1a/pairs.csv.gz` instead.

Byte comparison is on decompressed content, because gzip headers carry a
timestamp. This is a smoke test of determinism on a prefix, not a full re-run:
the full census took about 2 hours and each Tier 1 scenario several more.
"""
from __future__ import annotations

import argparse
import gzip
import itertools
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results/conference_2026"


def head_lines(path: Path, n: int) -> list[bytes]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as f:
        return list(itertools.islice(f, n))


def census(n: int, tmp: Path) -> bool:
    sys.path.insert(0, str(ROOT / "tools"))
    import boundary_census as bc  # noqa: E402

    bc.OUT_DIR = tmp / "census"
    bc.main(limit=n)
    got_raw = (bc.OUT_DIR / "census_raw.jsonl").read_bytes().splitlines(keepends=True)
    want_raw = head_lines(R / "census_raw.jsonl", n)
    got_pairs = gzip.open(bc.OUT_DIR / "census_pairs.csv.gz", "rb").read().splitlines(keepends=True)
    want_pairs = head_lines(R / "census_pairs.csv.gz", len(got_pairs))
    ok = len(got_raw) == n and got_raw == want_raw and got_pairs == want_pairs
    print(f"census smoke: {n} configurations, {len(got_pairs) - 1} pair rows -> "
          f"{'IDENTICAL' if ok else 'DIFFERENT'}")
    return ok


def tier1(n: int, tmp: Path) -> bool:
    out = tmp / "A1a"
    subprocess.run([sys.executable, "-m", "tools.robustness.tier1", "rows",
                    "--scenario", "A1a", "--limit", str(n),
                    "--workers", "3", "--chunk", "7", "--out", str(out)],
                   cwd=ROOT, check=True)
    got = gzip.open(out / "pairs.csv.gz", "rb").read().splitlines(keepends=True)
    if n == 100:
        ref = R / "robustness/A1a/gate_F_rerun/pairs.csv.gz"
        want = gzip.open(ref, "rb").read().splitlines(keepends=True)
    else:
        ref = R / "robustness/A1a/pairs.csv.gz"
        want = head_lines(ref, len(got))
    ok = got == want
    print(f"tier1 smoke: A1a, {n} configurations, {len(got) - 1} pair rows vs "
          f"{ref.relative_to(ROOT).as_posix()} -> {'IDENTICAL' if ok else 'DIFFERENT'}")
    return ok


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    # 250 is the smallest round prefix containing a genuine switch (configuration
    # 245 is the first), so the default exercises the switch path, not only
    # the certified-invariant one.
    ap.add_argument("--census", type=int, default=250)
    ap.add_argument("--tier1", type=int, default=100)
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        ok = census(a.census, tmp) & tier1(a.tier1, tmp)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
