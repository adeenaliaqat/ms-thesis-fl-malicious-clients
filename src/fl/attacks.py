"""Attack library and switching schedules.

Class ids used everywhere: 0 benign, 1 sign flip, 2 additive noise, 3 label flip, 4 stealthy.
"""
import numpy as np
import torch

BENIGN, SIGN, NOISE, LABEL, STEALTH = 0, 1, 2, 3, 4
NAMES = {0: "benign", 1: "sign_flip", 2: "noise", 3: "label_flip", 4: "stealth"}

# design 'v2': six attackers, two colluding stealth attackers in every phase, all four types present, every attacker
# changes type at the switch (order is the order of the randomly chosen attackers).
V2_FIRST = [STEALTH, STEALTH, SIGN, NOISE, LABEL, LABEL]
V2_SECOND = [LABEL, SIGN, STEALTH, STEALTH, NOISE, SIGN]
# design 'v3' (full grid): attacker count -> (first-phase types, second-phase types); every attacker changes type, the stealth pair
# (when present) stays a pair in both phases.
V3 = {2: ([SIGN, LABEL], [LABEL, NOISE]),
      4: ([STEALTH, STEALTH, SIGN, LABEL], [LABEL, SIGN, STEALTH, STEALTH]),
      6: (V2_FIRST, V2_SECOND)}


def make_schedule(n_clients, frac, rounds, kind, seed, design="v1"):
    """Returns dict client -> list of per-round attack types (length `rounds`).
    kind 'static': one attack type for the whole run.
    kind 'switch': first half one type, second half a different type (switch after round rounds//2).
    design 'v1': three attack types assigned cyclically (used by the first pilots).
    design 'v2': four attack types incl. a colluding stealthy pair (needs exactly 6 attackers)."""
    rng = np.random.default_rng(seed + 1000)
    n_mal = int(round(frac * n_clients))
    mal = rng.choice(n_clients, n_mal, replace=False)
    sched = {}
    half = rounds // 2
    if design == "v3":
        assert n_mal in V3, "design v3 supports 2, 4 or 6 attackers"
        first, second = V3[n_mal]
        for i, c in enumerate(mal):
            a, b = first[i], second[i]
            if kind == "static":
                s_ = [a] * rounds
            elif kind == "switch":
                s_ = [a] * half + [b] * (rounds - half)
            else:  # alternate: blocks of 5 rounds a, b, a, b, ...
                s_ = [(a if (r // 5) % 2 == 0 else b) for r in range(rounds)]
            sched[int(c)] = s_
        return sched
    if design == "v2":
        assert n_mal == 6, "design v2 needs 6 attackers"
        for i, c in enumerate(mal):
            a, b = V2_FIRST[i], V2_SECOND[i]
            sched[int(c)] = [a] * rounds if kind == "static" else [a] * half + [b] * (rounds - half)
        return sched
    types = [SIGN, NOISE, LABEL]
    for i, c in enumerate(mal):
        a = types[i % 3]
        if kind == "static":
            sched[int(c)] = [a] * rounds
        else:
            b = [t for t in types if t != a][int(rng.integers(0, 2))]
            sched[int(c)] = [a] * half + [b] * (rounds - half)
    return sched


class Attacker:
    def __init__(self, schedule, src=1, dst=7, noise_mult=2.0, seed=0, src_mode="fixed", stealth_z=1.0):
        self.schedule, self.src, self.dst, self.noise_mult = schedule, src, dst, noise_mult
        self.src_mode, self.stealth_z = src_mode, stealth_z
        self.gen = torch.Generator().manual_seed(seed + 77)
        self.flipped = {}       # (client, round) -> number of labels actually changed
        self.flip_src = {}      # (client, round) -> source class used

    def label(self, c, r):
        s = self.schedule.get(int(c))
        return BENIGN if s is None else s[r - 1]

    def poison_data(self, c, r, y):
        if self.label(c, r) != LABEL:
            return y
        y = y.clone()
        if self.src_mode == "auto":  # attack the class the client holds most of, so the attack is effective
            src = int(torch.bincount(y, minlength=10).argmax())
            dst = (src + 6) % 10
        else:
            src, dst = self.src, self.dst
        m = y == src
        self.flipped[(int(c), r)] = int(m.sum())
        self.flip_src[(int(c), r)] = src
        y[m] = dst
        return y

    def poison_update(self, c, r, d):
        t = self.label(c, r)
        if t == SIGN:
            return -d
        if t == NOISE:
            return d + torch.randn(d.shape, generator=self.gen) * d.std() * self.noise_mult
        return d

    def finalize(self, r, chosen, deltas):
        """Colluding stealthy attackers submit mean - z*std*sign(mean) of the honest-looking updates
        (small, in-distribution shift in the spirit of Baruch et al., 2019)."""
        idx = [i for i, c in enumerate(chosen) if self.label(c, r) == STEALTH]
        if not idx:
            return deltas
        honest = [i for i, c in enumerate(chosen) if self.label(c, r) in (BENIGN, STEALTH)]
        H = torch.stack([deltas[i] for i in honest])
        mu, sd = H.mean(0), H.std(0)
        m = mu - self.stealth_z * sd * torch.sign(mu)
        out = list(deltas)
        for i in idx:
            out[i] = m.clone()
        return out
