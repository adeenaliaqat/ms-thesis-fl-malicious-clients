"""Systematic search against arXiv, OpenAlex and Crossref; logs every query and all hits to literature/."""
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

LIT = Path(__file__).resolve().parents[2] / "literature"
Q = {
    "Q1": ["federated learning poisoning attack type identification malicious clients",
           "federated learning multi-class classification of malicious clients attack types"],
    "Q2": ["federated learning non-IID honest client false positive poisoning detection",
           "federated learning detect malicious clients heterogeneous data benign clients misclassified"],
    "Q3": ["federated learning adaptive switching attacker time-varying poisoning detection",
           "federated learning temporal detection slow drift delayed coordinated attacks"],
    "Q4": ["federated learning poisoning detection abstention uncertainty unknown attack",
           "federated learning attack attribution fingerprinting malicious updates"],
    "Q5": ["federated learning intrusion detection N-BaIoT poisoning attack",
           "federated learning IoT anomaly detection poisoning malicious clients"],
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "thesis-lit-search/1.0 (mailto:70189155@student.uol.edu.pk)"})
    for _ in range(3):
        try:
            return urllib.request.urlopen(req, timeout=40).read()
        except Exception:
            time.sleep(3)
    return b""


def arxiv(q, n=25):
    u = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": "all:" + q, "max_results": n, "sortBy": "relevance"})
    root = ET.fromstring(get(u) or b"<feed xmlns='http://www.w3.org/2005/Atom'/>")
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for e in root.findall("a:entry", ns):
        out.append(dict(title=re.sub(r"\s+", " ", e.find("a:title", ns).text), year=e.find("a:published", ns).text[:4],
                        url=e.find("a:id", ns).text, venue="arXiv", abstract=re.sub(r"\s+", " ", e.find("a:summary", ns).text)))
    return out


def openalex(q, n=25):
    u = "https://api.openalex.org/works?" + urllib.parse.urlencode({"search": q, "per-page": n, "mailto": "70189155@student.uol.edu.pk"})
    try:
        r = json.loads(get(u))
    except Exception:
        return []
    out = []
    for w in r.get("results", []):
        loc = (w.get("primary_location") or {}).get("source") or {}
        out.append(dict(title=w.get("title") or "", year=str(w.get("publication_year")), url=w.get("doi") or w.get("id"),
                        venue=loc.get("display_name") or "", abstract=""))
    return out


def crossref(q, n=25):
    u = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query": q, "rows": n, "select": "title,DOI,issued,container-title"})
    try:
        r = json.loads(get(u))
    except Exception:
        return []
    out = []
    for w in r["message"]["items"]:
        out.append(dict(title=(w.get("title") or [""])[0], year=str((w.get("issued", {}).get("date-parts") or [[""]])[0][0]),
                        url="https://doi.org/" + w["DOI"], venue=(w.get("container-title") or [""])[0], abstract=""))
    return out


allhits, log = {}, []
for qid, qs in Q.items():
    for q in qs:
        for name, fn in [("arXiv", arxiv), ("OpenAlex", openalex), ("Crossref", crossref)]:
            hits = fn(q)
            log.append((qid, q, name, len(hits)))
            for h in hits:
                if not h["title"] or not h["year"].isdigit() or int(h["year"]) < 2017:
                    continue
                k = re.sub(r"\W+", "", h["title"].lower())[:80]
                d = allhits.setdefault(k, dict(h, queries=set(), sources=set()))
                d["queries"].add(qid)
                d["sources"].add(name)
                if h["abstract"] and not d["abstract"]:
                    d["abstract"] = h["abstract"]
            time.sleep(1)
        print(qid, q[:50], flush=True)

KEY = re.compile(r"federat", re.I)
ATK = re.compile(r"poison|malicious|byzantine|backdoor|adversar|attack|intrusion|anomal", re.I)
cand = [h for h in allhits.values() if KEY.search(h["title"]) and ATK.search(h["title"])]
cand.sort(key=lambda h: (-len(h["queries"]), -len(h["sources"]), h["title"]))
json.dump([dict(h, queries=sorted(h["queries"]), sources=sorted(h["sources"])) for h in cand], open(LIT / "candidates.json", "w"), indent=1)
L = ["# Search log (run 2026-12-18, automated)", "",
     "Sources actually queried through their public APIs: arXiv, OpenAlex (aggregates IEEE, ACM, Springer, Elsevier metadata), Crossref. "
     "IEEE Xplore, ACM DL, Scopus, SpringerLink and ScienceDirect were NOT searched directly (paywalled); OpenAlex/Crossref return their metadata only. "
     "Filters: year >= 2017; title contains 'federat' and an attack-related term. 25 results requested per query per source.", "",
     "| Query ID | Query string | Source | Hits returned |", "|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in log]
L += ["", f"Unique records (year >= 2017): {len(allhits)}. After title filter: {len(cand)}.", "",
      "## Candidates (ranked by number of queries that returned them)", "", "| # | Year | Title | Venue | Link | Queries |", "|---|---|---|---|---|---|"]
L += [f"| {i+1} | {h['year']} | {h['title']} | {h['venue']} | {h['url']} | {','.join(sorted(h['queries']))} |" for i, h in enumerate(cand[:120])]
(LIT / "search_log.md").write_text("\n".join(L), encoding="utf8")
print(len(allhits), len(cand))
