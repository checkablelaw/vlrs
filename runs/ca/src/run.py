"""Recheck of lean-canadian-law's federal dangling references.

Reads his fault lists at HIS_COMMIT from his clone, the 149 references to
repealed placeholders that reproduce.py recovers from his own generator
(cache/ca/head/tombstone-refs.csv), and Justice Canada's XML with its git
history. Makes no network request.

Writes results/, controls/ and formalisation.json beside src/.
"""
import csv
import hashlib
import io
import json
import os
import random
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(__file__))
import lims  # noqa: E402

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WORK = os.environ.get("CA_WORK", os.path.join(OUT, "..", "..", "work"))
HIS = os.path.join(WORK, "sources/lean-canadian-law")
XML = os.path.join(WORK, "sources/laws-lois-xml")
CACHE = os.path.join(WORK, "cache/ca")
HEAD = os.path.join(CACHE, "head")
HIS_COMMIT = "73f90b1a79fbbf2ed7bcc0d33416d0a013a9c0e3"
XML_COMMIT = "855cdfc65207a6906c414e09a77d7f93267c5356"
D = K = "2026-12-11"
RETRIEVED = "2026-12-11"
STANDARD = "0.1.0-beta.1"
REGISTER = "laws-lois-xml"
SEED = 20261211
lims.XML_REPO = XML

DIRS = {"en-acts": "eng/acts", "en-regs": "eng/regulations",
        "fr-acts": "fra/lois", "fr-regs": "fra/reglements"}
SKIP = ("RelatedOrNotInForce",) + lims.QUOTED


def file_map():
    cache = json.load(open(os.path.join(HEAD, "parse.json")))
    return {f"{g}|{r['chapter']}": r["file"] for g, recs in cache.items() for r in recs}, cache


def ettxt(e):
    return " ".join("".join(e.itertext()).split())


def expand(label):
    """The designations a combined or ranged label names, as his generator splits them."""
    m = re.match(r"^(.+?) (?:and|et|or|ou) (.+)$", label)
    if m:
        a, b = (x.strip().rstrip(".").rstrip() for x in m.groups())
        if all(re.fullmatch(r"[A-Za-z0-9.]+", x) and re.search(r"\d", x) for x in (a, b)):
            return [a, b]
        return [label]
    m = re.match(r"^(.+?) (?:to|à) (.+)$", label)
    if m:
        a, b = (x.strip().rstrip(".").rstrip() for x in m.groups())
        ma, mb = re.match(r"^(.*?)(\d+)$", a), re.match(r"^(.*?)(\d+)$", b)
        if ma and mb and ma.group(1) == mb.group(1) and 0 <= int(mb.group(2)) - int(ma.group(2)) <= 500:
            return [ma.group(1) + str(i) for i in range(int(ma.group(2)), int(mb.group(2)) + 1)]
    return [label]


def designations(words):
    heads = [words]
    for p in re.split(r",\s+|\s+(?:and|et|or|ou)\s+", words):
        h = p.split("(")[0].strip().rstrip(",.").strip()
        if h:
            heads.append(h)
    return heads


def host_sections(data):
    """label -> [(tombstone, inforce-start-date, repeal note)] for host sections."""
    root = ET.fromstring(data)
    out = defaultdict(list)

    def go(e):
        if e.tag in SKIP:
            return
        if e.tag == "Section":
            lab = ""
            for c in e:
                if c.tag == "Label":
                    lab = ettxt(c)
                    break
            if lab.startswith("*"):
                lab = lab[1:].strip()
            if lab.endswith(".") and len(lab) > 1:
                lab = lab[:-1].rstrip()
            body = " ".join(ettxt(c) for c in e if c.tag not in ("Label", "MarginalNote"))
            tomb = bool(re.match(r"^\[(Repealed|Abrogé)", body))
            for one in expand(lab):
                out[one].append([tomb, e.get("{http://justice.gc.ca/lims}inforce-start-date"),
                                 body[:120] if tomb else "", lab])
        for c in e:
            go(c)

    go(root)
    amend = []
    ra = root.find("RecentAmendments")
    if ra is not None:
        for a in ra.findall("Amendment"):
            amend.append([a.findtext("AmendmentCitation") or "", a.findtext("AmendmentDate") or ""])
    L = "{http://justice.gc.ca/lims}"
    return {"pit": root.get(L + "pit-date"), "current": root.get(L + "current-date"),
            "sections": out, "amend": amend}


def history(path):
    """Every version of one file in git, with its sections, deduplicated by pit-date."""
    hp = os.path.join(CACHE, "hist", path.replace("/", "__") + ".json")
    if os.path.exists(hp):
        return json.load(open(hp))
    log = lims.git("log", "--format=%H %cI", XML_COMMIT, "--", path).decode().split("\n")
    vers = []
    for line in log:
        if not line.strip():
            continue
        h, cdate = line.split()
        info = host_sections(lims.show(h, path))
        info.update(commit=h, committed=cdate[:10])
        vers.append(info)
    os.makedirs(os.path.dirname(hp), exist_ok=True)
    json.dump(vers, open(hp, "w"))
    return vers


def renditions(vers):
    """One rendition per pit-date: the latest commit that carries it (K is today)."""
    by_pit = {}
    count = Counter(v["pit"] for v in vers)
    for v in sorted(vers, key=lambda v: v["committed"]):
        by_pit[v["pit"]] = v
    rs = [by_pit[p] for p in sorted(by_pit)]
    for i, r in enumerate(rs):
        nxt = rs[i + 1]["pit"] if i + 1 < len(rs) else None
        r["to"] = (date.fromisoformat(nxt) - timedelta(days=1)).isoformat() if nxt else None
        r["commits_same_pit"] = count[r["pit"]]
    return rs


def day_after(d):
    return (date.fromisoformat(d) + timedelta(days=1)).isoformat()


def number_in_words(words, number):
    n = number.lower()
    for t in re.findall(r"[A-Za-z0-9.:]+", words):
        t = t.lower()
        if t == n or (t.endswith(".") and t[:-1] == n):
            return True
    return False


def label(r):
    return f"{r['pit']}@{r['commit'][:12]}"


def act_of(note):
    """The act a placeholder names, and whether it says 'before coming into force'."""
    m = re.match(r"^\[(?:Repealed|Abrogé)( before coming into force| avant d.entrer en vigueur)?,?\s*(.*?)\]?$",
                 note)
    if not m:
        return note, False
    return m.group(2).strip(), bool(m.group(1))


def merge(windows):
    out = []
    for a, b in windows:
        if out and out[-1][1] is not None and day_after(out[-1][1]) == a:
            out[-1][1] = b
        else:
            out.append([a, b])
    return out


def resolve(target, rs, S):
    def entries(r):
        return r["sections"].get(target, [])

    def printed(r):
        return any(not e[0] for e in entries(r))

    def marked(r):
        return any(e[0] for e in entries(r))

    C = rs[0]["pit"]
    onD = [r for r in rs if r["pit"] <= D][-1]
    P = merge([(r["pit"], r["to"]) for r in rs if printed(r)])
    res = {"coverage_from": C, "renditions_held": len(rs), "P": P,
           "rendition_on_D": label(onD), "caveats": []}
    first = next((r for r in rs if printed(r)), None)
    if first is not None:
        res["target_text_in_force_from"] = next(e[1] for e in entries(first) if not e[0])
    if printed(onD):
        res.update(result="resolved")
        return res
    if P and S is None:
        res.update(result="undetermined", because="source_outside_units")
        return res
    if P and S < C:
        res.update(result="undetermined", because="source_before_coverage")
        res["caveats"].append({"kind": "source_before_coverage", "coverage_from": C})
        return res
    markers = [r for r in rs if marked(r)]
    if not P and not markers:
        res.update(result="dangling")
        if S is not None and S < C:
            res["caveats"].append({"kind": "source_before_coverage", "coverage_from": C})
        return res
    res["result"] = "resolved_at_other_date"
    if not P:
        m = markers[0]
        e = [x for x in entries(m) if x[0]][0]
        act, before = act_of(e[2])
        res.update(case="ended_before_coverage", target_marker_rendition=label(m),
                   target_ended_on=e[1], broken_by=[act], broken_by_basis="stated",
                   repealed_before_commencement=before, marker_text=e[2])
        return res
    last = max(i for i, r in enumerate(rs) if printed(r))
    ended = day_after(rs[last]["to"])
    nxt = rs[last + 1]
    res["target_last_rendition"] = label(rs[last])
    res["target_ended_on"] = ended
    me = [x for x in entries(nxt) if x[0]]
    if me:
        act, before = act_of(me[0][2])
        res.update(broken_by=[act], broken_by_basis="stated", repealed_before_commencement=before,
                   marker_text=me[0][2])
    else:
        cands = [a[0] for a in nxt["amend"] if a[1] == nxt["pit"]]
        if cands:
            res.update(broken_by=cands, broken_by_basis="inferred")
            res["caveats"].append({"kind": "act_inferred", "acts": cands})
    if S is None:
        res.update(result="undetermined", because="source_outside_units")
    elif any(a <= S and (b is None or S <= b) for a, b in P):
        res["case"] = "ended_after_source"
        res["held"] = [S, rs[last]["to"]]
    elif any(a > S for a, b in P):
        res["case"] = "printed_after_source"
    elif ended == S:
        res["case"] = "ended_on_source_date"
    else:
        res["case"] = "ended_before_source"
    return res


OTHER_ACT = re.compile(
    r"^[\w().,\s]{0,20}?\b(of the|of|de la|de l’|du|des)\s+(\S+\s+){0,8}?"
    r"(Act|Loi|Regulations|Règlement|Code|Rules|Règles|Standard|Norme)\b")


def pattern(r, cands):
    """A mechanical class for the tag, read from the XML around it."""
    inn = r.get("xref_in") or []
    if "OriginatingRef" in inn:
        return "schedule_originating_ref"
    if "HistoricalNote" in inn or "HistoricalNoteSubItem" in inn:
        return "historical_note"
    if "Reserved" in inn:
        return "reserved_number"
    t = r["target"]
    b, a = r.get("before", ""), r.get("after", "")
    if (b[-1:].isdigit() and t[:1].isdigit()) or (t.endswith(".") and a[:1].isdigit()):
        return "tag_splits_number"
    if re.match(r"^[A-Za-z]\.$", r.get("before", "")[-2:]) and any(
            c.endswith("." + t) for c in cands):
        return "prefix_outside_tag"
    stripped = re.sub(r"[^\w.]+$", "", t).rstrip(".")
    if stripped != t and stripped in cands:
        return "punctuation_in_tag"
    if not re.fullmatch(r"[A-Za-z]?\d[\w.]*", t.rstrip(".")):
        return "not_a_section_number"
    if OTHER_ACT.search(r.get("after", "")):
        return "names_another_instrument"
    return "none"


AUTHENTIC_IN = ["unsettled: no Annex CA, see ANNEX-QUESTIONS.md question 6"]
SITE_PATH = {"en-acts": ("eng", "acts", "section"), "en-regs": ("eng", "regulations", "section"),
             "fr-acts": ("fra", "lois", "article"), "fr-regs": ("fra", "reglements", "article")}


def his_file(name):
    return subprocess.run(["git", "-C", HIS, "show", f"{HIS_COMMIT}:{name}"],
                          check=True, capture_output=True).stdout


def lean_decls():
    out = subprocess.run(["git", "-C", HIS, "grep", "-o", "-E",
                          r'def instr_[0-9]+ : Instr := \{ chapter := "[^"]*"', HIS_COMMIT, "--", "Gen"],
                         check=True, capture_output=True).stdout.decode()
    m = {}
    for line in out.splitlines():
        _, path, rest = line.split(":", 2)
        n, ch = re.match(r'def (instr_\d+) : Instr := \{ chapter := "(.*)"', rest).groups()
        m[(os.path.basename(path)[:7], ch)] = f"CaLaw.Gen.{n}_internal ({path})"
    return m


def unit_word(group):
    return SITE_PATH[group][2]


def official_url(group, path, sec_label):
    lang, kind, word = SITE_PATH[group]
    stem = os.path.basename(path)[:-4]
    page = f"{word}-{sec_label}.html" if sec_label else "index.html"
    return f"https://laws-lois.justice.gc.ca/{lang}/{kind}/{stem}/{page}"


def locate(r, heads, k):
    """Find the tag his row names in the source file at XML_COMMIT, and read S and the unit."""
    path = r["file"]
    if path not in heads:
        data = lims.show(XML_COMMIT, path)
        root = lims.parse(data)
        title = next((lims.txt(e) for e in root.iter("ShortTitle")), "") or \
            next((lims.txt(e) for e in root.iter("LongTitle")), "")
        heads[path] = (data, lims.sha256(data), lims.walk(root), root, title)
    data, fp, walked, root, title = heads[path]
    r["title"], r["xml_fingerprint"] = title, fp
    if r["kind"] == "notInIndex":
        hits = [e for kind, e, s in walked if kind == "xrefext" and s == r["site"]
                and (e.get("link") or "") == r["target"]]
    else:
        same = [e for kind, e, s in walked if kind == "xref" and s == r["site"]]
        hits = [e for e in same if r["match"] in designations(lims.txt(e))] or \
            [e for e in same if r["match"] in lims.txt(e)]
    if k >= len(hits):
        r["matched"] = False
        return
    e = hits[k]
    r["matched"] = True
    r["words"] = lims.txt(e)
    r["span"] = [e.start, e.end]
    anc = [a.tag for a in e.ancestors()]
    r["xref_in"] = anc[:anc.index("Section") + 1 if "Section" in anc else 6]
    holder = e.parent
    before = data[holder.start:e.start].decode("utf-8", "replace")
    after = data[e.end:holder.end].decode("utf-8", "replace")
    r["before"] = " ".join(re.sub(r"<[^>]+>", "", before).split())[-60:]
    r["after"] = " ".join(re.sub(r"<[^>]+>", "", after).split())[:100]
    sec = next((a for a in [e] + list(e.ancestors()) if a.tag == "Section"), None)
    if sec is None:
        r["sec_label"] = r["S"] = None
        return
    path_label = lims.unit_path(e)
    r["sec_label"] = lims.section_label(sec)
    r["paragraph"] = path_label[len(r["sec_label"]):] if path_label.startswith(r["sec_label"]) else ""
    r["sec_span"] = [sec.start, sec.end]
    r["S"] = lims.fragment_date(e)[1]


def evaluate(r, rendition_cache):
    """Resolve one located row by core 6.5. Returns the row with its result fields."""
    o = dict(r)
    if not r["matched"]:
        o.update(result="undetermined", because="reference_not_found_in_xml", res_caveats=[])
        return o
    if r["kind"] == "notInIndex":
        tpath = f"{DIRS[r['group'][:3] + 'regs']}/{r['target']}.xml"
        if os.path.exists(os.path.join(XML, tpath)):
            tdata = lims.show(XML_COMMIT, tpath)
            troot = ET.fromstring(tdata)
            tv = renditions(history(tpath))
            o.update(target_file=tpath, target_fingerprint=lims.sha256(tdata),
                     target_instrument_number=(troot.findtext(".//InstrumentNumber") or "").strip(),
                     target_title=next((lims.txt(e) for t in ("ShortTitle", "LongTitle")
                                        for e in troot.iter(t)), ""),
                     coverage_from=tv[0]["pit"], renditions_held=len(tv),
                     rendition_on_D=label([v for v in tv if v["pit"] <= D][-1]))
        o.update(result="outside_core", outside_core="act_level_reference", res_caveats=[])
        return o
    if r["file"] not in rendition_cache:
        rendition_cache[r["file"]] = renditions(history(r["file"]))
    rs = rendition_cache[r["file"]]
    src = [v for v in rs if v["pit"] <= D][-1]
    o["source_rendition"] = label(src)
    o["source_pit"] = src["pit"]
    o["tag_number_in_words"] = number_in_words(r["words"], r["target"])
    res = resolve(r["target"], rs, r["S"])
    o["res_caveats"] = res.pop("caveats")
    o.update(res)
    stripped = re.sub(r"[^\w.]+$", "", r["target"]).rstrip(".")
    live = sorted(l for l, es in rs[-1]["sections"].items() if any(not e[0] for e in es))
    o["candidates_on_d"] = [l for l in live if l != r["target"] and
                            (l == stripped or "." in stripped and l.endswith("." + stripped))][:5]
    o["pattern"] = pattern(r, o["candidates_on_d"])
    return o


def explain(o):
    t, C = o["target"], o.get("coverage_from")
    w = unit_word(o["group"])
    held = f"{o.get('renditions_held')} held renditions of {o['chapter']}, pit-dates from {C}"
    if o["result"] == "outside_core":
        return (f"the link '{t}' names a whole regulation, no unit, so core 6.5 gives it no result. "
                f"The publisher holds it as {o.get('target_file')}: {o.get('target_title')}, "
                f"instrument number '{o.get('target_instrument_number')}', {o.get('renditions_held')} "
                f"held renditions from {C}, rendition on D {o.get('rendition_on_D')}")
    if o["result"] == "undetermined" and o.get("because") == "reference_not_found_in_xml":
        return "no tag with these words at this site in the XML"
    parts = []
    if o["result"] == "dangling":
        parts.append(f"none of the {held} prints or marks a {w} numbered '{t}'")
        if o.get("S") and o["S"] < C:
            parts.append(f"the source text is in force from {o['S']}, before coverage starts on {C}, "
                         f"so a removal before {C} cannot be ruled out")
        if not o.get("S"):
            parts.append("the tag sits outside every section, so there is no source unit and no S")
    elif o.get("case") == "ended_before_coverage":
        parts.append(f"none of the {held} prints {w} {t}; the earliest, {o['target_marker_rendition']}, "
                     f"keeps the placeholder '{o['marker_text']}' with in-force day {o['target_ended_on']}")
    elif o["result"] == "resolved_at_other_date":
        parts.append(f"{w} {t} is printed in {', '.join(a + ' to ' + (b or 'D') for a, b in o['P'])}, "
                     f"last in {o['target_last_rendition']}; from {o['target_ended_on']} it is a placeholder"
                     + (f" '{o['marker_text']}'" if o.get("marker_text") else ""))
        parts.append(f"the source text is in force from {o['S']}")
    elif o["result"] == "undetermined":
        parts.append(f"{w} {t} is printed in {', '.join(a + ' to ' + (b or 'D') for a, b in o['P'])}; "
                     f"the source text is in force from {o['S']}, before coverage starts on {C}")
    elif o["result"] == "resolved":
        parts.append(f"{w} {t} is printed in {o['rendition_on_D']} on {D}")
    if o.get("candidates_on_d"):
        parts.append(f"printed on D under a similar number: {', '.join(o['candidates_on_d'])} (matched by a program, not read)")
    if o.get("pattern") and o["pattern"] != "none":
        parts.append(f"pattern around the tag: {o['pattern']} (mechanical, not read)")
    return ". ".join(parts)


def caveats_for(o):
    cv = [{"kind": "not_authentic", "authentic_in": AUTHENTIC_IN}]
    if o.get("source_rendition"):
        cv.append({"kind": "no_shown_window", "rendition": o["source_rendition"]})
    return cv + o["res_caveats"]


def unit_text(o):
    return f"{o['sec_label']}{o.get('paragraph') or ''}" if o.get("sec_label") else ""


def flat_row(o, decls):
    """A row in the shape of runs/nl/results/faults.jsonl: the shared columns, then core 10.2."""
    w = unit_word(o["group"])
    u = unit_text(o)
    row = {"id": o["id"]}
    if o["result"] == "dangling":
        row.update(family="reference", kind="danglingRef")
    elif o["result"] == "resolved_at_other_date":
        row.update(family="reference", kind="refToInactive")
    row.update(basis="mechanical",
               citation=f"{o['title']} ({o['chapter']})" + (f", {w} {u}" if u else ""),
               official_url=official_url(o["group"], o["file"], o.get("sec_label")),
               words=o.get("words") or "",
               target_citation=(f"{o['title']} ({o['chapter']}), {w} {o['target']}" if o["kind"] != "notInIndex"
                                else f"{o.get('target_title') or ''} ({o['target']})"),
               explanation=explain(o),
               lean_decl=decls.get((o["group"], o["chapter"]), "") if o["kind"] == "internal" else "",
               as_of=D, as_known_on=K, register=REGISTER, jurisdiction="ca",
               source_regulation=o["chapter"])
    if o.get("source_rendition"):
        row["source_rendition"] = o["source_rendition"]
    if u:
        row["source_unit"] = f"{w} {u}"
    row["source_fingerprint"] = o["xml_fingerprint"]
    if u:
        row["source_span_start"], row["source_span_end"] = o["sec_span"]
    if o.get("span"):
        row["reference_span_start"], row["reference_span_end"] = o["span"]
    if o.get("S"):
        row["source_in_force_from"] = o["S"]
    row["target_regulation"] = o["chapter"] if o["kind"] != "notInIndex" else o["target"]
    if o["kind"] != "notInIndex":
        row["target_unit"] = f"{w} {o['target']}"
    for k in ("target_last_rendition", "target_ended_on", "coverage_from", "target_marker_rendition",
              "target_text_in_force_from"):
        if o.get(k):
            row[k] = o[k]
    if o["result"] in ("dangling", "resolved_at_other_date"):
        row["resolution"] = o["result"]
    if o.get("case"):
        row["resolution_case"] = o["case"]
    if o.get("because"):
        row["undetermined_because"] = o["because"]
    if o.get("held"):
        row["held_from"], row["held_until"] = o["held"]
    if o.get("broken_by"):
        row["broken_by"], row["broken_by_basis"] = o["broken_by"], o["broken_by_basis"]
    row["asserted"] = "register"
    if o.get("tag_number_in_words") is not None:
        row["tag_number_in_words"] = o["tag_number_in_words"]
    row["caveats"] = caveats_for(o)
    row["standard"] = STANDARD
    row.update(list=o["list"], his_kind=o["kind"], his_commit=HIS_COMMIT, his_file=o["his_file"],
               his_line=o["his_line"], his_row=o["his_row"], xml_commit=XML_COMMIT, source_file=o["file"])
    if o["result"] == "outside_core":
        row["outside_core"] = o["outside_core"]
        for k in ("target_file", "target_fingerprint", "target_instrument_number", "target_title",
                  "rendition_on_D"):
            if o.get(k):
                row[k] = o[k]
    for k in ("pattern", "candidates_on_d", "repealed_before_commencement", "marker_text"):
        if o.get(k) not in (None, "", []):
            row[k] = o[k]
    if o.get("P") is not None:
        row["printed"] = [{"from": a, **({"until": b} if b else {})} for a, b in o["P"]]
    return row


def reference(o):
    """A reference of core 6 for a row that is no fault (10.3)."""
    w = unit_word(o["group"])
    unit = {"kind": w, "number": o["sec_label"]}
    if o.get("paragraph"):
        unit["paragraph"] = o["paragraph"]
    ref = {"id": o["id"],
           "source": {"register": REGISTER, "jurisdiction": "ca", "regulation": o["chapter"],
                      "rendition": o["source_rendition"], "unit": unit, "fingerprint": o["xml_fingerprint"],
                      "span": {"start": o["sec_span"][0], "end": o["sec_span"][1]},
                      "in_force": {"from": o["source_pit"]}, "as_of": D, "as_known_on": K,
                      "caveats": [{"kind": "not_authentic", "authentic_in": AUTHENTIC_IN},
                                  {"kind": "no_shown_window", "rendition": o["source_rendition"]}],
                      "basis": "mechanical"},
           "reference_span": {"start": o["span"][0], "end": o["span"][1]},
           "target": {"register": REGISTER, "regulation": o["chapter"],
                      "unit": {"kind": w, "number": o["target"]}},
           "kind": "XRefInternal", "asserted": "register",
           "tag_check": {"number_in_words": o["tag_number_in_words"], "basis": "mechanical", "on": D}}
    res = {"result": o["result"], "as_of": D, "as_known_on": K}
    if o.get("S"):
        res["source_in_force_from"] = o["S"]
    res["coverage"] = {"from": o["coverage_from"], "held": o["renditions_held"], "named": o["renditions_held"]}
    res["printed"] = [{"from": a, **({"until": b} if b else {})} for a, b in o["P"]]
    if o.get("because"):
        res["because"] = o["because"]
    if o.get("target_text_in_force_from"):
        res["target_text_in_force_from"] = o["target_text_in_force_from"]
    res["caveats"] = caveats_for(o)
    res["basis"] = "mechanical"
    ref["resolution"] = res
    return ref


def write_csv(path, rows):
    cols = []
    for r in rows:
        cols += [k for k in r if k not in cols]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(cols)
    for r in rows:
        w.writerow([json.dumps(r[c], ensure_ascii=False) if isinstance(r.get(c), (list, dict))
                    else ("" if r.get(c) is None else str(r[c]).lower() if isinstance(r.get(c), bool)
                          else r[c]) for c in cols])
    open(path, "w", newline="").write(buf.getvalue())


def write_jsonl(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def his_rows(fmap):
    rows = []
    for name, kind in (("results/faults-internal.csv", "internal"), ("results/faults-external.csv", "notInIndex")):
        for i, r in enumerate(csv.DictReader(io.StringIO(his_file(name).decode("utf-8")))):
            if kind == "notInIndex" and r["target"] in ("", "gazette", "const"):
                continue
            rows.append(dict(r, kind=kind, list="dangling", his_file=name, his_line=i + 2))
    with open(os.path.join(HEAD, "tombstone-refs.csv"), newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            rows.append(dict(r, kind="refToTombstone", list="placeholder",
                             his_file="(counted in results/counts.json, listed nowhere; recovered by src/reproduce.py)",
                             his_line=None))
    n = t = 0
    for r in rows:
        r["his_row"] = {k: r[k] for k in ("group", "chapter", "site", "target", "context")}
        if r["list"] == "dangling":
            n += 1
            r["id"] = f"ca-lcl-{n:04d}"
        else:
            t += 1
            r["id"] = f"ca-lcl-t{t:03d}"
        r["file"] = f"{DIRS[r['group']]}/{r.get('file') or fmap[r['group'] + '|' + r['chapter']]}"
        r["match"] = r["target"]
    return rows


def control_rows(cache, fmap):
    """25 tagged references his generator resolves, drawn with SEED; the same 25 with 'zq' added."""
    pop = []
    for g in ("en-acts", "en-regs", "fr-acts", "fr-regs"):
        for rec in cache[g]:
            if len(rec["sections"]) > 400:
                continue
            live = {s["label"] for s in rec["sections"] if not s.get("t")}
            seen = Counter((x[0], x[1]) for x in rec["internalRefs"])
            for site, target, _ctx, where in rec["internalRefs"]:
                if where == "text" and site.startswith("body:") and target in live and seen[(site, target)] == 1:
                    pop.append((g, rec["chapter"], rec["file"], site, target))
    pop.sort()
    picked = random.Random(SEED).sample(pop, 25)
    rows = []
    for i, (g, ch, fn, site, target) in enumerate(picked, 1):
        base = dict(group=g, chapter=ch, file=f"{DIRS[g]}/{fn}", site=site, kind="internal",
                    his_file="(control)", his_line=None, match=target,
                    his_row={"group": g, "chapter": ch, "site": site, "target": target, "context": "text"})
        rows.append(dict(base, id=f"ca-ctl-sound-{i:02d}", target=target, list="control_sound"))
        rows.append(dict(base, id=f"ca-ctl-seeded-{i:02d}", target=target + "zq", list="control_seeded"))
    return rows, len(pop)


def main():
    fmap, cache = file_map()
    decls = lean_decls()
    rows = his_rows(fmap)
    controls, population = control_rows(cache, fmap)
    heads, rcache, seen = {}, {}, Counter()
    for r in rows + controls:
        key = (r["list"].startswith("control"), r["list"] == "control_seeded", r["file"], r["site"],
               r["match"], r["kind"])
        locate(r, heads, seen[key])
        seen[key] += 1
    out = [evaluate(r, rcache) for r in rows]
    ctl = [evaluate(r, rcache) for r in controls]

    for d in ("results", "controls"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    faults = [flat_row(o, decls) for o in out if o["result"] in ("dangling", "resolved_at_other_date")]
    others = [flat_row(o, decls) for o in out if o["result"] not in ("dangling", "resolved_at_other_date")]
    refs = [reference(o) for o in out if o["result"] in ("undetermined", "resolved") and o.get("sec_label")]
    write_jsonl(os.path.join(OUT, "results/faults.jsonl"), faults)
    write_csv(os.path.join(OUT, "results/faults.csv"), faults)
    write_csv(os.path.join(OUT, "results/not-faults.csv"), others)
    write_jsonl(os.path.join(OUT, "results/references.jsonl"), refs)

    sound = [flat_row(o, decls) for o in ctl if o["list"] == "control_sound"]
    seeded = [flat_row(o, decls) for o in ctl if o["list"] == "control_seeded"]
    for r in seeded:
        r["explanation"] = f"seeded: original target {r['target_unit'][:-2]}, changed by adding 'zq'. " + r["explanation"]
    write_csv(os.path.join(OUT, "controls/sound.csv"), sound)
    write_csv(os.path.join(OUT, "controls/seeded.csv"), seeded)
    write_jsonl(os.path.join(OUT, "controls/seeded.jsonl"), seeded)
    ctl_summary = {"seed": SEED,
                   "population": f"{population} tagged internal references in section text that his generator "
                                 f"resolves to a live section, unique by site and target, in instruments of at most "
                                 f"400 sections",
                   "sound": {"n": len(sound), "expected": "resolved",
                             "passed": sum(1 for o in ctl if o["list"] == "control_sound" and o["result"] == "resolved"),
                             "results": dict(Counter(o["result"] for o in ctl if o["list"] == "control_sound"))},
                   "seeded": {"n": len(seeded), "expected": "dangling", "mutation": "target number + 'zq'",
                              "passed": sum(1 for o in ctl if o["list"] == "control_seeded" and o["result"] == "dangling"),
                              "results": dict(Counter(o["result"] for o in ctl if o["list"] == "control_seeded"))}}
    open(os.path.join(OUT, "controls/controls.json"), "w").write(json.dumps(ctl_summary, indent=2) + "\n")

    def count(key, sel=lambda o: True):
        return dict(sorted(Counter(o[key] for o in out if sel(o) and o.get(key)).items()))

    tag_false = [o for o in out if o.get("tag_number_in_words") is False]
    caveat_counts = Counter(c["kind"] for f in faults + others for c in f["caveats"])
    summary = {
        "standard": STANDARD,
        "resolutions": count("result", lambda o: o["result"] != "outside_core"),
        "outside_core": count("outside_core"),
        "resolution_cases": count("case"),
        "undetermined_because": count("because"),
        "broken_by_basis": count("broken_by_basis"),
        "repealed_before_commencement": sum(1 for o in out if o.get("repealed_before_commencement")),
        "caveats": dict(sorted(caveat_counts.items())),
        "as_of": D, "as_known_on": K,
        "source": {"lean_canadian_law_commit": HIS_COMMIT, "laws_lois_xml_commit": XML_COMMIT,
                   "lists": ["results/faults-internal.csv", "results/faults-external.csv (link names a chapter)",
                             "results/counts.json refsToTombstones, recovered by src/reproduce.py"]},
        "rows": len(out),
        "by_list": {l: {res: n for res, n in sorted(Counter(
            "/".join(x for x in (o["result"], o.get("case") or o.get("because") or o.get("outside_core")) if x)
            for o in out if o["list"] == l).items())} for l in ("placeholder", "dangling")},
        "faults": len(faults),
        "by_family": {"reference": len(faults)},
        "by_kind": dict(sorted(Counter(f["kind"] for f in faults).items())),
        "by_basis": {"mechanical": len(faults)},
        "by_pattern": dict(sorted(Counter(o["pattern"] for o in out if o["list"] == "dangling" and o.get("pattern")).items())),
        "source_predates_coverage": sum(1 for o in out if o.get("S") and o.get("coverage_from")
                                        and o["S"] < o["coverage_from"]),
        "source_outside_sections": sum(1 for o in out if o["matched"] and not o.get("sec_label")
                                       and o["kind"] != "notInIndex"),
        "tag_number_not_in_words": {"total": len(tag_false), **dict(sorted(Counter(o["result"] for o in tag_false).items()))},
        "controls": {"sound": f"{ctl_summary['sound']['passed']}/{len(sound)}",
                     "seeded": f"{ctl_summary['seeded']['passed']}/{len(seeded)}"},
        "requests": 0,
        "partial": False,
        "review": "Not reviewed. No reader has read any row, tag or pattern class; every result and every pattern is mechanical.",
    }
    open(os.path.join(OUT, "results/summary.json"), "w").write(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")

    cover = {}
    for o in out + ctl:
        if o.get("coverage_from") and o["kind"] != "notInIndex":
            cover[o["chapter"] + ("" if o["group"].startswith("en") else " (fr)")] = (o["coverage_from"], o["renditions_held"])
    form = {
        "jurisdiction": "CA",
        "scope": ["statutes", "regulations"],
        "as_of": D, "as_known_on": K,
        "sources": [
            {"name": "lean-canadian-law, federal fault lists", "url": "https://github.com/richardsondx/lean-canadian-law",
             "commit": HIS_COMMIT, "file": "results/faults-internal.csv",
             "sha256": hashlib.sha256(his_file("results/faults-internal.csv")).hexdigest(), "retrieved": RETRIEVED},
            {"name": "lean-canadian-law, federal fault lists", "url": "https://github.com/richardsondx/lean-canadian-law",
             "commit": HIS_COMMIT, "file": "results/faults-external.csv",
             "sha256": hashlib.sha256(his_file("results/faults-external.csv")).hexdigest(), "retrieved": RETRIEVED},
            {"name": "Consolidated Acts and regulations of Canada, LIMS XML, with git history",
             "register": REGISTER, "url": "https://github.com/justicecanada/laws-lois-xml",
             "commit": XML_COMMIT, "retrieved": RETRIEVED,
             "note": "A rendition is one lims:pit-date of a file, read from the latest commit that carries it. "
                     "Each row names the sha256 of its source file's bytes at the commit above."},
        ],
        "levels": ["references"],
        "prover": "none (git history lookups)",
        "results": "results/",
        "licence": {"code": "Apache-2.0", "data": "CC0-1.0"},
        "coverage": [{"regulation": k, "from": v[0], "held": v[1], "named": v[1]} for k, v in sorted(cover.items())],
    }
    open(os.path.join(OUT, "formalisation.json"), "w").write(json.dumps(form, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"by_list": summary["by_list"], "controls": summary["controls"]}, indent=1))


if __name__ == "__main__":
    main()


