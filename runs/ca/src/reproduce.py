"""Rerun lean-canadian-law's own generator against laws-lois-xml.

Imports tools/generate.py from the clone in work/sources, parses the
XML clone, emits into work/cache/ca/emit (never into his repository),
and records the references his faults() counts as resolving only to a
repealed placeholder, which he counts but does not list.

Writes work/cache/ca/parse.json, work/cache/ca/emit/ and
work/cache/ca/tombstone-refs.csv.
"""
import csv
import importlib.util
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HIS = os.environ.get("CA_HIS", os.path.join(ROOT, "work/sources/lean-canadian-law"))
XML = os.path.join(ROOT, "work/sources/laws-lois-xml")
CACHE = os.environ.get("CA_OUT", os.path.join(ROOT, "work/cache/ca"))

spec = importlib.util.spec_from_file_location("his_generate", os.path.join(HIS, "tools/generate.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

parse_path = os.path.join(CACHE, "parse.json")
if os.path.exists(parse_path):
    with open(parse_path) as f:
        cache = json.load(f)
else:
    cache = gen.collect(XML)
    with open(parse_path, "w") as f:
        json.dump(cache, f, ensure_ascii=False)

group_of = {}
for g, recs in cache.items():
    for r in recs:
        group_of[id(r)] = (g, r["chapter"], r["file"])

tomb_rows = []
his_faults = gen.faults


def faults(rec, *a, **k):
    out = his_faults(rec, *a, **k)
    g, chapter, fname = group_of[id(rec)]
    for site, target, _ctx, where in out[4]:
        tomb_rows.append([g, chapter, fname, site, target, where])
    return out


gen.faults = faults
gen.emit(cache, os.path.join(CACHE, "emit"))

with open(os.path.join(CACHE, "tombstone-refs.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["group", "chapter", "file", "site", "target", "context"])
    w.writerows(tomb_rows)
print("tombstone refs:", len(tomb_rows), file=sys.stderr)
