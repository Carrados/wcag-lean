#!/usr/bin/env python3
"""Turn the WCAG 2.2 Recommendation source into structured data.

Usage: python3 -I extract.py <path-to-wcag-source> <out-dir>

The source is the w3c/wcag repository at tag WCAG22-20241212 (the current
Recommendation). We assemble index.html the way ReSpec does (replacing each
data-include with the file it names), then record:

  - every principle, guideline and success criterion, with its number
  - every glossary term and the names it can be linked by
  - every cross-reference: term links (<a>term</a>), in-document links
    (href="#id"), and numbered citations ("Success Criterion 4.1.2")

Nothing is judged here. Judgement happens in Lean.
"""
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

SRC = Path(sys.argv[1]) / "guidelines"
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def assemble() -> BeautifulSoup:
    soup = BeautifulSoup((SRC / "index.html").read_text(encoding="utf-8"), "lxml")
    missing = []
    for el in soup.select("[data-include]"):
        path = SRC / el["data-include"]
        if not path.exists():
            missing.append(el["data-include"])
            continue
        frag = BeautifulSoup(path.read_text(encoding="utf-8"), "lxml")
        body = frag.body if frag.body else frag
        nodes = list(body.children)
        for node in nodes:
            if getattr(node, "get", None) and node.get("id"):
                node["data-source-file"] = el["data-include"]
            el.insert_before(node)
        el["data-included-from"] = el["data-include"]
        if el.get("data-include-replace") == "true":
            el.decompose()
    return soup, missing


def normative_text(sc) -> str:
    """The criterion's normative wording: its section, less the heading,
    the level marker, notes and change markers."""
    frag = BeautifulSoup(str(sc), "lxml")
    for el in frag.select("h4, p.conformance-level, .note, .change"):
        el.decompose()
    return re.sub(r"\s+", " ", frag.get_text(" ")).strip()


def definition_text(dfn) -> str:
    """A glossary term's normative definition: its <dd>, less notes,
    examples and change markers."""
    dt = dfn.find_parent("dt")
    dd = dt.find_next_sibling("dd") if dt else None
    if dd is None:
        return ""
    frag = BeautifulSoup(str(dd), "lxml")
    for el in frag.select(".note, .example, .change"):
        el.decompose()
    return re.sub(r"\s+", " ", frag.get_text(" ")).strip()


def plural_forms(term: str) -> set:
    """ReSpec's default pluralisation, approximated generously so that we
    never report a link as broken when ReSpec would have resolved it."""
    forms = {term}
    last = term.split(" ")[-1]
    head = term[: len(term) - len(last)]
    if last.endswith("y") and len(last) > 1 and last[-2] not in "aeiou":
        forms.add(head + last[:-1] + "ies")
    if last.endswith(("s", "x", "z", "ch", "sh")):
        forms.add(head + last + "es")
    forms.add(head + last + "s")
    return forms


def main():
    soup, missing_includes = assemble()

    # ---- structure and numbering -------------------------------------
    structure = []
    sc_number = {}  # id -> "1.1.1"
    for p_i, principle in enumerate(soup.select("section.principle"), 1):
        structure.append({"kind": "principle", "id": principle["id"], "num": f"{p_i}",
                          "title": norm(principle.find(["h2"]).get_text())})
        for g_i, guideline in enumerate(principle.select(":scope > section.guideline"), 1):
            gnum = f"{p_i}.{g_i}"
            structure.append({"kind": "guideline", "id": guideline["id"], "num": gnum,
                              "title": norm(guideline.find("h3").get_text())})
            for s_i, sc in enumerate(guideline.select(":scope > section.sc"), 1):
                num = f"{gnum}.{s_i}"
                sc_number[sc["id"]] = num
                level = sc.select_one("p.conformance-level")
                m = re.search(r"sc/(\d\d)/", sc.get("data-source-file", ""))
                structure.append({"kind": "sc", "id": sc["id"], "num": num,
                                  "title": norm(sc.find("h4").get_text()),
                                  "level": level.get_text(strip=True) if level else "",
                                  "since": m.group(1) if m else "",
                                  "text": normative_text(sc),
                                  "marked_new": "new" in (sc.get("class") or [])})

    # ---- glossary -----------------------------------------------------
    terms = []
    names = {}  # name -> dfn id
    dup_names = []
    for dfn in soup.find_all("dfn"):
        did = dfn.get("id", "")
        lts = [norm(x) for x in dfn.get("data-lt", "").split("|") if x.strip()]
        base = [norm(dfn.get_text())] if not dfn.get("data-lt-nodefault") else []
        all_names = sorted(set(base + lts))
        terms.append({"id": did, "names": all_names, "definition": definition_text(dfn)})
        for n in all_names:
            for f in plural_forms(n):
                if f in names and names[f] != did and f == n:
                    dup_names.append({"name": n, "ids": [names[f], did]})
                names.setdefault(f, did)

    # ---- ids present in the document -----------------------------------
    ids = sorted({el["id"] for el in soup.find_all(id=True)})
    id_counts = {}
    for el in soup.find_all(id=True):
        id_counts[el["id"]] = id_counts.get(el["id"], 0) + 1
    dup_ids = sorted(k for k, v in id_counts.items() if v > 1)

    # ---- cross-references ----------------------------------------------
    def where(el):
        sec = el.find_parent("section", id=True)
        dd = el.find_parent("dd")
        if dd is not None:
            dt = dd.find_previous_sibling("dt")
            d = dt.find("dfn") if dt else None
            if d is not None and d.get("id"):
                return "term:" + d["id"]
        return sec["id"] if sec else "?"

    def role(el):
        """Is this link in defining text, or in a note or example?"""
        for e in el.parents:
            cls = e.get("class") or []
            if "note" in cls:
                return "note"
            if "example" in cls:
                return "example"
        return "text"

    term_refs, id_refs, citations = [], [], []
    for a in soup.find_all("a"):
        href = a.get("href")
        text = norm(a.get_text())
        if href is None:
            key = norm(a["data-lt"]) if a.get("data-lt") else text
            term_refs.append({"text": key, "in": where(a), "role": role(a),
                              "target": names.get(key)})
        elif href.startswith("#"):
            target = href[1:]
            id_refs.append({"target": target, "text": text, "in": where(a), "role": role(a)})
            m = re.match(r"(success criteri(?:on|a)|guideline|principle)\s+(\d+(?:\.\d+)*)", text)
            if m:
                citations.append({"cited": m.group(2), "target": target,
                                  "text": text, "in": where(a)})

    # ---- the document's own claims about which criteria are new -------
    new_list = []
    sec = soup.find(id="new-features-in-wcag-2-2")
    for li in sec.find_all("li") if sec else []:
        a = li.find("a")
        m = re.match(r"\s*(\d+\.\d+\.\d+)", li.get_text())
        lv = re.search(r"\((A{1,3})\)\s*$", li.get_text().strip())
        new_list.append({"num": m.group(1) if m else "", "target": a["href"][1:],
                         "title": norm(a.get_text()), "level": lv.group(1) if lv else ""})
    removed = []
    sec = soup.find(id="comparison-with-wcag-2-1")
    for a in sec.find_all("a", href=True) if sec else []:
        m = re.match(r"(\d+\.\d+\.\d+)\s+(.*)", norm(a.get_text()))
        if m:
            removed.append({"num": m.group(1), "target": a["href"][1:], "title": m.group(2)})

    used_dfns = {r["target"] for r in term_refs if r["target"]} | {r["target"] for r in id_refs}
    unused_terms = sorted(t["id"] for t in terms if t["id"] not in used_dfns)

    # numbers of every numbered thing, so citations can be checked
    numbered = {s["id"]: s["num"] for s in structure}

    data = {
        "source": {"repo": "https://github.com/w3c/wcag", "tag": "WCAG22-20241212"},
        "structure": structure,
        "terms": terms,
        "ids": ids,
        "numbered": numbered,
        "term_refs": term_refs,
        "id_refs": id_refs,
        "citations": citations,
        "claimed_new": new_list,
        "claimed_removed": removed,
        "missing_includes": missing_includes,
        "duplicate_ids": dup_ids,
        "duplicate_term_names": dup_names,
        "unused_terms": unused_terms,
    }
    (OUT / "wcag22.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    counts = {k: len(v) for k, v in data.items() if isinstance(v, (list, dict))}
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
