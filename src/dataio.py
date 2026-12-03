"""Content-checked loader for a fixed subset of UCI's ASCII traces."""
import hashlib
from pathlib import Path
import re
import urllib.request

BASE = "https://archive.ics.uci.edu/ml/machine-learning-databases/robotfailure-mld/"
EVIDENCE = {
    "lp1": (88, "e146de5aeaffd864f0e57ce2fe0b58e98582c3e808e6c0e8deb9b25a54ef0cb5",
            {"normal", "collision", "fr_collision", "obstruction"}),
    "lp4": (117, "f0c901ead751ff3104d7e1aeb23165efb88270b219c1954c43bfff2344a7bb3c",
            {"normal", "collision", "obstruction"}),
    "lp5": (164, "0f327415504dccec9509a84f6fa7aea9ebc28e5fa85f2f00933c90565d51108d",
            {"normal", "bottom_collision", "bottom_obstruction", "collision_in_part", "collision_in_tool"}),
}
CAP = 100_000
INTEGER = re.compile(r"-?[0-9]{1,8}")

def parse(raw, key):
    count, _, labels = EVIDENCE[key]
    if len(raw) > CAP:
        raise ValueError("Trace file exceeds size limit")
    try:
        rows = [r.split() for r in raw.decode("ascii").splitlines() if r.strip()]
    except UnicodeError as exc:
        raise ValueError("Only the original ASCII schema is supported") from exc
    if len(rows) != count * 16:
        raise ValueError("Unexpected number of labels or samples")
    result = []
    for case, offset in enumerate(range(0, len(rows), 16)):
        label = rows[offset]
        if len(label) != 1 or label[0] not in labels:
            raise ValueError("Unknown UCI label")
        values = rows[offset + 1:offset + 16]
        if any(len(row) != 6 or any(not INTEGER.fullmatch(v) for v in row) for row in values):
            raise ValueError("Expected six bounded integer force/torque attributes")
        result.append((f"{key}-{case + 1:03}", label[0], [int(row[2]) for row in values]))
    return result

def verified(raw, key):
    if hashlib.sha256(raw).hexdigest() != EVIDENCE[key][1]:
        raise ValueError(f"{key}: original file SHA-256 differs")
    return parse(raw, key)

def download(destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    for key in EVIDENCE:
        request = urllib.request.Request(BASE + key + ".data", headers={"User-Agent": "TouchBench/0.1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            stored = response.read(CAP + 1)
        verified(stored, key)
        (destination / (key + ".data")).write_bytes(stored)

def load(root):
    root = Path(root)
    data = {}
    for key in EVIDENCE:
        with (root / (key + ".data")).open("rb") as source:
            raw = source.read(CAP + 1)
        data[key] = verified(raw, key)
    return data
