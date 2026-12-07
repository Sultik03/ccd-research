"""Verify the saved handoff without acquiring raw data or running experiments."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from pathlib import Path
root = Path(__file__).resolve().parent
lines = (root / "SHA256SUMS").read_text().splitlines()
for line in lines:
    expected, name = line.split("  ", 1)
    with (root / name).open("rb") as src:
        h = hashlib.sha256()
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    if h.hexdigest() != expected:
        raise ValueError(f"checksum mismatch: {name}")
with gzip.open(root / "ccd-ml/data/splits.csv.gz", "rt") as src:
    rows = list(csv.DictReader(src))
counts = Counter(row["part"] for row in rows)
assert counts == {"train": 10240, "valid": 2849, "test": 6144}
assert len({row["row"] for row in rows}) == len(rows)
for key in ("scene", "geometry_group", "sha256"):
    parts = defaultdict(set)
    for row in rows:
        parts[row[key]].add(row["part"])
    assert all(len(v) == 1 for v in parts.values())
models = list((root / "ccd-ml/models").rglob("*.model"))
assert len(models) == 17 and all(p.stat().st_size for p in models)
for name in ("test-times.csv", "deep-test-times.csv", "strategy-test-times.csv"):
    with (root / "ccd-ml/results" / name).open() as src:
        rounds = defaultdict(set)
        for row in csv.DictReader(src):
            rounds[row["method"], row["scene"], row["subset"]].add(int(row["round"]))
    assert rounds and all(ids == set(range(8)) for ids in rounds.values())
print(f"Verified {len(lines)} file checksums, {len(models)} models, {len(rows):,} split IDs and three saved timing experiments.")
