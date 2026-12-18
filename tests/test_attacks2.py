import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))  # src/ on the import path
import sys
import torch
from fl.attacks import *
from fl.attacks import V2_FIRST, V2_SECOND

s = make_schedule(20, 0.3, 20, "switch", 3, design="v2")
assert len(s) == 6
first = sorted(v[0] for v in s.values()); second = sorted(v[-1] for v in s.values())
assert first == sorted(V2_FIRST) and second == sorted(V2_SECOND)
assert all(v[0] != v[-1] for v in s.values()), "every attacker changes type"
assert {STEALTH, SIGN, NOISE, LABEL} <= set(V2_FIRST) | set(V2_SECOND)
assert V2_FIRST.count(STEALTH) == 2 and V2_SECOND.count(STEALTH) == 2
a = Attacker(s, src_mode="auto")
c = [c for c, v in s.items() if v[0] == LABEL][0]
y = torch.tensor([3] * 50 + [4] * 5 + [5] * 5)
y2 = a.poison_data(c, 1, y)
assert (y2[:50] == 9).all() and a.flipped[(c, 1)] == 50 and a.flip_src[(c, 1)] == 3, "auto source = most common class"
chosen = list(range(20)); deltas = [torch.randn(100) for _ in chosen]
st = [c for c, v in s.items() if v[0] == STEALTH]
out = a.finalize(1, chosen, deltas)
assert torch.equal(out[st[0]], out[st[1]]) and not torch.equal(out[st[0]], deltas[st[0]])
nonatt = [c for c in chosen if c not in s]
assert torch.equal(out[nonatt[0]], deltas[nonatt[0]]), "benign untouched"
print("experiment-2 attack checks passed")
