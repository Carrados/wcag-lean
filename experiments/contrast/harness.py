#!/usr/bin/env python3
"""Experiment 1, harness: run W3C's ACT contrast test cases in headless Chrome.

Usage: python3 harness.py <act-repo> [--out DIR]

For every test case of ACT rules afw4f7 (SC 1.4.3) and 09o5cg (SC 1.4.6) it
runs two independent methods:

  M (model):  extract the inputs of the simple rendering model from the
              browser's computed styles (text colour, effective background
              colour composited up the ancestor chain, font size, weight),
              flag everything the model cannot represent, and ask model.py
              (Agent A's Python mirror of the Lean model) for a verdict.

  P (pixels): ACT's own pixel definitions, implemented directly. Foreground
              pixels of a character are the pixels that change when the CSS
              color property changes; background pixels are the other pixels
              in the character's bounding box; the test is the highest
              possible contrast between the two sets. This is the reference
              the model is checked against (S2), and it uses no model code.

See HARNESS-NOTES.md for every interpretation choice and tolerance.
"""
import argparse
import functools
import http.server
import io
import json
import os
import socketserver
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
RULES = {"afw4f7": {"sc": "1.4.3", "normal": 4.5, "large": 3.0},
         "09o5cg": {"sc": "1.4.6", "normal": 7.0, "large": 4.5}}

# Pre-registered tolerances (fixed before the first run; see notes).
BG_TOL = 8     # max channel difference between style background and pixel background
FG_TOL = 16    # max channel difference between style foreground and the solid glyph colour

# ---------------------------------------------------------------- colour maths
def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = rgb[:3]
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def ratio(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def over(top, bottom):
    """Straight-alpha source-over compositing; colours are (r, g, b, a), a in 0..1."""
    ta, ba = top[3], bottom[3]
    a = ta + ba * (1 - ta)
    if a == 0:
        return (0.0, 0.0, 0.0, 0.0)
    rgb = [(top[i] * ta + bottom[i] * ba * (1 - ta)) / a for i in range(3)]
    return (rgb[0], rgb[1], rgb[2], a)


def is_large(font_px, weight):
    return font_px >= 24 - 1e-6 or (weight >= 700 and font_px >= 18.66 - 1e-6)


# ---------------------------------------------------------------- local server
def serve(act_repo):
    """Serve the ACT assets at /WAI/content-assets/wcag-act-rules/ so the test
    cases' absolute asset paths resolve as they do on w3.org."""
    root = Path(tempfile.mkdtemp())
    (root / "WAI" / "content-assets").mkdir(parents=True)
    os.symlink(Path(act_repo) / "content-assets" / "wcag-act-rules",
               root / "WAI" / "content-assets" / "wcag-act-rules")
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(root))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{httpd.server_address[1]}/WAI/content-assets/wcag-act-rules/"


# ---------------------------------------------------------------- in-page code
COLLECT_JS = r"""
() => {
  const WIDGET_OR_GROUP = new Set(['button','checkbox','gridcell','link','menuitem','menuitemcheckbox',
    'menuitemradio','option','progressbar','radio','scrollbar','searchbox','separator','slider','spinbutton',
    'switch','tab','tabpanel','textbox','treeitem','combobox','grid','listbox','menu','menubar','radiogroup',
    'tablist','tree','treegrid','group','row','toolbar']);
  const NATIVE_WIDGET = new Set(['BUTTON','INPUT','SELECT','TEXTAREA','FIELDSET','OPTION','OPTGROUP','A']);
  function parentFlat(n) {
    if (n.assignedSlot) return n.assignedSlot;
    if (n.parentNode instanceof ShadowRoot) return n.parentNode.host;
    return n.parentNode;
  }
  function ancestors(n) { const out = []; let p = parentFlat(n); while (p && p.nodeType === 1) { out.push(p); p = parentFlat(p); } return out; }
  function isDisabledWidget(el) {
    try { if (el.matches(':disabled')) return true; } catch (e) {}
    if (el.getAttribute && el.getAttribute('aria-disabled') === 'true') {
      const role = (el.getAttribute('role') || '').trim().split(/\s+/)[0];
      if (WIDGET_OR_GROUP.has(role) || NATIVE_WIDGET.has(el.tagName)) return true;
    }
    return false;
  }
  // elements used in the accessible name of a disabled widget
  const disabledLabelEls = new Set();
  function allElements(root, acc) {
    for (const el of root.querySelectorAll('*')) { acc.push(el); if (el.shadowRoot) allElements(el.shadowRoot, acc); }
    return acc;
  }
  const els = allElements(document, []);
  for (const el of els) {
    if (!isDisabledWidget(el)) continue;
    const ids = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean);
    for (const id of ids) { const l = (el.getRootNode().getElementById ? el.getRootNode().getElementById(id) : null) || document.getElementById(id); if (l) disabledLabelEls.add(l); }
    if (el.labels) for (const l of el.labels) disabledLabelEls.add(l);
  }
  // walk the flat tree for text nodes
  const texts = [];
  function walk(node) {
    if (node.nodeType === 3) { texts.push(node); return; }
    if (node.nodeType !== 1 && node.nodeType !== 9 && node.nodeType !== 11) return;
    let kids;
    if (node.nodeType === 1 && node.shadowRoot) kids = node.shadowRoot.childNodes;
    else if (node.nodeType === 1 && node.tagName === 'SLOT') { const a = node.assignedNodes(); kids = a.length ? a : node.childNodes; }
    else kids = node.childNodes;
    for (const k of kids) walk(k);
  }
  walk(document);
  const docW = Math.max(document.documentElement.scrollWidth, innerWidth);
  const docH = Math.max(document.documentElement.scrollHeight, innerHeight);
  const items = [];
  let idx = 0;
  for (const t of texts) {
    if (!t.data.trim()) continue;
    const parent = parentFlat(t);
    if (!parent || parent.nodeType !== 1) continue;
    const item = {text: t.data.trim().slice(0, 80), parentTag: parent.tagName, flags: [], excluded: null};
    if (!(parent instanceof HTMLElement)) { item.excluded = 'parent is not an HTML element (' + parent.namespaceURI + ')'; items.push(item); continue; }
    if (['SCRIPT','STYLE','TITLE','HEAD','NOSCRIPT','TEMPLATE'].includes(parent.tagName)) continue;
    const anc = [parent, ...ancestors(parent)];
    if (anc.some(isDisabledWidget)) { item.excluded = 'disabled ancestor'; items.push(item); continue; }
    if (anc.some(a => disabledLabelEls.has(a))) { item.excluded = 'disabled label'; items.push(item); continue; }
    const r = document.createRange(); r.selectNodeContents(t);
    const rects = Array.from(r.getClientRects()).filter(x => x.width > 0 && x.height > 0);
    const box = r.getBoundingClientRect();
    const cs = getComputedStyle(parent);
    item.geomVisible = rects.length > 0 && cs.visibility !== 'hidden' && box.right > 0 && box.bottom > 0 && box.left < docW && box.top < docH;
    item.box = [box.left + scrollX, box.top + scrollY, box.width, box.height];
    // wrap in a span so the pixel method can change this text node's colour alone
    const span = document.createElement('span');
    span.setAttribute('data-h', String(idx));
    t.parentNode.insertBefore(span, t); span.appendChild(t);
    item.h = idx++;
    // style-model inputs
    item.color = cs.color; item.fontSize = parseFloat(cs.fontSize); item.fontWeight = parseInt(cs.fontWeight) || 400;
    item.textShadow = cs.textShadow; item.textFill = cs.webkitTextFillColor; item.textStroke = cs.webkitTextStrokeWidth;
    item.chain = anc.map(a => { const s = getComputedStyle(a); return {tag: a.tagName, bg: s.backgroundColor, bgImage: s.backgroundImage,
      opacity: parseFloat(s.opacity), filter: s.filter, blend: s.mixBlendMode, backdrop: s.backdropFilter || 'none', position: s.position}; });
    // what is actually beneath the middle of the text?
    if (item.geomVisible) {
      const cx = Math.min(Math.max(box.left + box.width / 2, 0), innerWidth - 1), cy = Math.min(Math.max(box.top + box.height / 2, 0), innerHeight - 1);
      const stack = (document.elementsFromPoint(cx, cy) || []);
      const ancSet = new Set(anc);
      item.foreignBeneath = stack.filter(e => !ancSet.has(e) && e !== span && e !== document.documentElement && e !== document.body)
        .map(e => ({tag: e.tagName, bg: getComputedStyle(e).backgroundColor, bgImage: getComputedStyle(e).backgroundImage}));
    }
    items.push(item);
  }
  return items;
}
"""


def parse_css_color(s):
    """Computed colours come back as rgb()/rgba() or color(srgb ...)."""
    s = s.strip()
    if s.startswith("rgb"):
        nums = s[s.index("(") + 1:s.index(")")].replace("/", ",").replace(" ", ",").split(",")
        nums = [n for n in nums if n]
        r, g, b = (float(x) for x in nums[:3])
        a = float(nums[3]) if len(nums) > 3 else 1.0
        return (r, g, b, a)
    if s.startswith("color(srgb"):
        parts = s[s.index("srgb") + 4:s.index(")")].replace("/", " ").split()
        r, g, b = (float(x) * 255 for x in parts[:3])
        a = float(parts[3]) if len(parts) > 3 else 1.0
        return (r, g, b, a)
    if s == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    raise ValueError(f"unparsed colour {s!r}")


def style_model_inputs(item):
    """Composite the text colour and ancestor backgrounds the way the simple
    model assumes: plain colours, group opacity, white canvas. Returns
    (fg_rgb, bg_rgb, flags)."""
    flags = []
    chain = item["chain"]  # innermost first
    for a in chain:
        if a["bgImage"] != "none":
            flags.append("background image or gradient behind text")
        if a["filter"] != "none":
            flags.append("CSS filter")
        if a["blend"] != "normal":
            flags.append("mix-blend-mode")
        if a["backdrop"] not in ("none", ""):
            flags.append("backdrop-filter")
    if item["textShadow"] != "none":
        flags.append("text-shadow")
    if item.get("textStroke") not in (None, "0px"):
        flags.append("text stroke")
    color = parse_css_color(item["color"])
    fill = item.get("textFill")
    if fill:
        f = parse_css_color(fill)
        if f != color:
            flags.append("-webkit-text-fill-color differs from color")
    if color[3] == 0:
        flags.append("transparent foreground")
    for e in item.get("foreignBeneath") or []:
        if e["bgImage"] != "none" or e["tag"] in ("IMG", "VIDEO", "CANVAS", "SVG", "svg", "IFRAME"):
            flags.append(f"non-ancestor {e['tag'].lower()} beneath text")
        elif parse_css_color(e["bg"])[3] > 0:
            flags.append(f"non-ancestor {e['tag'].lower()} with background beneath text")
    # Paint two pixels through the ancestor chain: one under a glyph, one not.
    def paint(with_text):
        layer = (0.0, 0.0, 0.0, 0.0)
        if with_text:
            layer = color
        for a in chain:  # innermost to outermost
            layer = over(layer, parse_css_color(a["bg"]))
            if a["opacity"] < 1:
                layer = (layer[0], layer[1], layer[2], layer[3] * a["opacity"])
        return over(layer, (255.0, 255.0, 255.0, 1.0))[:3]
    fg, bg = paint(True), paint(False)
    return tuple(round(x) for x in fg), tuple(round(x) for x in bg), sorted(set(flags))


# ---------------------------------------------------------------- pixel method
def shot(page):
    return np.asarray(Image.open(io.BytesIO(page.screenshot(full_page=True))).convert("RGB")).astype(np.int16)


def set_color(page, h, value):
    page.evaluate("([h, v]) => { const s = document.querySelector('[data-h=\"' + h + '\"]') ||"
                  " (function f(r){ for (const e of r.querySelectorAll('*')) { if (e.getAttribute('data-h') === h) return e;"
                  " if (e.shadowRoot) { const x = f(e.shadowRoot); if (x) return x; } } return null; })(document);"
                  " if (v === null) s.style.removeProperty('color'); else s.style.setProperty('color', v, 'important'); }",
                  [str(h), value])


def char_boxes(page, h):
    return page.evaluate("""(h) => {
      function find(r){ for (const e of r.querySelectorAll('*')) { if (e.getAttribute('data-h') === h) return e;
        if (e.shadowRoot) { const x = find(e.shadowRoot); if (x) return x; } } return null; }
      const s = find(document); const t = s.firstChild; const out = [];
      for (let i = 0; i < t.data.length; i++) {
        if (!t.data[i].trim()) continue;
        const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + 1);
        const b = r.getBoundingClientRect();
        if (b.width > 0 && b.height > 0) out.push([b.left + scrollX, b.top + scrollY, b.right + scrollX, b.bottom + scrollY]);
      }
      return out; }""", str(h))


def pixel_method(page, item, base):
    """ACT definitions, per character. Returns per-item pixel findings."""
    h = item["h"]
    set_color(page, h, "rgb(0, 0, 0)")
    black = shot(page)
    set_color(page, h, "rgb(255, 255, 255)")
    white = shot(page)
    set_color(page, h, "rgba(0, 0, 0, 0)")
    clear = shot(page)
    set_color(page, h, None)
    H = min(base.shape[0], black.shape[0], white.shape[0], clear.shape[0])
    W = min(base.shape[1], black.shape[1], white.shape[1], clear.shape[1])
    base, black, white, clear = (a[:H, :W] for a in (base, black, white, clear))
    fgmask = np.any(black != white, axis=2)
    visible = bool(np.any(base != clear))
    out = {"pixel_visible": visible, "chars": []}
    if not visible:
        return out
    worst = None
    fg_all, bg_all = [], []
    for (x0, y0, x1, y1) in char_boxes(page, h):
        # ACT's bounding box is the ink box: the smallest rectangle holding the
        # character's visible pixels, plus one pixel each side. Find the ink
        # within the character's layout box, widened 1px sideways and 3px up
        # and down for overhanging glyphs.
        rxa, rya = max(int(np.floor(x0)) - 1, 0), max(int(np.floor(y0)) - 3, 0)
        rxb, ryb = min(int(np.ceil(x1)) + 1, W), min(int(np.ceil(y1)) + 3, H)
        if rxb <= rxa or ryb <= rya:
            continue
        ys, xs = np.nonzero(fgmask[rya:ryb, rxa:rxb])
        if len(xs) == 0:
            continue
        xa, xb = max(rxa + xs.min() - 1, 0), min(rxa + xs.max() + 2, W)
        ya, yb = max(rya + ys.min() - 1, 0), min(rya + ys.max() + 2, H)
        m = fgmask[ya:yb, xa:xb]
        px = base[ya:yb, xa:xb]
        fg = px[m]
        bgp = px[~m]
        if len(fg) == 0 or len(bgp) == 0:
            continue
        fg_all.append(fg)
        bg_all.append(bgp)
        lf = np.array([luminance(c) for c in np.unique(fg, axis=0)])
        lb = np.array([luminance(c) for c in np.unique(bgp, axis=0)])
        hpc = max((lf.max() + 0.05) / (lb.min() + 0.05), (lb.max() + 0.05) / (lf.min() + 0.05))
        out["chars"].append(round(float(hpc), 3))
        worst = hpc if worst is None else min(worst, hpc)
    out["worst_char_hpc"] = None if worst is None else round(float(worst), 3)
    if fg_all:
        fg = np.concatenate(fg_all)
        bgp = np.concatenate(bg_all)
        bg_mode = Counter(map(tuple, bgp.tolist())).most_common(1)[0][0]
        d = np.abs(fg - np.array(bg_mode)).max(axis=1)
        solid = tuple(int(v) for v in fg[int(d.argmax())])
        out["pixel_bg_mode"] = [int(v) for v in bg_mode]
        out["pixel_fg_solid"] = list(solid)
        out["bg_mode_share"] = round(Counter(map(tuple, bgp.tolist())).most_common(1)[0][1] / len(bgp), 3)
    return out


# ---------------------------------------------------------------- verdicts
def aggregate(verdicts):
    """Item verdicts -> test-case verdict, following the ACT rule's outcome logic."""
    if not verdicts:
        return "inapplicable"
    if "fail" in verdicts:
        return "failed"
    if "not-representable" in verdicts:
        return "not-representable"
    if "undecided" in verdicts:
        return "undecided"
    return "passed"


def load_model():
    """Agent A's model.py. HARNESS_MODEL_DIR overrides the folder (used only
    for developing the harness against a stand-in; final runs use the real one)."""
    where = Path(os.environ.get("HARNESS_MODEL_DIR", HERE))
    sys.path.insert(0, str(where))
    for _ in range(240):
        if (where / "model.py").exists():
            try:
                import importlib
                m = importlib.import_module("model")
                if hasattr(m, "verdict_143") and hasattr(m, "verdict_146"):
                    return m
            except Exception as e:  # file mid-write
                print("waiting for model.py:", e, file=sys.stderr)
        time.sleep(15)
    raise SystemExit("model.py never appeared")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("act")
    ap.add_argument("--out", default=str(HERE))
    args = ap.parse_args()
    out = Path(args.out)
    model = load_model()
    base_url = serve(args.act)
    tcs = [t for t in json.load(open(Path(args.act) / "content-assets/wcag-act-rules/testcases.json"))["testcases"]
           if t["ruleId"] in RULES]
    results, cases = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
        for t in tcs:
            rule = RULES[t["ruleId"]]
            page = ctx.new_page()
            page.goto(base_url + t["relativePath"], wait_until="load")
            page.wait_for_timeout(150)
            base = None
            items = page.evaluate(COLLECT_JS)
            page.wait_for_timeout(50)
            base = shot(page)
            rec = {"rule": t["ruleId"], "sc": rule["sc"], "id": t["testcaseId"], "title": t["testcaseTitle"],
                   "approved": t.get("approved"), "expected": t["expected"], "items": []}
            m_verdicts, p_verdicts = [], []
            for it in items:
                r = {"text": it["text"], "parent": it["parentTag"]}
                if it.get("excluded"):
                    r["status"] = "inapplicable"
                    r["reason"] = it["excluded"]
                    rec["items"].append(r)
                    continue
                r["geom_visible"] = it["geomVisible"]
                fg, bg, flags = style_model_inputs(it)
                r.update({"fg": fg, "bg": bg, "font_px": it["fontSize"], "weight": it["fontWeight"],
                          "bold": it["fontWeight"] >= 700, "large": is_large(it["fontSize"], it["fontWeight"]),
                          "flags": flags})
                pm = pixel_method(page, it, base) if it["geomVisible"] else {"pixel_visible": False, "chars": []}
                r["pixel"] = pm
                # --- model method (M): geometric visibility, style inputs, model.py verdict
                if not it["geomVisible"]:
                    r["status"] = "inapplicable"
                    r["reason"] = "not visible (geometry: no box, hidden, or off the document)"
                elif flags:
                    r["status"] = "not-representable"
                    r["m_verdict"] = "not-representable"
                    m_verdicts.append("not-representable")
                else:
                    r["status"] = "modelled"
                    fn = model.verdict_143 if rule["sc"] == "1.4.3" else model.verdict_146
                    v = fn(fg, bg, it["fontSize"], it["fontWeight"] >= 700)
                    r["m_verdict"] = v
                    m_verdicts.append(v)
                    r["style_ratio_float"] = round(ratio(fg, bg), 3)
                # --- pixel method (P): ACT definitions on painted pixels
                if pm.get("pixel_visible") and pm.get("worst_char_hpc") is not None:
                    thr = rule["large"] if r["large"] else rule["normal"]
                    r["p_verdict"] = "pass" if pm["worst_char_hpc"] >= thr else "fail"
                    p_verdicts.append(r["p_verdict"])
                elif it["geomVisible"]:
                    r["p_note"] = "no visible pixels (ACT: not visible)"
                # --- S2: do the model's colours match what was painted?
                if r.get("status") == "modelled" and "pixel_fg_solid" in pm:
                    dbg = max(abs(a - b) for a, b in zip(bg, pm["pixel_bg_mode"]))
                    dfg = max(abs(a - b) for a, b in zip(fg, pm["pixel_fg_solid"]))
                    r["s2"] = {"bg_diff": dbg, "fg_diff": dfg, "agree": dbg <= BG_TOL and dfg <= FG_TOL,
                               "pixel_ratio": round(ratio(pm["pixel_fg_solid"], pm["pixel_bg_mode"]), 3)}
                    thr = rule["large"] if r["large"] else rule["normal"]
                    r["s2"]["verdict_from_pixel_colours"] = "pass" if r["s2"]["pixel_ratio"] >= thr else "fail"
                    cases.append({"rule": t["ruleId"], "sc": rule["sc"], "case": t["testcaseId"], "title": t["testcaseTitle"],
                                  "fg": list(fg), "bg": list(bg), "font_px": it["fontSize"], "bold": it["fontWeight"] >= 700,
                                  "large": r["large"], "model_verdict": r["m_verdict"],
                                  "case_expected": t["expected"]})
                rec["items"].append(r)
            rec["m_verdict"] = aggregate(m_verdicts)
            rec["p_verdict"] = aggregate(p_verdicts)
            results.append(rec)
            page.close()
        browser.close()
    (out / "raw_results.json").write_text(json.dumps(results, indent=1) + "\n")
    (out / "cases.json").write_text(json.dumps(cases, indent=1) + "\n")
    summarise(results)


def summarise(results):
    def block(rs, label):
        decidable = [r for r in rs if r["expected"] in ("passed", "failed")]
        agree = [r for r in decidable if r["m_verdict"] == r["expected"]]
        decided_by_model = [r for r in decidable if r["m_verdict"] in ("passed", "failed")]
        undecided = [r for r in decidable if r["m_verdict"] == "undecided"]
        notrep = [r for r in rs if r["m_verdict"] == "not-representable"]
        items = [i for r in decidable for i in r["items"] if i.get("s2")]
        s2 = [i for i in items if i["s2"]["agree"]]
        inap = [r for r in rs if r["expected"] == "inapplicable"]
        inap_ok = [r for r in inap if r["m_verdict"] == "inapplicable"]
        p_agree = [r for r in decidable if r["p_verdict"] == r["expected"]]
        print(f"\n== {label}: {len(rs)} test cases ({len(decidable)} passed/failed, {len(inap)} inapplicable)")
        print(f"S1 model verdict = expected, all passed/failed cases: {len(agree)}/{len(decidable)}"
              f" ({100*len(agree)/max(len(decidable),1):.1f}%)")
        a2 = [r for r in decided_by_model if r["m_verdict"] == r["expected"]]
        print(f"   ... among cases the model decided: {len(a2)}/{len(decided_by_model)}")
        print(f"S2 style colours match painted pixels (modelled items): {len(s2)}/{len(items)}"
              f" ({100*len(s2)/max(len(items),1):.1f}%)")
        print(f"S3 undecided because of bounds: {len(undecided)}/{len(decidable)}")
        print(f"Boundary: not representable: {len(notrep)}/{len(rs)} ({100*len(notrep)/max(len(rs),1):.1f}%)"
              f" {'> one third' if len(notrep) * 3 > len(rs) else '<= one third'}")
        print(f"Inapplicable cases recognised as inapplicable: {len(inap_ok)}/{len(inap)}")
        print(f"Reference: ACT pixel method verdict = expected: {len(p_agree)}/{len(decidable)}")
        for r in rs:
            if r["m_verdict"] != r["expected"]:
                print(f"   {r['rule']} {r['title']:<22} expected {r['expected']:<12} model {r['m_verdict']:<17} pixels {r['p_verdict']}")
    for rule in RULES:
        block([r for r in results if r["rule"] == rule], f"{rule} (SC {RULES[rule]['sc']})")
    block(results, "combined")
    reasons = Counter(f for r in results for i in r["items"] for f in i.get("flags", []) if i.get("status") == "not-representable")
    print("\nNot-representable reasons (items):", dict(reasons))


if __name__ == "__main__":
    main()
