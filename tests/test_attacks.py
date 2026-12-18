"""Unit checks for the attack library (week-2 deliverable). Run: python test_attacks.py"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))  # src/ on the import path
import torch

from fl.attacks import BENIGN, LABEL, NOISE, SIGN, Attacker, make_schedule

# schedules
s = make_schedule(20, 0.2, 20, "static", seed=0)
assert len(s) == 4 and all(len(v) == 20 and len(set(v)) == 1 for v in s.values())
assert {v[0] for v in s.values()} >= {SIGN, NOISE, LABEL}, "all attack types present"
w = make_schedule(20, 0.2, 20, "switch", seed=0)
assert all(v[0] != v[-1] and v[9] == v[0] and v[10] == v[-1] for v in w.values()), "switch after round 10"
assert make_schedule(20, 0.2, 20, "static", 0).keys() == s.keys(), "same attackers for same seed"

# attacks
a = Attacker({0: [SIGN] * 5, 1: [NOISE] * 5, 2: [LABEL] * 5})
d = torch.randn(1000)
assert torch.equal(a.poison_update(0, 1, d), -d)
assert not torch.equal(a.poison_update(1, 1, d), d) and (a.poison_update(1, 1, d) - d).std() > d.std()
assert torch.equal(a.poison_update(3, 1, d), d) and a.label(3, 1) == BENIGN
y = torch.tensor([1, 1, 2, 7, 1])
y2 = a.poison_data(2, 1, y)
assert y2.tolist() == [7, 7, 2, 7, 7] and a.flipped[(2, 1)] == 3 and y.tolist() == [1, 1, 2, 7, 1]
assert torch.equal(a.poison_data(0, 1, y), y), "sign-flip client does not touch labels"
print("all attack checks passed")
