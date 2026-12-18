import re
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
TMP = Path(r"C:\Users\muhammad.subhan\AppData\Local\Temp")
ns = {"a": "http://www.w3.org/2005/Atom"}
TITLES = {
    "safefl": "SafeFL: MPC-friendly framework for private and robust federated learning",
    "safefl2": "Toward malicious clients detection in federated learning",
    "fldetector": "FLDetector: Defending Federated Learning Against Model Poisoning Attacks via Detecting Malicious Clients",
    "fedgt": "FedGT: Identification of Malicious Clients in Federated Learning with Secure Aggregation",
    "xie": "Attacks Against Federated Learning Defense Systems and their Mitigation",
}
for k, t in TITLES.items():
    u = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": 'ti:"' + t + '"', "max_results": 2})
    root = ET.fromstring(urllib.request.urlopen(u, timeout=40).read())
    es = root.findall("a:entry", ns)
    if not es:
        print(k, "NOT FOUND")
        continue
    e = es[0]
    title = re.sub(r"\s+", " ", e.find("a:title", ns).text)
    aid = e.find("a:id", ns).text.split("/abs/")[1]
    print(k, "->", title, aid, e.find("a:published", ns).text[:4])
    out = TMP / f"{k}.pdf"
    subprocess.run(["curl.exe", "-sL", "-o", str(out), f"https://arxiv.org/pdf/{aid}"], check=True)
    try:
        txt = " ".join(p.get_text() for p in pymupdf.open(out)).replace("\n", " ")
        (TMP / f"{k}.txt").write_text(txt, encoding="utf8")
        print("   chars", len(txt))
    except Exception as ex:
        print("   unreadable", ex)
