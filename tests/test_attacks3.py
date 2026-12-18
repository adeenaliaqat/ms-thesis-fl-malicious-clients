import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))  # src/ on the import path
import torch
from fl.attacks import *
from fl.attacks import V3

for frac, n in ((0.1, 2), (0.2, 4), (0.3, 6)):
    for kind in ("static", "switch", "alternate"):
        s = make_schedule(20, frac, 20, kind, 5, design="v3")
        assert len(s) == n, (frac, kind, len(s))
        assert all(len(v) == 20 for v in s.values())
        first, second = V3[n]
        if kind != "static":
            assert all(a != b for a, b in zip(first, second)), "every attacker changes type"
        if kind == "alternate":
            assert all(v[0] != v[5] and v[0] == v[10] and v[5] == v[15] for v in s.values())
        if kind == "switch":
            assert all(v[9] != v[10] for v in s.values())
        if n >= 4:
            assert sum(1 for v in s.values() if v[0] == STEALTH) == 2 and sum(1 for v in s.values() if v[-1] == STEALTH or v[0] == STEALTH) >= 2
# 40 clients, 15% -> 6 attackers
assert len(make_schedule(40, 0.15, 40, "switch", 1, design="v3")) == 6
print("v3 schedule checks passed")
