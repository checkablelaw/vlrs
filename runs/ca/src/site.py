"""Check dangling rows whose source text predates the XML's coverage
against the Justice Laws Website's point-in-time versions.

For each such row: read the instrument's PITIndex.html, take the
version whose window holds S, and look for the target section in it.
GET only, at most 2 requests a second, cached in work/cache/ca/site/.
--dry lists the pages it would read. CA_OFFLINE=1 reads the cache only.
Reads and writes beside src/: results/faults.jsonl in, results/site-check.csv out.
"""
import csv
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.request

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WORK = os.environ.get("CA_WORK", os.path.join(OUT, "..", "..", "work"))
CACHE = os.path.join(WORK, "cache/ca/site")
ROWS = os.path.join(OUT, "results/faults.jsonl")
BASE = "https://laws-lois.justice.gc.ca"
SITE = {"en-acts": "eng/acts", "en-regs": "eng/regulations",
        "fr-acts": "fra/lois", "fr-regs": "fra/reglements"}
last = [0.0]


def get(url):
    name = re.sub(r"[^A-Za-z0-9._-]", "_", url[len(BASE) + 1:])
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        return open(path, "rb").read()
    if os.environ.get("CA_OFFLINE"):
        return None
    wait = 2.0 - (time.time() - last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": "steddle-lean-law-poc"})
    try:
        data = urllib.request.urlopen(req, timeout=120).read()
    except (urllib.error.URLError, OSError) as e:
        last[0] = time.time()
        print("refused", url, getattr(e, "code", None) or getattr(e, "reason", e), file=sys.stderr)
        return None
    last[0] = time.time()
    os.makedirs(CACHE, exist_ok=True)
    open(path, "wb").write(data)
    return data


def windows(index_html):
    out = []
    for href, a, b in re.findall(
            r"<a href='(\d{8})/P1TT3xt3.html'>(?:From|Du) (\d{4}-\d{2}-\d{2}) (?:to|au) (\d{4}-\d{2}-\d{2})",
            index_html):
        out.append((href, a, b))
    return sorted(out, key=lambda w: w[1])


def section_labels(page):
    return {html.unescape(m) for m in re.findall(r'class="sectionLabel"[^>]*>([^<]+)<', page)}


def main(dry):
    rows = [json.loads(l) for l in open(ROWS)]
    todo = [r for r in rows if r["resolution"] == "dangling" and r.get("source_in_force_from")
            and r["source_in_force_from"] < r["coverage_from"]]
    out = []
    for r in todo:
        r["group"] = r["his_row"]["group"]
        r["file"] = r["source_file"]
        r["target"] = r["his_row"]["target"]
        seg = r["file"].split("/")[-1][:-4]
        idx_url = f"{BASE}/{SITE[r['group']]}/{seg}/PITIndex.html"
        if dry:
            print(r["id"], idx_url, "S", r["source_in_force_from"])
            continue
        S = r["source_in_force_from"]
        raw = get(idx_url)
        if raw is None:
            row = {"id": r["id"], "target": r["target"], "S": S, "index_url": idx_url,
                   "site_result": "fetch_failed"}
            out.append(row)
            print(row["id"], row["site_result"])
            continue
        ws = windows(raw.decode("utf-8", "replace"))
        hold = [w for w in ws if w[1] <= S <= w[2]]
        row = {"id": r["id"], "target": r["target"], "S": S, "index_url": idx_url,
               "site_earliest": ws[0][1] if ws else "", "versions_on_site": len(ws)}
        if hold and get(f"{BASE}/{SITE[r['group']]}/{r['file'].split('/')[-1][:-4]}/{hold[0][0]}/P1TT3xt3.html") is None:
            row.update(site_result="fetch_failed", version_from=hold[0][1])
        elif not hold:
            row.update(site_result="no_version_holds_S", version_url="", fingerprint="",
                       labels_found=0, target_on_S="")
        else:
            url = f"{BASE}/{SITE[r['group']]}/{seg}/{hold[0][0]}/P1TT3xt3.html"
            data = get(url)
            labs = section_labels(data.decode("utf-8", "replace"))
            row.update(version_url=url, version_from=hold[0][1], version_to=hold[0][2],
                       fingerprint="sha256:" + hashlib.sha256(data).hexdigest(),
                       labels_found=len(labs), target_on_S=r["target"] in labs,
                       site_result="printed_on_S" if r["target"] in labs else
                       ("not_printed_on_S" if labs else "labels_unread"))
        out.append(row)
        print(row["id"], row["site_result"], row.get("version_from", ""), row["labels_found"])
    if dry:
        return
    cols = ["id", "target", "S", "site_result", "target_on_S", "version_from", "version_to",
            "version_url", "fingerprint", "labels_found", "site_earliest", "versions_on_site",
            "index_url"]
    with open(os.path.join(OUT, "results/site-check.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        for row in out:
            w.writerow({c: row.get(c, "") for c in cols})


if __name__ == "__main__":
    main("--dry" in sys.argv)
