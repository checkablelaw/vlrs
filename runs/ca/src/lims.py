"""Read Justice Canada LIMS XML with byte offsets.

walk() follows lean-canadian-law's site rules (tools/generate.py,
parse_file at his commit c56ea37) so a reference found here can be
matched to a row of his. Elements keep their byte span in the file.
"""
import hashlib
import re
import subprocess
import xml.parsers.expat

XML_REPO = None
PART_RE = re.compile(r"^(PART|PARTIE|Part|Partie)\s+([0-9]+|[IVXLCDM]+)(?![a-z])")
QUOTED = ("ConventionAgreementTreaty", "ReadAsText", "AmendedText", "QuotedText")
PROVISIONS = ("Section", "Subsection", "Paragraph", "Subparagraph", "Clause",
              "Subclause", "Subsubclause", "Definition", "Provision")


class Node:
    __slots__ = ("tag", "attrs", "children", "text", "tail", "start", "end", "parent")

    def __init__(self, tag, attrs, start, parent):
        self.tag, self.attrs, self.start, self.parent = tag, attrs, start, parent
        self.children, self.text, self.tail, self.end = [], "", "", None

    def get(self, k, d=None):
        return self.attrs.get(k, d)

    def iter(self, tag=None):
        if tag is None or self.tag == tag:
            yield self
        for c in self.children:
            yield from c.iter(tag)

    def itertext(self):
        yield self.text
        for c in self.children:
            yield from c.itertext()
            yield c.tail

    def ancestors(self):
        a = self.parent
        while a is not None:
            yield a
            a = a.parent


def parse(data):
    p = xml.parsers.expat.ParserCreate()
    root, stack = [None], []

    def start(name, attrs):
        n = Node(name, attrs, p.CurrentByteIndex, stack[-1] if stack else None)
        if stack:
            stack[-1].children.append(n)
        else:
            root[0] = n
        stack.append(n)

    def end(name):
        n = stack.pop()
        i = p.CurrentByteIndex
        n.end = data.index(b">", i if data[i:i + 2] == b"</" else n.start) + 1

    def chars(s):
        if not stack:
            return
        cur = stack[-1]
        if cur.children:
            cur.children[-1].tail += s
        else:
            cur.text += s

    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, chars
    p.Parse(data, True)
    return root[0]


def txt(e):
    if e is None:
        return ""
    return " ".join("".join(e.itertext()).split())


def label_of(e):
    for c in e.children:
        if c.tag == "Label":
            return txt(c)
    return ""


def section_label(e):
    lab = label_of(e)
    if lab.startswith("*"):
        lab = lab[1:].strip()
    if lab.endswith(".") and len(lab) > 1:
        lab = lab[:-1].rstrip()
    return lab


def _has_parts(sched):
    for h in sched.iter("Heading"):
        if not PART_RE.match(txt(h)):
            continue
        a, bad = h.parent, False
        while a is not None and a is not sched:
            if a.tag in ("Section", "RelatedOrNotInForce") + QUOTED:
                bad = True
                break
            a = a.parent
        if not bad:
            return True
    return False


def walk(root):
    """Yield ('xref', node, site) for XRefInternal outside blocks, quotes and
    tables, ('xrefext', node, site) for XRefExternal outside blocks, and
    ('section', node, site) for each host section, as his parse_file does."""
    st = {"sched": 0, "block": 0, "quoted": 0, "tbl": 0, "base": None,
          "part": 0, "mode": False, "secdepth": 0}
    out = []

    def go(e, ctx, site):
        if e.tag == "RelatedOrNotInForce":
            st["block"] += 1
            for c in e.children:
                go(c, ctx, site)
            st["block"] -= 1
            return
        if e.tag in ("TableGroup", "table"):
            st["tbl"] += 1
            for c in e.children:
                go(c, ctx, site)
            st["tbl"] -= 1
            return
        if e.tag in QUOTED:
            st["quoted"] += 1
            for c in e.children:
                go(c, ctx, site)
            st["quoted"] -= 1
            return
        if e.tag == "Schedule":
            st["sched"] += 1
            base = f"sch{st['sched']}"
            mode = _has_parts(e)
            saved = (st["base"], st["part"], st["mode"])
            st["base"], st["part"], st["mode"] = base, 0, mode
            ctx0 = base + ("p0" if mode else "")
            for c in e.children:
                go(c, ctx0, f"{ctx0}:")
            st["base"], st["part"], st["mode"] = saved
            return
        if e.tag == "Heading":
            if st["mode"] and st["secdepth"] == 0 and st["block"] == 0 and \
                    st["quoted"] == 0 and PART_RE.match(txt(e)):
                st["part"] += 1
        if e.tag == "Section":
            lab = section_label(e)
            eff = ctx
            if st["base"]:
                eff = st["base"] + (f"p{st['part']}" if st["mode"] else "")
            site = f"{eff}:{lab}"
            if st["block"] == 0 and st["quoted"] == 0:
                out.append(("section", e, site))
        if e.tag == "XRefInternal" and st["block"] == 0 and st["quoted"] == 0 \
                and st["tbl"] == 0:
            out.append(("xref", e, site))
        if e.tag == "XRefExternal" and st["block"] == 0:
            link = e.get("link") or ""
            if not (e.get("isURL") == "true" or link.startswith(("http://", "https://"))) \
                    and st["quoted"] == 0:
                out.append(("xrefext", e, site))
        is_sec = e.tag == "Section"
        if is_sec:
            st["secdepth"] += 1
        for c in e.children:
            go(c, ctx, site)
        if is_sec:
            st["secdepth"] -= 1

    go(root, "body", "frontmatter")
    return out


def is_tombstone(sec):
    body = " ".join(txt(c) for c in sec.children if c.tag not in ("Label", "MarginalNote"))
    return bool(re.match(r"^\[(Repealed|Abrogé)", body)), body


def fragment_date(e):
    """The innermost element at or above e that states lims:inforce-start-date."""
    for a in [e] + list(e.ancestors()):
        d = a.get("lims:inforce-start-date")
        if d:
            return a, d
    return None, None


def unit_path(e):
    """Labels from the enclosing section down to the innermost provision."""
    chain = [a for a in [e] + list(e.ancestors()) if a.tag in PROVISIONS]
    chain.reverse()
    parts = []
    for a in chain:
        if a.tag == "Section":
            parts.append(section_label(a))
        elif a.tag == "Definition":
            t = None
            for c in a.iter():
                if c.tag in ("DefinedTermEn", "DefinedTermFr"):
                    t = txt(c)
                    break
            parts.append(f"[def {t}]")
        else:
            parts.append(label_of(a))
    return "".join(parts)


def sha256(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", XML_REPO] + list(args), check=True,
                          capture_output=True).stdout


def show(commit, path):
    return git("show", f"{commit}:{path}")
