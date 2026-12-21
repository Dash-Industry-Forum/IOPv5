"""Compare a published IOP PDF with the built HTML of the same part.

    python tools/reconciliation/compare_published.py PUBLISHED.pdf dist/partNN.html OUTPUT_FOLDER

Writes four files and prints a summary:

    clauses.csv       every published clause and the clause of the draft that matches it
    requirements.csv  every published sentence with shall, should, may, must or can,
                      and whether the draft has it: identical, changed, or missing
    additions.csv     every such sentence of the draft that the published version lacks
    figures.csv       every figure and table caption of the published version

"identical" means the same words in the same order. Case, punctuation, markup and
citation marks are ignored, so a person still has to check numbers in tables and
formulas. Needs PyMuPDF (python -m pip install pymupdf); the build does not.
"""
import csv, difflib, html, re, sys
from pathlib import Path

MODAL = re.compile(r"\b(shall|should|must|may|can(?:not)?|recommended|required|optional|mandatory)\b", re.I)
FRONT = re.compile(r"^(Contents|Intellectual Property|IPR|Disclaimer|Foreword|Modal verbs|References|Index|Conformance|"
                   r"Table of Contents|Issues Index|Terms defined|DASH-IF Interoperability Points|DASH-IF IOP|Change History|Normative references$|Informative references$)", re.I)
HEAD = re.compile(r"^((?:\d+|[A-Z])(?:\.\d+)*)\.?\s+(\S.*)$")


def words(text):
    text = re.sub(r"\[(?:i\.)?[0-9x]+\]", " ", text)
    return re.findall(r"[a-z0-9]+", text.lower().replace("\u200b", "").replace("ﬁ", "fi").replace("ﬂ", "fl"))


def read_pdf(path):
    """List of [number, title, text] in reading order."""
    import pymupdf
    clauses, last, left = [["", "front", ""]], None, 0
    for page in pymupdf.open(path):
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                spans = [s for s in line["spans"] if s["text"].strip()]
                if not spans:
                    continue
                text = "".join(s["text"] for s in line["spans"]).replace("\u200b", " ").replace("\xa0", " ").strip()
                if re.match(r"^(DASH-IF|DASH-IF IOP-?\d* ?V[\d.]+.*|\d{1,3})$", text) and max(s["size"] for s in spans) <= 9.6:
                    continue                                  # running header and page number
                if re.search(r"\.{8,}", text):
                    continue                                  # table of contents
                size, top = max(s["size"] for s in spans), line["bbox"][1]
                if size >= 11.5 and "Arial" in spans[0]["font"]:
                    if last and abs(last[0] - size) < .1 and top - last[1] < size * 1.6 and top >= last[1] - 2 and not clauses[-1][2]:
                        clauses[-1][1] += " " + text          # number and title, or a title on two lines
                    else:
                        clauses.append(["", text, ""])
                    last = (size, top)
                else:
                    # a list mark, or a jump to another table column, starts a new unit
                    mark = re.match(r"^([•\-–o\uf0b7]|\d{1,2}[.)]|[a-z][.)])(\s|$)", text)
                    jump = abs(line["bbox"][0] - left) > 25
                    clauses[-1][2] += (" ¶ " if mark or jump else " ") + (text[mark.end():] if mark else text)
                    left = line["bbox"][0]
    for c in clauses:
        title = " ".join(c[1].split())
        m = re.match(r"^(Annex [A-Z])\s*(?:\((?:normative|informative)\))?\s*:?\s*(.*)$", title) or HEAD.match(title)
        c[0], c[1] = (m[1].replace("Annex ", ""), m[2]) if m else ("", title)
    return clauses


def read_html(path):
    """List of [number, title, text, anchor] and the captions."""
    from lxml import html as lx
    doc = lx.fromstring(Path(path).read_text(encoding="utf-8"))
    body = doc.find(".//main")
    body = doc.body if body is None else body
    for bad in body.xpath('.//script|.//style|.//a[@class="self-link"]|.//*[contains(concat(" ",@class," ")," dfn-panel ")]'):
        bad.drop_tree()
    captions = [" ".join(c.text_content().split()) for c in body.iter("caption", "figcaption")]
    clauses = [["", "front", "", ""]]
    blocks = {"p", "li", "td", "th", "tr", "dt", "dd", "div", "table", "ul", "ol", "pre", "figure", "figcaption", "caption", "section"}

    def walk(el):
        if not isinstance(el.tag, str):
            return
        if re.fullmatch(r"h[1-6]", el.tag):
            title = " ".join(el.text_content().split())
            m = re.match(r"^(Annex [A-Z])\s*(?:\((?:normative|informative)\))?\s*:?\s*(.*)$", title) or HEAD.match(title)
            clauses.append([(m[1].replace("Annex ", "") if m else ""), (m[2] if m else title), "", el.get("id", "")])
            return
        full = " ".join(el.text_content().split()) if el.tag == "a" else ""
        if full.startswith("§"):                              # link to a clause: keep the number only
            clauses[-1][2] += " " + (full.split() + [""])[1 if full[1:2] == " " else 0].strip("§") + " "
            return
        if el.tag == "a" and (el.get("data-link-type") == "biblio" or re.fullmatch(r"\[[^\]]+\]", full)):
            return
        if el.tag in blocks:
            clauses[-1][2] += " ¶ "
        clauses[-1][2] += el.text or ""
        for child in el:
            walk(child)
            clauses[-1][2] += child.tail or ""
        if el.tag in blocks:
            clauses[-1][2] += " ¶ "
    walk(body)
    return clauses, captions


def sentences(text):
    parts = re.split(r"¶|(?<=[.;:?!])\s+(?=[A-Z@“\"(])", text)
    return [" ".join(p.split()) for p in parts if len(words(p)) >= 4]


def best(target, pool):
    """(similarity, item) of the most similar sentence; pool is [(words, set, item)]."""
    tset, found = set(target), (0, None)
    ranked = sorted(pool, key=lambda p: -len(tset & p[1]) / (len(tset | p[1]) or 1))[:6]
    for w, _, item in ranked:
        r = difflib.SequenceMatcher(None, target, w, autojunk=False).ratio()
        if r > found[0]:
            found = (r, item)
    return found


def compare(source, other):
    """Rows (clause, title, sentence, result, similarity, clause of other, closest) for modal sentences of source."""
    joined = " " + " ".join(" ".join(words(c[2])) for c in other) + " "
    pool = [(words(s), set(words(s)), (c, s)) for c in other for s in sentences(c[2])]
    for c in source:
        if FRONT.match(c[1]) or c[1] == "front":
            continue
        for s in sentences(c[2]):
            if not MODAL.search(s):
                continue
            w = words(s)
            ratio, hit = best(w, pool)
            same = f" {' '.join(w)} " in joined
            result = "identical" if same else "changed" if ratio >= .6 else "missing"
            yield [c[0], c[1], s, result, "1.00" if same else f"{ratio:.2f}", hit[0][0] if hit else "", "" if same or not hit else hit[1]]


def write(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([head] + rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pdf, page, out = map(Path, sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    pub, (draft, captions) = read_pdf(pdf), read_html(page)
    rows, order = [], []
    for c in pub:
        if FRONT.match(c[1]) or c[1] == "front" or not c[1]:
            continue
        score = lambda d: difflib.SequenceMatcher(None, words(c[1]), words(d[1]), autojunk=False).ratio() + (.3 if d[0] == c[0] and c[0] else 0)
        near = sorted(draft, key=score)[-8:]
        top, mine = score(near[-1]), set(words(c[2]))
        near = [x for x in near if score(x) > top - .01 or score(x) >= .95]
        d = max(near, key=lambda x: (len(mine & set(words(x[2]))) / (len(mine) or 1), score(x)))
        found = score(d) >= .75
        a, b = words(c[2]), words(d[2]) if found else []
        kept = sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
        share = 1 if not a else kept / len(a)
        extra = 0 if not b else 1 - kept / len(b)
        rows.append([c[0], c[1], len(a), d[0] if found else "", d[1] if found else "", d[3] if found else "",
                     f"{share:.0%}", f"{extra:.0%}" if found else "", "yes" if found and d[0] == c[0] else "no"])
    write(out / "clauses.csv", ["published clause", "title", "words", "draft clause", "draft title", "anchor",
                                "published words kept", "draft words added", "same number"], rows)
    req = [[f"R{i:03}"] + r for i, r in enumerate(compare(pub, draft), 1)]
    write(out / "requirements.csv", ["id", "published clause", "title", "published text", "result", "similarity", "draft clause", "closest draft text"], req)
    add = [r for r in compare([d for d in draft], pub) if r[3] != "identical"]
    write(out / "additions.csv", ["draft clause", "title", "draft text", "result", "similarity", "published clause", "closest published text"], add)
    figs = []
    for c in pub:
        if c[1] == "front":
            continue
        for m in re.finditer(r"(?:^|¶|\s)((?:Figure|Table)\s+[A-Z]?\d+(?:[.\- ]{1,3}\d+)?\w?)\s*[:–—-]?\s+([A-Z][^¶]{3,110})", c[2]):
            cap = " ".join(m[2].split())
            if re.search(r"^(shows|provides|and|or|The following)\b", cap):
                continue
            s = max(((difflib.SequenceMatcher(None, words(cap)[:9], words(re.sub(r"^(Figure|Table)\s*[\d.\-]+", "", x))[:9]).ratio(), x) for x in captions), default=(0, ""))
            figs.append([c[0], m[1], cap[:110], s[1] if s[0] >= .5 else "", "found" if s[0] >= .5 else "check"])
    write(out / "figures.csv", ["published clause", "number", "caption (start)", "draft caption", "result"], figs)
    n = lambda rs, i, v: sum(r[i] == v for r in rs)
    total = sum(r[2] for r in rows) or 1
    print(f"clauses: {len(rows)}, in draft {sum(bool(r[3] or r[5]) for r in rows)}, same number {n(rows, 8, 'yes')}; "
          f"published words kept {sum(r[2] * float(r[6][:-1]) / 100 for r in rows) / total:.1%}")
    print(f"sentences with modal verbs: {len(req)}; identical {n(req, 4, 'identical')}, changed {n(req, 4, 'changed')}, missing {n(req, 4, 'missing')}")
    print(f"draft sentences not in the published version: changed {n(add, 3, 'changed')}, new {n(add, 3, 'missing')}")
    print(f"figure and table captions: {len(figs)}, found {n(figs, 4, 'found')}, to check {n(figs, 4, 'check')}")


if __name__ == "__main__":
    main()
