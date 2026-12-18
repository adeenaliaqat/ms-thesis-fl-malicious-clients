from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.33), Inches(7.5)
NAVY = RGBColor(0x1F, 0x2A, 0x44)


def slide(title, bullets, notes=""):
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = title
    s.shapes.title.text_frame.paragraphs[0].font.size = Pt(34)
    s.shapes.title.text_frame.paragraphs[0].font.color.rgb = NAVY
    s.shapes.title.top, s.shapes.title.height = Inches(0.3), Inches(1.0)
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(11.9), Inches(5.5)).text_frame
    tb.word_wrap = True
    for i, b in enumerate(bullets):
        p = tb.paragraphs[0] if i == 0 else tb.add_paragraph()
        sub = b.startswith("-")
        p.text = ("    " if sub else "") + b.lstrip("- ")
        p.font.size = Pt(20 if sub else 24)
        p.space_after = Pt(10)
    s.notes_slide.notes_text_frame.text = notes


t = prs.slides.add_slide(prs.slide_layouts[0])
t.shapes.title.text = "A Federated Learning Framework for Multi-Class Detection and Classification of Malicious Clients in Distributed Networks"
t.shapes.title.text_frame.paragraphs[0].font.size = Pt(32)
t.placeholders[1].text = "Adeena Ali (70189155)\nMS Data Science, The University of Lahore\nSupervisor: Mubashar Siddique\nThesis synopsis defence, December 2026"

slide("The problem", [
    "Federated learning shares model updates, not data",
    "A malicious client can poison the shared model through its update",
    "Most defences answer one question: is this client bad?",
    "A server that must act needs more: what kind of attack, and how sure are we?",
    "Honest clients with unusual (non-IID) data look 'bad' too"],
    "Frame: bad versus different.")
slide("Why not just encryption or secure aggregation?", [
    "Hashing, signatures and encryption protect channel and identity",
    "A fully authenticated, encrypted client can still send a poisoned update",
    "Secure aggregation hides individual updates, which makes inspection harder",
    "So the gap is behavioural: judging the content of valid updates"])
slide("Research questions", [
    "RQ1 Can attack types be identified from updates alone, and how reliably?",
    "RQ2 What does a false accusation cost, and how does data heterogeneity drive it?",
    "RQ3 Does identification hold when attackers switch strategy, and can calibrated abstention help?",
    "RQ4 Does it transfer to a network-traffic benchmark (N-BaIoT)?",
    "Exploratory: does acting on the label improve the global model?"])
slide("Approach (Level 1 detector)", [
    "Server-side features from each update: similarity to median, to previous round, norm ratio, sign agreement, output-layer statistics",
    "Short-memory (EMA) view of each client's features",
    "Random forest classifies: benign, sign flip, noise, label flip, stealth",
    "Abstain when not confident; flag persistent suspects for human review",
    "Research prototype: it never blocks peers automatically"])
slide("Pilot study: what we actually ran", [
    "Simulator: 20 clients, small CNN (18k parameters), MNIST and Fashion-MNIST, Dirichlet label skew",
    "Attack schedules: static, switch after round 10, alternate every 5 rounds",
    "About 1,006 unattended runs over 12 h on a laptop CPU, 0 failures",
    "Grouped cross-validation by seed, 15 to 18 seeds per condition"],
    "Everything reported is from real outputs.")
slide("Result 1: identification and switching", [
    "Macro-F1 0.88 to 0.93 at strong skew (alpha 0.1), 0.96 to 0.98 at alpha 0.5, 0.99 to 1.0 near IID",
    "Training on static attackers only costs 5 to 8 macro-F1 points on switching attackers",
    "Single-round plus decayed features beat single-round (+0.016, 13/15 seeds); false accusations -0.027"])
slide("Result 2: the honest weakness", [
    "At alpha 0.1 about 2 to 6% of honest clients are accused, rising with attacker share",
    "Label-flip recall falls from 0.86 to 0.53 as attackers go from 10% to 30%",
    "Trained at IID and tested at strong skew: 52% of honest clients accused",
    "Requiring persistence (k=2,3) lowers recall by 0.11 / 0.22",
    "5% false-accusation targets are met in only 60 to 67% of folds"],
    "Be upfront: this is what motivates calibrated abstention.")
slide("Result 2b: better features help label flipping", [
    "Offline test on saved raw updates, 15 seeds, Holm-corrected",
    "Peer-similarity features at alpha 0.1: label-flip recall 0.739 to 0.811, macro-F1 0.908 to 0.936, honest accused 3.8% to 2.5%",
    "All new features: macro-F1 0.944 (p = 0.002); label-flip recall p = 0.08, so promising but not settled",
    "Per-layer and own-history features alone: no gain"])
slide("Prototype detector: audit tool", [
    "Command-line tool: reads logged updates, writes per-client report, never blocks anyone",
    "Held-out seed, 27 runs: honest rounds accused 0 to 2.2%, attacker rounds caught 93 to 98%",
    "Review flag: 108 of 108 attackers found, 0 honest clients flagged (one seed, same setting)",
    "Without retraining: Fashion-MNIST alpha 0.1 accuses 7.8% of honest rounds; weaker attacks caught only 68%",
    "So the detector must be calibrated on the target setting"])
slide("Result 3: acting on the label (exploratory)", [
    "Closed loop, 18 seeds, alpha 0.1: no defence 0.854, median 0.687, binary 0.914, class-aware 0.922, oracle 0.936",
    "Class-aware beats binary in 15/18 seeds (p = 0.001), but the gain is only +0.008",
    "Soft binary is no better than hard binary (p = 0.93)",
    "Near IID, attacks cost almost nothing here: defences are indistinguishable",
    "Dropped as a headline claim; kept as exploratory analysis"])
slide("Literature search and novelty", [
    "24 query strings on arXiv, OpenAlex, Crossref; 58 references; paywalled databases to be repeated",
    "TMRGNN (2026, read in full): one anomaly score, binary vote; five attack types tested, none named per client",
    "MUD-HoG (2022): rule-based groups (untargeted, targeted, unreliable); lists varying attack types and role switching as future work",
    "Ma et al. (2025): IID data, label flipping only; future work is multi-round history for non-IID (not switching)",
    "Verdict: partially novel; no paper found that reports attack-type identification with false-accusation cost and abstention"],
    "Corrected: Ma et al. does not list switching as future work.")
slide("What survives statistical correction", [
    "Holm correction over 11 key claims: 8 significant, 3 not",
    "Significant: class-aware vs binary (alpha 0.1), history features (macro-F1 and false accusations), persistence lowers recall, peer features macro-F1",
    "Not significant: soft vs hard binary (p = 0.93), class-aware at alpha 100 (0.057), peer-feature label-flip recall (0.16)",
    "Fashion-MNIST transfer: peer features cut false accusations at alpha 0.1 (9/10 seeds, adjusted p = 0.035); macro-F1 and label-flip recall unchanged",
    "All p-values reproduced exactly from the raw run files"])
slide("Unseen attack types", [
    "Detector retrained without one attack type, then tested on it (15 seeds)",
    "Outlier attacks (sign flip, noise, stealth) unseen: flagged as attackers in 97 to 100% of rounds at alpha 0.1 and 0.5",
    "Label flip unseen: called benign in 92 to 95% of rounds; an unknown option lifts detection only to 11 to 21%",
    "Same bad-versus-different story: new outliers are found, new honest-looking attacks are not",
    "Type naming does not generalise: unseen types are assigned to known classes"])
slide("The 40-client confusion, explained", [
    "At alpha 100 with 40 clients, attacks were found but types were confused (macro-F1 0.80)",
    "Cause: the stealth pair was typed as sign flip (192 of 240 rounds); detector was trained at 20 clients",
    "Trained at 40 clients, typing is correct (macro-F1 0.999, six runs)",
    "Lesson: calibrate the detector on the target federation size and setting"])
slide("Cost and feasibility", [
    "Detector: 0.036 s per round (20 clients, 18k parameters); 44 s per round at 1000 clients, 1M parameters",
    "Dominated by the coordinate-wise median, which can be replaced by cheaper references",
    "Everything runs on a laptop CPU; thesis fits a 3-month plan",
    "Prototype already exists: train and audit command-line tool on logged updates"])
slide("Plan and deliverables", [
    "Month 1: systematic literature search, finalise attacks and baselines, N-BaIoT size check",
    "Month 2: improved features for label flip, abstention, network benchmark",
    "Month 3: cross-dataset evaluation, write-up, open-source release",
    "Risks: network benchmark may need rescoping; label-flip gains may be small"])
slide("Contributions and limits", [
    "A study of when attack-type identification works, with false-accusation cost reported",
    "Evaluation under switching attackers and heterogeneity transfer",
    "Open-source detector prototype with reproducible logs",
    "Limits: simulation only so far, one small model, novelty check pending the systematic search"])
slide("Questions", ["Thank you"])
prs.save(str(__import__("pathlib").Path(__file__).resolve().parents[3] / "defence" / "Defence_Slides.pptx"))
print("ok")

