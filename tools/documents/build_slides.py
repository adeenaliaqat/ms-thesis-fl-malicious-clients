"""Build the defence deck (PPTX with speaker notes), a PDF handout, PNG previews and the speaker script.

Run: python tools/documents/build_slides.py        (needs python-pptx, matplotlib, pymupdf; Edge for the PDF)
Slides are described once as geometry (inches) and rendered both to PPTX and to HTML (-> PDF -> PNG) so the layout can be checked.
"""
import html
import os
import re
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pymupdf
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "defence"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
W, H = 13.333, 7.5
NAVY, TEAL, ORANGE, RED = "14213D", "1B998B", "E07A1F", "C0392B"
GREY, LIGHT, MID, WHITE, INK = "5C6670", "F2F5F8", "DDE3EA", "FFFFFF", "1F2933"
FONT = "Calibri"

# ------------------------------------------------------------------ charts
plt.rcParams.update({"font.family": ["Calibri", "Arial", "DejaVu Sans"], "font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9AA5B1", "axes.labelcolor": "#323F4B", "xtick.color": "#323F4B", "ytick.color": "#323F4B"})
C_NAVY, C_TEAL, C_ORANGE, C_GREY, C_RED = "#" + NAVY, "#" + TEAL, "#" + ORANGE, "#9AA5B1", "#" + RED


def labels(ax, bars, fmt="{:.2f}", dy=0.01, size=12):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + dy, fmt.format(b.get_height()), ha="center", va="bottom", fontsize=size, color="#1F2933")


def fig_identifiability():
    f, ax = plt.subplots(figsize=(7.0, 4.3))
    x = ["Strong skew\n(alpha 0.1)", "Moderate\n(alpha 0.5)", "Near-IID\n(alpha 100)"]
    b = ax.bar(x, [0.908, 0.974, 0.996], color=[C_ORANGE, C_TEAL, C_TEAL], width=0.55)
    labels(ax, b, "{:.2f}")
    ax.set_ylim(0.8, 1.03)
    ax.set_ylabel("Macro-F1 (held-out seeds)")
    f.tight_layout()
    f.savefig(FIG / "identifiability.png", dpi=200)
    plt.close(f)


def fig_bad_vs_different():
    f, (a, b2) = plt.subplots(1, 2, figsize=(7.4, 4.0))
    x = ["10%", "20%", "30%"]
    bars = a.bar(x, [2.3, 3.3, 6.0], color=C_ORANGE, width=0.55)
    labels(a, bars, "{:.1f}%", 0.12)
    a.set_title("Honest client-rounds accused", fontsize=13, loc="left")
    a.set_xlabel("Share of attackers")
    a.set_ylim(0, 7.5)
    bars = b2.bar(x, [0.86, 0.73, 0.53], color=C_NAVY, width=0.55)
    labels(b2, bars, "{:.2f}", 0.015)
    b2.set_title("Label-flip recall", fontsize=13, loc="left")
    b2.set_xlabel("Share of attackers")
    b2.set_ylim(0, 1.05)
    f.tight_layout()
    f.savefig(FIG / "bad_vs_different.png", dpi=200)
    plt.close(f)


def fig_peer():
    f, axs = plt.subplots(1, 3, figsize=(8.2, 3.9))
    data = [("Macro-F1", (0.908, 0.936), "{:.3f}", (0.85, 0.96)), ("Label-flip recall", (0.739, 0.811), "{:.3f}", (0.6, 0.9)),
            ("Honest accused (%)", (3.8, 2.5), "{:.1f}", (0, 4.8))]
    for ax, (t, v, fmt, yl) in zip(axs, data):
        bars = ax.bar(["Base", "+ peers"], v, color=[C_GREY, C_TEAL], width=0.55)
        labels(ax, bars, fmt, (yl[1] - yl[0]) * 0.015)
        ax.set_title(t, fontsize=13, loc="left")
        ax.set_ylim(*yl)
    f.tight_layout()
    f.savefig(FIG / "peer_features.png", dpi=200)
    plt.close(f)


def fig_unseen():
    f, ax = plt.subplots(figsize=(7.0, 3.9))
    names = ["Stealth", "Sign flip", "Noise", "Label flip"]
    vals = [100.0, 99.8, 96.7, 7.7]
    bars = ax.barh(names[::-1], vals[::-1], color=[C_ORANGE, C_TEAL, C_TEAL, C_TEAL], height=0.55)
    for b, v in zip(bars, vals[::-1]):
        ax.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=13)
    ax.set_xlim(0, 118)
    ax.set_xlabel("Unseen attack flagged as an attack (alpha 0.1)")
    f.tight_layout()
    f.savefig(FIG / "unseen_types.png", dpi=200)
    plt.close(f)


def fig_closed():
    f, ax = plt.subplots(figsize=(7.4, 4.2))
    names = ["No defence", "Median", "Hard\nbinary", "Soft\nbinary", "Class-\naware", "Oracle"]
    vals = [0.854, 0.687, 0.914, 0.910, 0.922, 0.936]
    cols = [C_GREY, C_GREY, C_NAVY, C_NAVY, C_TEAL, C_ORANGE]
    bars = ax.bar(names, vals, color=cols, width=0.6)
    labels(ax, bars, "{:.3f}", 0.008, 11)
    ax.axhline(0.943, color=C_RED, ls="--", lw=1.2)
    ax.text(-0.45, 0.951, "no attack: 0.943", ha="left", color=C_RED, fontsize=11)
    ax.set_ylim(0.6, 1.0)
    ax.set_ylabel("Global accuracy (alpha 0.1, 18 seeds)")
    f.tight_layout()
    f.savefig(FIG / "closed_loop.png", dpi=200)
    plt.close(f)


# ------------------------------------------------------------------ element model
class Slide:
    def __init__(self, notes="", bg=WHITE):
        self.items, self.notes, self.bg = [], notes, bg

    def rect(self, x, y, w, h, fill=LIGHT, radius=0.08, line=None):
        self.items.append(("rect", x, y, w, h, fill, radius, line))

    def text(self, x, y, w, h, paras, size=18, color=INK, bold=False, align="l", anchor="t", bullet=False, space=6, lh=1.12):
        if isinstance(paras, str):
            paras = [paras]
        self.items.append(("text", x, y, w, h, paras, size, color, bold, align, anchor, bullet, space, lh))

    def image(self, x, y, w, path):
        self.items.append(("img", x, y, w, path))


def parse_runs(s, color, bold):
    """'**bold** normal' -> [(text, bold, color)]"""
    out = []
    for i, part in enumerate(re.split(r"\*\*", s)):
        if part:
            out.append((part, bold or i % 2 == 1, color))
    return out


def header(s, title, sub=None):
    s.rect(0, 0, 0.22, H, TEAL, 0)
    s.text(0.75, 0.42, 11.9, 0.8, title, size=32, color=NAVY, bold=True, anchor="m")
    if sub:
        s.text(0.75, 1.18, 11.9, 0.45, sub, size=17, color=GREY)
    s.rect(0.75, 1.72 if sub else 1.38, 1.1, 0.06, TEAL, 0)


def card(s, x, y, w, h, head, body, accent=TEAL, hs=20, bs=16):
    s.rect(x, y, w, h, LIGHT, 0.06)
    s.rect(x, y, 0.09, h, accent, 0)
    s.text(x + 0.3, y + 0.18, w - 0.5, 0.55, head, size=hs + 1, color=NAVY, bold=True)
    s.text(x + 0.3, y + 0.82, w - 0.5, h - 0.95, body, size=bs + 3, color=INK, lh=1.12, space=8)


def stat(s, x, y, w, h, big, small, color=TEAL):
    s.rect(x, y, w, h, LIGHT, 0.08)
    s.text(x + 0.15, y + 0.2, w - 0.3, h * 0.5, big, size=36, color=color, bold=True, align="c", anchor="m")
    s.text(x + 0.2, y + h * 0.58, w - 0.4, h * 0.38, small, size=16, color=GREY, align="c", lh=1.1)


# ------------------------------------------------------------------ slides
def build_slides():
    S = []

    s = Slide(bg=NAVY, notes=(
        "Good morning. My name is Adeena Ali, and this is my thesis synopsis on detecting and classifying malicious clients in federated learning. "
        "Dr. Mubbashar Saddique is my supervisor. In the next fifteen minutes I will explain the problem, what I tested so far, what the results say honestly, "
        "and what I plan to do in the thesis. I will also say clearly where the evidence is weak."))
    s.rect(0, 0, W, H, NAVY, 0)
    s.rect(5.67, 2.75, 2.0, 0.07, TEAL, 0)
    s.text(1.2, 0.9, 10.9, 1.8, "A Federated Learning Framework for Multi-Class Detection and Classification of Malicious Clients in Distributed Networks",
           size=34, color=WHITE, bold=True, align="c", anchor="m", lh=1.15)
    s.text(1.2, 3.05, 10.9, 0.6, "MS Data Science: thesis synopsis defence", size=22, color="BFD7EA", align="c")
    s.text(1.2, 4.35, 10.9, 0.5, "Adeena Ali (70189155)", size=24, color=WHITE, bold=True, align="c")
    s.text(1.2, 4.9, 10.9, 0.45, "The University of Lahore", size=18, color="BFD7EA", align="c")
    s.text(1.2, 5.4, 10.9, 0.45, "Supervisor: Dr. Mubbashar Saddique", size=18, color="BFD7EA", align="c")
    s.text(1.2, 6.4, 10.9, 0.4, "December 2026", size=15, color="8FA3B8", align="c")
    S.append(s)

    s = Slide(notes=(
        "In federated learning many clients train a shared model, but the server never sees their data, only the model updates they send. "
        "That is good for privacy, but it creates a security problem: a malicious client can poison the shared model by sending a bad update, "
        "for example by flipping signs, adding noise, or training on flipped labels. The difficulty is that an honest client with unusual data also looks different from the others. "
        "Most defences answer one question, is this client bad. I ask more: which kind of attack is it, how sure are we, and what does it cost an honest client if we are wrong."))
    header(s, "The problem: the server only sees updates")
    card(s, 0.75, 1.95, 3.85, 2.95, "Federated learning", "Clients train locally and send model updates. The server averages them. Raw data never leaves the client.", TEAL)
    card(s, 4.75, 1.95, 3.85, 2.95, "Poisoning", "A malicious client sends a crafted update (flipped signs, noise, flipped labels) and corrupts the shared model.", ORANGE)
    card(s, 8.75, 1.95, 3.85, 2.95, "Bad versus different", "An honest client with unusual data also looks odd. Accusing it wrongly has a real cost.", NAVY)
    s.rect(0.75, 5.25, 11.85, 1.3, NAVY, 0.06)
    s.text(1.1, 5.3, 11.15, 1.2, "Most defences ask: is this client bad?  This thesis asks: **which kind of attack, how sure, and at what cost to honest clients?**",
           size=22, color=WHITE, anchor="m", lh=1.2)
    S.append(s)

    s = Slide(notes=(
        "A natural question is why we do not just use encryption, signatures or secure aggregation. Those tools prove who sent an update and that it was not changed in transit. "
        "But a correctly signed update can still be poisoned. Secure aggregation even hides individual updates, which makes inspecting them harder. "
        "So the remaining gap is behavioural: judging the content of valid updates. That is what this thesis studies."))
    header(s, "Why not just encryption or secure aggregation?")
    card(s, 0.75, 1.95, 5.75, 3.3, "What cryptography gives", ["Who sent the update", "That it was not altered in transit", "Hidden individual updates (secure aggregation)"], TEAL)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    card(s, 6.85, 1.95, 5.75, 3.3, "What it cannot do", ["A signed, encrypted update can still be poisoned", "Hiding updates makes inspection harder", "It does not tell a bad client from an unusual one"], ORANGE)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    s.rect(0.75, 5.6, 11.85, 1.0, NAVY, 0.06)
    s.text(1.1, 5.6, 11.15, 1.0, "The gap is behavioural: judging the **content** of valid updates.", size=22, color=WHITE, anchor="m")
    S.append(s)

    s = Slide(notes=(
        "I have four research questions. First, identifiability: how well can the attack type be told from updates alone, and where is it indistinguishable from honest heterogeneity. "
        "Second, switching: what happens when an attacker changes attack. Third, calibrated abstention: can a confidence threshold control false accusations, and what does it cost in recall. "
        "Fourth, transfer to a network-traffic benchmark, which I have not run yet. Separately, I looked at whether acting on the attack type improves the global model, "
        "but I treat that as exploratory, not as a claim."))
    header(s, "Research questions")
    qs = [("RQ1  Identifiability", "How well can the attack type be named from updates alone, and where is it confused with honest heterogeneity?", TEAL),
          ("RQ2  Switching", "How much does naming degrade after a client changes its attack, and does decayed history help?", TEAL),
          ("RQ3  Calibrated abstention", "Can a confidence threshold control false accusations, and what does it cost in recall?", TEAL),
          ("RQ4  Transfer", "Do the findings hold on a network-traffic benchmark (N-BaIoT)? Planned, not yet run.", ORANGE)]
    for i, (h_, b_, c_) in enumerate(qs):
        card(s, 0.75 + (i % 2) * 6.0, 1.95 + (i // 2) * 2.2, 5.85, 2.0, h_, b_, c_, 19, 16)
    s.text(0.75, 6.4, 11.85, 0.5, "Exploratory, no hypothesis: does acting on the attack type improve the global model?", size=16, color=GREY)
    S.append(s)

    s = Slide(notes=(
        "This is the Level 1 detector. For every client in every round, the server computes twelve features from the update: similarity to the median update, similarity to the client's own previous update, "
        "norm ratio, sign agreement, output-layer statistics, and a decayed history of each. A random forest classifier labels the client as benign, sign flip, noise, label flip or stealth. "
        "If the confidence is low it abstains, and persistent suspects are flagged for a human to review. It never blocks anyone automatically. It is a research prototype."))
    header(s, "Approach: a Level 1 detector on the server")
    steps = ["Client\nupdates", "12 features\nper client-round", "Random forest\n5 classes", "Abstain if\nnot confident", "Flag for\nhuman review"]
    for i, t in enumerate(steps):
        x = 0.75 + i * 2.43
        s.rect(x, 2.15, 2.05, 1.35, TEAL if i != 3 else ORANGE, 0.1)
        s.text(x + 0.05, 2.15, 1.95, 1.35, t.split("\n"), size=17, color=WHITE, bold=True, align="c", anchor="m", space=0)
        if i < 4:
            s.text(x + 2.05, 2.55, 0.38, 0.55, "\u203a", size=34, color=GREY, bold=True, align="c", anchor="m")
    s.text(0.75, 4.2, 11.85, 2.7, ["**Features:** similarity to the median and to the client's own history, norm ratio, sign agreement, output-layer statistics, plus a decayed history of each",
                                   "**Classes:** benign, sign flip, noise, label flip, stealth (two colluding clients)",
                                   "**Never blocks:** a statistical detector cannot justify permanent exclusion on its own"], size=20, bullet=True, space=12, lh=1.15)
    S.append(s)

    s = Slide(notes=(
        "This is what was actually run. A simulator with twenty clients and a small CNN of about eighteen thousand parameters, on MNIST and Fashion-MNIST, "
        "with Dirichlet label skew at three levels. Attackers are static, switch once, or alternate. In total about a thousand runs on one laptop CPU over about twelve hours, "
        "with fifteen to eighteen seeds per condition. Everything is a simulation, which gives control and repeatability, but it also limits what I can claim."))
    header(s, "What was run")
    stat(s, 0.75, 1.95, 2.85, 2.05, "1,006", "simulated runs")
    stat(s, 3.8, 1.95, 2.85, 2.05, "15 to 18", "seeds per condition")
    stat(s, 6.85, 1.95, 2.85, 2.05, "20", "clients, CNN with 18,378 parameters")
    stat(s, 9.9, 1.95, 2.7, 2.05, "12 h", "on one laptop CPU")
    s.text(0.75, 4.4, 11.85, 2.5, ["**Data:** MNIST and Fashion-MNIST with Dirichlet label skew, alpha 0.1 (strong), 0.5, 100 (near-IID)",
                                    "**Attackers:** 10, 20 and 30% of clients; static, switching and alternating schedules",
                                    "**Fair testing:** leave-one-seed-out and grouped cross-validation, so no seed is in both training and testing"], size=20, bullet=True, space=12, lh=1.15)
    S.append(s)

    s = Slide(notes=(
        "First result: heterogeneity dominates. When clients are nearly identical, the detector names the attack almost perfectly, macro-F1 about one. "
        "At moderate skew it is 0.97, and at strong skew it drops to 0.91 with about four percent of honest rounds accused. "
        "The weak class is label flipping, because a label flip changes only a few output-layer rows and looks like honest heterogeneity. "
        "Switching and alternating attackers gave similar scores, so the detector is not simply fooled by a change of attack."))
    header(s, "Result 1: heterogeneity decides how well attacks can be named")
    s.image(0.75, 1.9, 7.4, str(FIG / "identifiability.png"))
    stat(s, 8.55, 1.95, 4.05, 1.45, "3.8%", "honest rounds accused at strong skew (1.0% and 0% at the other levels)", ORANGE)
    stat(s, 8.55, 3.6, 4.05, 1.45, "0.74", "label-flip recall at strong skew: the weak class", ORANGE)
    stat(s, 8.55, 5.25, 4.05, 1.45, "5 to 8 pts", "macro-F1 lost when trained on static attackers, tested on switching", NAVY)
    S.append(s)

    s = Slide(notes=(
        "Second result, and the heart of the thesis. At strong skew, the more attackers there are, the more honest clients are wrongly accused, from 2.3 to 6 percent, "
        "and the harder label flipping becomes to detect, recall falling from 0.86 to 0.53. Honest clients with unusual data are being mistaken for attackers. "
        "That is the bad-versus-different problem, and it is why I include calibrated abstention and a human review step instead of automatic blocking."))
    header(s, "Result 2: bad versus different")
    s.image(0.75, 1.95, 8.1, str(FIG / "bad_vs_different.png"))
    card(s, 9.2, 1.95, 3.4, 4.55, "What it means", ["More attackers, more honest clients accused", "Label flips are the first to hide", "So: abstain when unsure, flag for review, never auto-block"], ORANGE, 19, 16)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    s.text(0.75, 6.5, 8.1, 0.4, "Strong skew (alpha 0.1), 15 seeds, MNIST grid.", size=13, color=GREY)
    S.append(s)

    s = Slide(notes=(
        "I then tried to improve label-flip detection using the saved raw updates, without rerunning the simulator. Adding features that compare each client to its nearest peers raised label-flip recall "
        "from 0.74 to 0.81 and macro-F1 from 0.91 to 0.94, and cut false accusations from 3.8 to 2.5 percent. "
        "After Holm correction the macro-F1 gain is significant, but the recall gain is not, so I call this promising, not settled. "
        "On Fashion-MNIST the false-accusation drop at strong skew is significant, but the other gains are not."))
    header(s, "Result 3: peer-relative features help, but the evidence is partial")
    s.image(0.75, 1.9, 8.4, str(FIG / "peer_features.png"))
    card(s, 9.4, 1.95, 3.2, 4.55, "Honest reading", ["Macro-F1 gain: significant after Holm correction", "Label-flip recall gain: p = 0.08, not settled", "Fashion-MNIST: fewer false accusations (adjusted p = 0.035)"], TEAL, 18, 15)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    s.text(0.75, 6.2, 8.4, 0.4, "Strong skew (alpha 0.1). Cross-validation by seed, MNIST grid, 15 seeds.", size=13, color=GREY)
    S.append(s)

    s = Slide(notes=(
        "A fair worry is that I trained the detector on my own attacks. So I retrained it with one attack type removed and tested on that unseen type. "
        "Unseen outlier attacks, sign flip, noise and stealth, were flagged as attacks in 97 to 100 percent of rounds at strong skew. "
        "But an unseen label flip was called benign in 92 percent of rounds. So the detector generalises to new attacks that behave like outliers, but not to attacks that look like honest heterogeneity. "
        "Also, unseen types get assigned to known classes, so type naming itself does not generalise."))
    header(s, "Result 4: unseen attack types")
    s.image(0.75, 1.95, 7.5, str(FIG / "unseen_types.png"))
    card(s, 8.6, 1.95, 4.0, 4.55, "Reading", ["New outliers are found even if never seen", "New honest-looking attacks are missed", "Unseen types are named as known classes: naming does not generalise"], ORANGE, 19, 16)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    s.text(0.75, 6.2, 7.5, 0.4, "Detector retrained without the tested type; MNIST grid, 15 seeds.", size=13, color=GREY)
    S.append(s)

    s = Slide(notes=(
        "Does naming the attack improve the global model? I report this as exploratory. Excluding detected clients helps a lot compared with no defence or the median. "
        "Class-aware handling beats plain exclusion by only about 0.8 accuracy points at strong skew, which is significant over eighteen seeds, but small, and it vanishes at milder skew. "
        "Soft down-weighting is no better than hard exclusion. So I do not claim that attribution improves the global model; the value of naming is in reporting and triage."))
    header(s, "Exploratory: does acting on the attack type help?", "Honest answer: only a little, and only at strong skew")
    s.image(0.75, 2.0, 7.9, str(FIG / "closed_loop.png"))
    card(s, 9.0, 2.0, 3.6, 4.5, "Reading", ["Excluding attackers helps a lot", "Class-aware vs hard binary: +0.008 (15 of 18 seeds)", "Soft vs hard: no difference (p = 0.93)", "Not a headline claim"], TEAL, 19, 15)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    S.append(s)

    s = Slide(notes=(
        "Because I ran many comparisons, I applied a Holm correction over the eleven key claims. Eight survive. Three do not: soft versus hard binary, class-aware versus binary at near-IID data, "
        "and the label-flip recall gain from the peer features. I also recomputed the main p-values from the raw run files and they reproduced exactly. "
        "I would rather show you the three that failed than hide them."))
    header(s, "What survives statistical correction")
    card(s, 0.75, 1.95, 7.2, 4.65, "8 of 11 key claims hold (Holm-corrected)", ["Class-aware beats hard binary and soft binary at alpha 0.1", "History features lower false accusations and raise macro-F1", "Decayed history alone is worse than single-round",
                                                                          "Persistence lowers recall (k = 2 and 3)", "Peer features raise macro-F1 at alpha 0.1 and 0.5"], TEAL, 20, 16)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    card(s, 8.25, 1.95, 4.35, 4.65, "3 do not", ["Soft vs hard binary (p = 0.93)", "Class-aware vs binary at alpha 100 (adjusted p = 0.057)", "Peer-feature label-flip recall gain (adjusted p = 0.16)"], ORANGE, 20, 16)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    s.text(0.75, 6.75, 11.85, 0.35, "p-values were recomputed from the raw run files and reproduced exactly.", size=13, color=GREY)
    S.append(s)

    s = Slide(notes=(
        "I also packaged the detector as a small command-line audit tool. It reads logged updates and writes a per-client, per-round report with class probabilities, an uncertain flag, and a review flag. "
        "Trained without one seed and tested on twenty-seven held-out runs, it accused at most two percent of honest rounds and its review flag found all 108 attacker clients with no honest client flagged. "
        "That is one held-out seed in the training setting. Applied to Fashion-MNIST without retraining it accused 7.8 percent of honest rounds at strong skew, "
        "and on weaker attacks it caught only 68 percent. So the detector must be calibrated on the target setting."))
    header(s, "Prototype audit tool: needs calibration")
    stat(s, 0.75, 1.95, 3.7, 1.9, "0 to 2.2%", "honest rounds accused (27 held-out runs)")
    stat(s, 4.8, 1.95, 3.7, 1.9, "108 / 108", "attacker clients found, 0 honest clients flagged")
    stat(s, 8.85, 1.95, 3.75, 1.9, "95%", "attacker rounds caught and typed correctly")
    card(s, 0.75, 4.2, 11.85, 2.35, "Where it breaks (same model, no retraining)",
         ["Fashion-MNIST at strong skew: 7.8% of honest rounds accused, 23 honest clients flagged", "Weaker attacks: only 68% of attacker rounds caught at strong skew",
          "Conclusion: calibrate on the target setting; the in-setting result is a sanity check, not proof"], ORANGE, 19, 16)
    s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    S.append(s)

    s = Slide(notes=(
        "I ran a structured search of arXiv, OpenAlex and Crossref, 24 query strings, and read the closest papers in full where I could. "
        "TMRGNN, from 2026, detects malicious clients over time, but it outputs one anomaly score and a binary vote. MUD-HoG separates groups of clients by rules and lists varying attack types and role switching as future work. "
        "Ma et al. work on label flipping with IID data. ABC-FL separates anomalous from benign clients. I found no paper that reports naming the attack type with false-accusation cost and abstention. "
        "I state that as to our knowledge, because the paywalled databases are still to be searched."))
    header(s, "Related work and the gap")
    rows = [("TMRGNN (2026)", "Graph network plus GRU; early, delayed and drift attacks", "One anomaly score, binary vote; no attack type"),
            ("MUD-HoG (2022)", "Rule-based groups: untargeted, targeted, unreliable", "No type confusion matrix, no abstention; switching is future work"),
            ("Ma et al. (2025)", "Output-layer clustering against multi-label flipping", "IID data only; label flipping only; binary"),
            ("ABC-FL (2022)", "Anomalous vs benign clients under non-IID data", "Binary; one backdoor attack")]
    s.rect(0.75, 1.85, 11.85, 0.55, NAVY, 0.05)
    s.text(0.95, 1.85, 3.0, 0.55, "Paper", size=15, color=WHITE, bold=True, anchor="m")
    s.text(4.1, 1.85, 4.2, 0.55, "What it does", size=15, color=WHITE, bold=True, anchor="m")
    s.text(8.5, 1.85, 4.0, 0.55, "Gap", size=15, color=WHITE, bold=True, anchor="m")
    for i, (a, b, c) in enumerate(rows):
        y = 2.5 + i * 0.93
        s.rect(0.75, y, 11.85, 0.85, LIGHT, 0.05)
        s.text(0.95, y, 3.0, 0.85, a, size=16, color=NAVY, bold=True, anchor="m")
        s.text(4.1, y, 4.2, 0.85, b, size=15, anchor="m", lh=1.1)
        s.text(8.5, y, 4.0, 0.85, c, size=15, anchor="m", lh=1.1)
    s.text(0.75, 6.35, 11.85, 0.45, "To our knowledge none names the attack type with false-accusation cost and abstention (paywalled databases still to search).",
           size=14, color=GREY, lh=1.1)
    S.append(s)

    s = Slide(notes=(
        "I want to be direct about the limits. This is a simulation with one small model and twenty clients. The four attacks are my own designs, and the detector was trained on them. "
        "The network-traffic benchmark is planned but not run, so the phrase distributed networks in the title is ahead of the evidence until that is done. "
        "Novelty is stated as to our knowledge. And many comparisons mean that only the key claims are corrected. These are the reasons the thesis plan includes the network benchmark and calibration on the target setting."))
    header(s, "Limits, stated plainly")
    items = [("Simulation only", "One small CNN, 20 clients, MNIST-sized data", ORANGE), ("Author-designed attacks", "The detector is trained on the attacks I wrote; held-out types tested", ORANGE),
             ("No network data yet", "N-BaIoT is planned; the title is ahead of the evidence", RED), ("Novelty is provisional", "To our knowledge; paywalled databases still to search", ORANGE),
             ("Multiple comparisons", "Only the 11 key claims are corrected", ORANGE), ("False accusations are real", "2 to 12% of honest rounds at strong skew", RED)]
    for i, (h_, b_, c_) in enumerate(items):
        card(s, 0.75 + (i % 3) * 4.0, 1.95 + (i // 3) * 2.45, 3.85, 2.25, h_, b_, c_, 19, 15)
    S.append(s)

    s = Slide(notes=(
        "The plan fits three months on a laptop. In month one I finish the structured literature search, check the N-BaIoT download, and fix the attacks and baselines. "
        "In month two I add the improved features, calibrated abstention and the network benchmark. In month three I run the cross-dataset evaluation, write up, and release the code. "
        "The main risks are that the network benchmark may need rescoping and that label-flip gains may stay small, and I will report either outcome."))
    header(s, "Plan: three months on a laptop")
    plan = [("Month 1", ["Finish the literature search (paywalled databases)", "Check N-BaIoT size and download", "Freeze attacks and baselines"]),
            ("Month 2", ["Peer features and calibrated abstention", "Network benchmark pipeline", "Held-out attack types at scale"]),
            ("Month 3", ["Cross-dataset evaluation", "Thesis write-up", "Open-source release of the detector"])]
    for i, (h_, b_) in enumerate(plan):
        card(s, 0.75 + i * 4.0, 1.95, 3.85, 3.5, h_, b_, TEAL, 22, 16)
        s.items[-1] = ("text",) + s.items[-1][1:11] + (True,) + s.items[-1][12:]
    s.rect(0.75, 5.8, 11.85, 0.95, LIGHT, 0.06)
    s.text(1.05, 5.8, 11.25, 0.95, "**Risks:** the network benchmark may need rescoping; label-flip gains may stay small. Either outcome will be reported.", size=17, anchor="m")
    S.append(s)

    s = Slide(notes=(
        "To summarise the contribution. First, a reproducible client-level evaluation that reports false accusations of honest clients, not just recall. "
        "Second, a map of when attack types can and cannot be told from honest heterogeneity, including attackers that switch and attack types never seen in training. "
        "Third, an open-source prototype that audits logged updates and flags clients for review. "
        "This is a Level 1 detector, a research prototype, not a finished product, and I have been careful to say where the evidence stops."))
    header(s, "Contributions")
    card(s, 0.75, 1.95, 3.85, 3.9, "1  Evaluation", "A reproducible client-level protocol that reports the false-accusation cost to honest clients.", TEAL, 22, 17)
    card(s, 4.75, 1.95, 3.85, 3.9, "2  A map", "When attack types can and cannot be told from honest heterogeneity: switching attackers and unseen types included.", TEAL, 22, 17)
    card(s, 8.75, 1.95, 3.85, 3.9, "3  A prototype", "Open-source audit tool that reports class probabilities and flags clients for human review.", TEAL, 22, 17)
    s.text(0.75, 6.2, 11.85, 0.5, "Code, logs and results: github.com/adeenaliaqat/ms-thesis-fl-malicious-clients", size=15, color=GREY)
    S.append(s)

    s = Slide(bg=NAVY, notes="Thank you. I would be glad to take questions, and I will say clearly if something is outside what I have tested.")
    s.rect(0, 0, W, H, NAVY, 0)
    s.rect(5.67, 3.55, 2.0, 0.07, TEAL, 0)
    s.text(1.2, 2.2, 10.9, 1.2, "Thank you", size=48, color=WHITE, bold=True, align="c", anchor="m")
    s.text(1.2, 3.9, 10.9, 0.7, "Questions", size=28, color="BFD7EA", align="c")
    s.text(1.2, 6.2, 10.9, 0.5, "Adeena Ali  |  Dr. Mubbashar Saddique  |  The University of Lahore", size=15, color="8FA3B8", align="c")
    S.append(s)
    return S


# ------------------------------------------------------------------ renderers
def rgb(h):
    return RGBColor.from_string(h)


def render_pptx(slides, path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    blank = prs.slide_layouts[6]
    for n, sl in enumerate(slides, 1):
        s = prs.slides.add_slide(blank)
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = rgb(sl.bg)
        for it in sl.items:
            if it[0] == "rect":
                _, x, y, w, h, fill, rad, line = it
                shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rad else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
                if rad:
                    shp.adjustments[0] = min(0.5, rad * 1.0 / min(w, h) * 1.0)
                shp.fill.solid()
                shp.fill.fore_color.rgb = rgb(fill)
                shp.line.fill.background()
                shp.shadow.inherit = False
            elif it[0] == "text":
                _, x, y, w, h, paras, size, color, bold, align, anchor, bullet, space, lh = it
                tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
                tf = tb.text_frame
                tf.word_wrap = True
                tf.margin_left = tf.margin_right = Inches(0.04)
                tf.margin_top = tf.margin_bottom = Inches(0.02)
                tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE}[anchor]
                for i, para in enumerate(paras):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER}[align]
                    p.line_spacing = lh
                    p.space_after = Pt(space)
                    for t, b, c in parse_runs(para, color, bold):
                        r = p.add_run()
                        r.text = t
                        r.font.size = Pt(size)
                        r.font.bold = b
                        r.font.name = FONT
                        r.font.color.rgb = rgb(c)
                    if bullet:
                        pPr = p._p.get_or_add_pPr()
                        ind = int(0.3 * 914400)
                        pPr.set("marL", str(ind))
                        pPr.set("indent", str(-ind))
                        bu = etree.SubElement(pPr, qn("a:buChar"))
                        bu.set("char", "\u2022")
            else:
                _, x, y, w, path_ = it
                s.shapes.add_picture(path_, Inches(x), Inches(y), width=Inches(w))
        # footer
        if n not in (1, len(slides)):
            ft = s.shapes.add_textbox(Inches(0.75), Inches(7.08), Inches(8), Inches(0.3))
            ft.text_frame.text = "Adeena Ali  |  MS thesis synopsis defence"
            r = ft.text_frame.paragraphs[0].runs[0]
            r.font.size, r.font.name, r.font.color.rgb = Pt(11), FONT, rgb("8A94A0")
            nb = s.shapes.add_textbox(Inches(11.9), Inches(7.08), Inches(0.7), Inches(0.3))
            nb.text_frame.text = str(n)
            nb.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
            r = nb.text_frame.paragraphs[0].runs[0]
            r.font.size, r.font.name, r.font.color.rgb = Pt(11), FONT, rgb("8A94A0")
        s.notes_slide.notes_text_frame.text = sl.notes
    prs.save(path)


def render_html(slides):
    px = 96
    out = ["<html><head><meta charset='utf-8'><style>@page{size:13.333in 7.5in;margin:0}body{margin:0;font-family:Calibri,'Segoe UI',Arial,sans-serif}"
           ".s{position:relative;width:13.333in;height:7.5in;overflow:hidden;page-break-after:always}.a{position:absolute;box-sizing:border-box}"
           ".p{display:flex}.b{flex:none}</style></head><body>"]
    for n, sl in enumerate(slides, 1):
        out.append(f"<div class='s' style='background:#{sl.bg}'>")
        for it in sl.items:
            if it[0] == "rect":
                _, x, y, w, h, fill, rad, line = it
                r = f"border-radius:{rad}in;" if rad else ""
                out.append(f"<div class='a' style='left:{x}in;top:{y}in;width:{w}in;height:{h}in;background:#{fill};{r}'></div>")
            elif it[0] == "text":
                _, x, y, w, h, paras, size, color, bold, align, anchor, bullet, space, lh = it
                jc = {"t": "flex-start", "m": "center"}[anchor]
                body = []
                for para in paras:
                    runs = "".join(f"<span style='font-weight:{700 if b else 400};color:#{c}'>{html.escape(t).replace(chr(10), '<br>')}</span>" for t, b, c in parse_runs(para, color, bold))
                    ta = {"l": "left", "c": "center"}[align]
                    if bullet:
                        body.append(f"<div class='p' style='margin-bottom:{space}pt;text-align:{ta}'><span class='b' style='width:0.3in'>\u2022</span><span>{runs}</span></div>")
                    else:
                        body.append(f"<div style='margin-bottom:{space}pt;text-align:{ta}'>{runs}</div>")
                out.append(f"<div class='a' style='left:{x}in;top:{y}in;width:{w}in;height:{h}in;padding:0.02in 0.04in;display:flex;flex-direction:column;justify-content:{jc};"
                           f"font-size:{size}pt;line-height:{lh * 1.2:.3f}'><div>{''.join(body)}</div></div>")
            else:
                _, x, y, w, p_ = it
                out.append(f"<img class='a' style='left:{x}in;top:{y}in;width:{w}in' src='file:///{p_.replace(chr(92), '/')}'>")
        if n not in (1, len(slides)):
            out.append(f"<div class='a' style='left:0.75in;top:7.08in;font-size:11pt;color:#8A94A0'>Adeena Ali &nbsp;|&nbsp; MS thesis synopsis defence</div>")
            out.append(f"<div class='a' style='left:11.9in;top:7.08in;width:0.7in;text-align:right;font-size:11pt;color:#8A94A0'>{n}</div>")
        out.append("</div>")
    out.append("</body></html>")
    return "".join(out)


def main():
    for f in (fig_identifiability, fig_bad_vs_different, fig_peer, fig_unseen, fig_closed):
        f()
    slides = build_slides()
    render_pptx(slides, OUT / "Defence_Slides.pptx")
    (OUT / "speaker_script.md").write_text("# Speaker script\n\nOne block per slide, in the order shown. Say it in your own words; keep every number and caveat.\n\n" +
                                           "\n\n".join(f"## Slide {i}\n\n{s.notes}" for i, s in enumerate(slides, 1)) + "\n", encoding="utf8")
    h = OUT / "_slides.html"
    h.write_text(render_html(slides), encoding="utf8")
    edge = next(p for p in [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"] if os.path.exists(p))
    pdf = OUT / "Defence_Slides.pdf"
    subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", h.as_uri()], check=True, timeout=180)
    h.unlink()
    d = pymupdf.open(pdf)
    prev = OUT / "_preview"
    prev.mkdir(exist_ok=True)
    for i, pg in enumerate(d, 1):
        pg.get_pixmap(dpi=60).save(prev / f"s{i:02d}.png")
    print("slides", len(slides), "pdf pages", d.page_count)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
