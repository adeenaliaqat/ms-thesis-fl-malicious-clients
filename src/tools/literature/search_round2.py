"""Extended search round 2: OpenAlex (with abstracts and citation counts) plus arXiv. Appends to the log."""
import json
import re
import time
import urllib.parse
from pathlib import Path

from search_open_databases import LIT, arxiv, get

Q2 = {
    "Q6": ["federated learning survey poisoning attacks defenses taxonomy",
           "Byzantine-robust federated learning aggregation rule benchmark non-IID"],
    "Q7": ["federated learning client reputation trust score malicious detection",
           "federated learning Sybil attack detection FoolsGold similarity"],
    "Q8": ["federated learning backdoor detection clustering update analysis",
           "federated learning model poisoning detection gradient clustering anomaly"],
    "Q9": ["conformal prediction uncertainty federated learning poisoning defence",
           "federated learning detection reject option calibrated threshold false positive rate"],
    "Q10": ["federated learning poisoning classify attack type supervised detector meta-classifier",
            "federated learning explainable detection of poisoning attacks per-client forensic"],
    "Q11": ["federated learning intrusion detection poisoning NSL-KDD CICIDS malicious clients",
            "federated learning IoT botnet detection robust aggregation poisoning"],
    "Q12": ["federated learning dynamic attackers change behavior over rounds on-off attack",
            "federated learning label flipping detection output layer gradients"],
}


def openalex(q, n=40):
    u = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"search": q, "per-page": n, "filter": "from_publication_date:2017-01-01", "mailto": "70189155@student.uol.edu.pk"})
    try:
        r = json.loads(get(u))
    except Exception:
        return []
    out = []
    for w in r.get("results", []):
        ab = ""
        idx = w.get("abstract_inverted_index")
        if idx:
            pos = sorted((p, t) for t, ps in idx.items() for p in ps)
            ab = " ".join(t for _, t in pos)
        loc = (w.get("primary_location") or {}).get("source") or {}
        out.append(dict(title=w.get("title") or "", year=str(w.get("publication_year")), url=w.get("doi") or w.get("id"),
                        venue=loc.get("display_name") or "", abstract=ab, cites=w.get("cited_by_count", 0),
                        authors=[a["author"]["display_name"] for a in w.get("authorships", [])[:6]]))
    return out


allh, log = {}, []
for qid, qs in Q2.items():
    for q in qs:
        for name, fn in [("arXiv", arxiv), ("OpenAlex", openalex)]:
            hits = fn(q)
            log.append((qid, q, name, len(hits)))
            for h in hits:
                if not h["title"] or not h["year"].isdigit():
                    continue
                k = re.sub(r"\W+", "", h["title"].lower())[:80]
                d = allh.setdefault(k, dict(h, queries=set(), sources=set()))
                d["queries"].add(qid)
                d["sources"].add(name)
                d.setdefault("cites", 0)
                if h.get("abstract") and not d.get("abstract"):
                    d["abstract"] = h["abstract"]
            time.sleep(1)
        print(qid, q[:50], flush=True)

K = re.compile(r"federat", re.I)
A = re.compile(r"poison|malicious|byzantine|backdoor|adversar|attack|intrusion|anomal|sybil|robust", re.I)
cand = [h for h in allh.values() if K.search(h["title"]) and A.search(h["title"])]
cand.sort(key=lambda h: (-h.get("cites", 0), h["title"]))
json.dump([dict(h, queries=sorted(h["queries"]), sources=sorted(h["sources"])) for h in cand], open(LIT / "candidates2.json", "w"), indent=1)
L = ["", "## Round 2 (extended search, 2026-12-18)", "",
     "Sources: arXiv and OpenAlex only (OpenAlex also gives citation counts). 40 results requested per query for OpenAlex, 25 for arXiv.", "",
     "| Query ID | Query string | Source | Hits returned |", "|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in log]
L += ["", f"Unique records: {len(allh)}; after title filter: {len(cand)}. Full list in candidates2.json."]
with open(LIT / "search_log.md", "a", encoding="utf8") as f:
    f.write("\n".join(L))
print(len(allh), len(cand))
