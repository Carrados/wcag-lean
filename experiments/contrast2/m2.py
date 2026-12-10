#!/usr/bin/env python3
"""M2: a contrast model built from what the browser paints (Experiment 2).

Pre-registered in ../EXPERIMENT-2.md. Method and every interpretation choice:
NOTES.md.

  python3 -I m2.py --sc 1.4.3 page1.html page2.html --out results.json
  python3 -I m2.py --sc 1.4.6 pages/*.html --out results.json
  python3 -I m2.py --act [--act-dir /home/claude/act-src] [--out act_results.json]

Per file it reports a verdict: passed, failed, inapplicable, not-representable
or undecided, and the details for every text node and character.

In short:
  * Render each page twice in headless Chrome: as it is, and with every
    text's fill made transparent (layout unchanged, which is checked).
  * Background of a character: the pixels of the transparent render inside
    the character's bounding box (ACT: the box around its visible pixels,
    plus one pixel each side). Visible pixels are those that change between
    the two renders.
  * Foreground: the computed text colour, converted to sRGB as Chrome paints
    it, composited (with its alpha and any group opacity) over each
    background pixel.
  * Highest possible contrast (ACT): darkest foreground against brightest
    background, or brightest foreground against darkest background.
    Thresholds and large-scale text: ../contrast/model.py, reused unchanged.
  * Anything the model can't handle is flagged "not-representable".
"""
import argparse
import importlib.util
import io
import json
import math
import sys
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


model = _load("m2_model", HERE.parent / "contrast" / "model.py")   # unchanged Experiment 1 model
csscolor = _load("m2_csscolor", HERE / "csscolor.py")

RULES = {"afw4f7": "1.4.3", "09o5cg": "1.4.6"}
VIEWPORT = {"width": 1280, "height": 800}
ALARM_TOL = 4         # a glyph pixel further than this from the background-to-text-colour blend line is "off"
ALARM_SHARE = 0.05    # more than this share of glyph pixels off: flagged (an alarm only; never used for a verdict)
SWATCH_TOL = 1        # converted colour vs Chrome's painted swatch: larger differences are flagged
MAX_CANDIDATES = 64

# ------------------------------------------------------------------ in-page code
COLLECT_JS = r"""
() => {
  // ---- roles (ARIA 1.2): non-abstract roles inheriting from widget or group
  const WIDGET_OR_GROUP = new Set(['button','link','menuitem','menuitemcheckbox','menuitemradio','grid','treegrid',
    'combobox','listbox','menu','menubar','radiogroup','tree','tablist','checkbox','switch','option','treeitem','radio',
    'slider','spinbutton','textbox','searchbox','progressbar','scrollbar','gridcell','columnheader','rowheader',
    'separator','tab','group','row','toolbar']);
  const WIDGET = new Set([...WIDGET_OR_GROUP].filter(r => !['group','row','toolbar'].includes(r)));
  WIDGET.add('combobox'); WIDGET.add('listbox'); WIDGET.add('menu'); WIDGET.add('menubar'); WIDGET.add('radiogroup');
  WIDGET.add('tree'); WIDGET.add('treegrid'); WIDGET.add('tablist');
  const VALID_ROLES = new Set([...WIDGET_OR_GROUP, 'none','presentation','article','banner','blockquote','caption','cell',
    'code','complementary','contentinfo','definition','deletion','dialog','alertdialog','directory','document','emphasis',
    'feed','figure','form','generic','heading','img','insertion','list','listitem','log','main','marquee','math','meter',
    'navigation','note','paragraph','region','rowgroup','search','status','strong','subscript','superscript','table',
    'tabpanel','term','time','timer','tooltip','alert','application','paragraph','image','mark','comment','suggestion']);
  function parentFlat(n) {
    if (n.assignedSlot) return n.assignedSlot;
    if (n.parentNode instanceof ShadowRoot) return n.parentNode.host;
    return n.parentNode;
  }
  function ancestorsInclusive(el) { const out = []; let p = el; while (p && p.nodeType === 1) { out.push(p); p = parentFlat(p); } return out; }
  function shadowIncludingAncestorsInclusive(el) {
    const out = []; let p = el;
    while (p) { if (p.nodeType === 1) out.push(p); p = p.parentNode instanceof ShadowRoot ? p.parentNode.host : p.parentNode; }
    return out;
  }
  function explicitRole(el) {
    const r = (el.getAttribute && el.getAttribute('role')) || '';
    for (const t of r.trim().toLowerCase().split(/\s+/)) if (VALID_ROLES.has(t)) return t;
    return null;
  }
  function implicitRole(el) {
    if (!(el instanceof HTMLElement)) return null;
    const tag = el.tagName;
    if (tag === 'BUTTON') return 'button';
    if ((tag === 'A' || tag === 'AREA') && el.hasAttribute('href')) return 'link';
    if (tag === 'INPUT') {
      const t = (el.getAttribute('type') || 'text').toLowerCase();
      const list = el.hasAttribute('list');
      if (['button','submit','reset','image'].includes(t)) return 'button';
      if (t === 'checkbox') return 'checkbox';
      if (t === 'radio') return 'radio';
      if (t === 'range') return 'slider';
      if (t === 'number') return 'spinbutton';
      if (t === 'hidden') return null;
      if (t === 'search') return list ? 'combobox' : 'searchbox';
      if (['text','email','tel','url','password'].includes(t) || !['color','date','datetime-local','file','month','time','week'].includes(t))
        return list ? 'combobox' : 'textbox';
      return null;
    }
    if (tag === 'SELECT') return (el.multiple || el.size > 1) ? 'listbox' : 'combobox';
    if (tag === 'TEXTAREA') return 'textbox';
    if (tag === 'OPTION') return 'option';
    if (tag === 'FIELDSET' || tag === 'OPTGROUP' || tag === 'DETAILS') return 'group';
    if (tag === 'TR') return 'row';
    if (tag === 'PROGRESS') return 'progressbar';
    return null;
  }
  function isMarkedDecorative(el) {
    const r = explicitRole(el);
    if (r === 'none' || r === 'presentation') return true;
    return el.tagName === 'IMG' && el.getAttribute('alt') === '' && !r;
  }
  function semanticRole(el) {
    const r = explicitRole(el);
    if (r === 'none' || r === 'presentation') {
      // presentational roles conflict resolution, simplified: focusable or global ARIA -> implicit
      if (el.tabIndex >= 0 || el.hasAttribute('aria-label') || el.hasAttribute('aria-labelledby') || el.hasAttribute('aria-disabled'))
        return implicitRole(el);
      return null;
    }
    return r || implicitRole(el);
  }
  function isDisabled(el) {
    try { if (el.matches(':disabled')) return true; } catch (e) {}
    for (const a of shadowIncludingAncestorsInclusive(el)) if (a.getAttribute && a.getAttribute('aria-disabled') === 'true') return true;
    return false;
  }
  function isDisabledWidgetOrGroup(el) { const r = semanticRole(el); return r && WIDGET_OR_GROUP.has(r) && isDisabled(el); }
  function isDisabledWidget(el) { const r = semanticRole(el); return r && WIDGET.has(r) && isDisabled(el); }

  function allElements(root, acc) {
    for (const el of root.querySelectorAll('*')) { acc.push(el); if (el.shadowRoot) allElements(el.shadowRoot, acc); }
    return acc;
  }
  const els = allElements(document, []);
  // elements used in the accessible name of a disabled widget (aria-labelledby, else aria-label, else <label>)
  const nameEls = new Set();
  for (const el of els) {
    if (!isDisabledWidget(el)) continue;
    const ids = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean);
    const root = el.getRootNode();
    const refs = ids.map(id => (root.getElementById ? root.getElementById(id) : null) || document.getElementById(id)).filter(Boolean);
    if (refs.length) { refs.forEach(r => nameEls.add(r)); continue; }
    if ((el.getAttribute('aria-label') || '').trim()) continue;
    if (el.labels) for (const l of el.labels) nameEls.add(l);
  }

  // ---- flat tree walk
  const texts = [];
  (function walk(node) {
    if (node.nodeType === 3) { texts.push(node); return; }
    if (node.nodeType !== 1 && node.nodeType !== 9 && node.nodeType !== 11) return;
    let kids;
    if (node.nodeType === 1 && node.shadowRoot) kids = node.shadowRoot.childNodes;
    else if (node.nodeType === 1 && node.tagName === 'SLOT') { const a = node.assignedNodes(); kids = a.length ? a : node.childNodes; }
    else kids = node.childNodes;
    for (const k of kids) walk(k);
  })(document);

  const seg = new Intl.Segmenter(undefined, {granularity: 'grapheme'});
  const sx = scrollX, sy = scrollY;
  window.__m2 = {nodes: []};
  const items = [];
  const FORM_TEXT = new Set(['TEXTAREA','SELECT','OPTION','OPTGROUP','DATALIST']);
  for (const t of texts) {
    const parent = parentFlat(t);
    if (!parent || parent.nodeType !== 1) continue;
    if (!t.data.length) continue;
    if (['SCRIPT','STYLE','TITLE','HEAD','NOSCRIPT','TEMPLATE'].includes(parent.tagName)) continue;
    const item = {text: t.data.replace(/\s+/g, ' ').trim().slice(0, 120), parentTag: parent.tagName.toLowerCase(),
                  excluded: null, flagsJs: []};
    if (!(parent instanceof HTMLElement)) { if (t.data.trim()) { item.excluded = 'not the child of an HTML element'; items.push(item); } continue; }
    const anc = ancestorsInclusive(parent);
    if (anc.some(isDisabledWidgetOrGroup)) { item.excluded = 'disabled ancestor'; }
    else if (anc.some(a => nameEls.has(a))) { item.excluded = 'disabled label'; }
    // characters (grapheme clusters) and their layout rectangles, in document coordinates
    const chars = [];
    for (const g of seg.segment(t.data)) {
      const r = document.createRange(); r.setStart(t, g.index); r.setEnd(t, g.index + g.segment.length);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const q of r.getClientRects()) {
        if (q.width <= 0 || q.height <= 0) continue;
        x0 = Math.min(x0, q.left); y0 = Math.min(y0, q.top); x1 = Math.max(x1, q.right); y1 = Math.max(y1, q.bottom);
      }
      if (x1 > x0) chars.push({s: g.segment, i: g.index, ws: !g.segment.trim(), emoji: /\p{Extended_Pictographic}/u.test(g.segment),
                               box: [x0 + sx, y0 + sy, x1 + sx, y1 + sy]});
    }
    if (!chars.length) {
      // text drawn inside a form control has no boxes of its own; if the control is rendered, flag it
      const ctl = anc.find(a => FORM_TEXT.has(a.tagName));
      const ctlBox = ctl ? (ctl.tagName === 'OPTION' || ctl.tagName === 'OPTGROUP' ? (ctl.closest('select') || ctl) : ctl).getBoundingClientRect() : null;
      if (t.data.trim() && !item.excluded && ctlBox && ctlBox.width > 0 && ctlBox.height > 0 && getComputedStyle(ctl).visibility === 'visible') {
        item.formControlUnmeasured = ctl.tagName.toLowerCase(); items.push(item);
      } else if (t.data.trim() && !item.excluded) { item.excluded = 'no layout box (not rendered)'; items.push(item); }
      continue;
    }
    if (!t.data.trim() && !item.excluded) {
      // whitespace-only nodes: kept (an underline can make them visible), but not reported unless visible
      item.whitespace = true;
    }
    const cs = getComputedStyle(parent);
    item.id = window.__m2.nodes.length; window.__m2.nodes.push(t);
    item.chars = chars;
    item.color = cs.color; item.fill = cs.webkitTextFillColor; item.fontSize = parseFloat(cs.fontSize);
    item.fontWeight = parseInt(cs.fontWeight) || 400; item.textShadow = cs.textShadow;
    item.strokeWidth = cs.webkitTextStrokeWidth; item.decorationColor = cs.textDecorationColor;
    item.decorationLine = cs.textDecorationLine;
    // ::first-letter / ::first-line can repaint part of this text in other colours or sizes
    const lettersDiffer = (pe) => { const p = getComputedStyle(parent, pe);
      return p.color !== cs.color || p.webkitTextFillColor !== cs.webkitTextFillColor || p.fontSize !== cs.fontSize
             || p.fontWeight !== cs.fontWeight || p.textShadow !== cs.textShadow; };
    if (lettersDiffer('::first-letter')) item.flagsJs.push('::first-letter styling differs');
    if (lettersDiffer('::first-line')) item.flagsJs.push('::first-line styling differs');
    for (const a of anc.slice(1)) {
      const pfl = getComputedStyle(a, '::first-letter'), pfn = getComputedStyle(a, '::first-line'), s = getComputedStyle(a);
      if (pfl.color !== s.color || pfl.fontSize !== s.fontSize || pfl.textShadow !== s.textShadow) { item.flagsJs.push('ancestor ::first-letter styling differs'); break; }
      if (pfn.color !== s.color || pfn.fontSize !== s.fontSize || pfn.textShadow !== s.textShadow) { item.flagsJs.push('ancestor ::first-line styling differs'); break; }
    }
    // group effects on the text and its ancestors
    const opac = [];
    for (const a of anc) {
      const s = getComputedStyle(a);
      if (s.filter !== 'none') item.flagsJs.push('CSS filter on the text or an ancestor');
      if (s.mixBlendMode !== 'normal') item.flagsJs.push('mix-blend-mode on the text or an ancestor');
      if ((s.maskImage && s.maskImage !== 'none') || (s.webkitMaskImage && s.webkitMaskImage !== 'none')) item.flagsJs.push('mask on the text or an ancestor');
      const o = parseFloat(s.opacity);
      if (o < 1) opac.push(o);
      if (FORM_TEXT.has(a.tagName)) item.flagsJs.push('text drawn by a form control (' + a.tagName.toLowerCase() + ')');
      if ([s.backgroundClip, s.webkitBackgroundClip].some(v => v && v.includes('text'))) item.flagsJs.push('background-clip: text');
    }
    item.opacities = opac;
    // text inside a scroll container but outside its scrolled view could be scrolled into view: not in the screenshot
    for (const a of anc.slice(1)) {
      const st = getComputedStyle(a);
      if (a === document.documentElement || a === document.scrollingElement) continue;
      if (!['auto', 'scroll'].includes(st.overflowX) && !['auto', 'scroll'].includes(st.overflowY)) continue;
      const r = a.getBoundingClientRect();
      const cx0 = r.left + sx + a.clientLeft, cy0 = r.top + sy + a.clientTop, cx1 = cx0 + a.clientWidth, cy1 = cy0 + a.clientHeight;
      if (chars.some(c => c.box[0] < cx0 - 0.5 || c.box[1] < cy0 - 0.5 || c.box[2] > cx1 + 0.5 || c.box[3] > cy1 + 0.5)) {
        item.flagsJs.push('inside a scroll container, partly outside its scrolled view'); break; }
    }
    // positioned ::before/::after of an ancestor that paints and may be painted over the text
    const zOf = (st) => st.zIndex === 'auto' ? 0 : (parseInt(st.zIndex) || 0);
    const px = (v) => { const n = parseFloat(v); return isFinite(n) ? n : NaN; };
    const chBox = [Math.min(...chars.map(c => c.box[0])), Math.min(...chars.map(c => c.box[1])),
                   Math.max(...chars.map(c => c.box[2])), Math.max(...chars.map(c => c.box[3]))];
    for (let i = 0; i < anc.length; i++) {
      const A = anc[i];
      for (const pe of ['::before', '::after']) {
        const ps = getComputedStyle(A, pe);
        if (!ps.content || ps.content === 'none' || ps.content === 'normal' || ps.display === 'none' || ps.visibility !== 'visible') continue;
        const paints = !/rgba\(0, 0, 0, 0\)|transparent/.test(ps.backgroundColor) || ps.backgroundImage !== 'none' || ps.backdropFilter !== 'none';
        if (!paints || !['absolute', 'fixed'].includes(ps.position)) continue;
        const pz = zOf(ps);
        if (pz < 0) continue;
        const lifted = anc.slice(0, i).some(e => { const st = getComputedStyle(e); if (st.position === 'static') return false;
          const z = zOf(st); return pe === '::before' ? z >= pz : z > pz; });
        if (lifted) continue;
        // where is the pseudo-element? (containing block + offsets; if unknown, assume it overlaps)
        let cb = null;
        if (ps.position === 'fixed') cb = [sx, sy, sx + innerWidth, sy + innerHeight];
        else { let c = A; while (c && c.nodeType === 1 && getComputedStyle(c).position === 'static') c = parentFlat(c);
          const el = (c && c.nodeType === 1) ? c : document.documentElement; const r = el.getBoundingClientRect(); const st = getComputedStyle(el);
          cb = [r.left + sx + px(st.borderLeftWidth), r.top + sy + px(st.borderTopWidth), r.right + sx - px(st.borderRightWidth), r.bottom + sy - px(st.borderBottomWidth)]; }
        const w = px(ps.width) + px(ps.paddingLeft) + px(ps.paddingRight) + px(ps.borderLeftWidth) + px(ps.borderRightWidth);
        const h = px(ps.height) + px(ps.paddingTop) + px(ps.paddingBottom) + px(ps.borderTopWidth) + px(ps.borderBottomWidth);
        let x0 = cb[0] + px(ps.left) + px(ps.marginLeft), y0 = cb[1] + px(ps.top) + px(ps.marginTop);
        if (!isFinite(x0) && isFinite(px(ps.right))) x0 = cb[2] - px(ps.right) - w;
        if (!isFinite(y0) && isFinite(px(ps.bottom))) y0 = cb[3] - px(ps.bottom) - h;
        const known = [x0, y0, w, h].every(isFinite);
        const overlaps = !known || (x0 < chBox[2] && x0 + w > chBox[0] && y0 < chBox[3] && y0 + h > chBox[1]);
        if (overlaps) item.flagsJs.push('a positioned ' + pe + ' of ' + A.tagName.toLowerCase() + ' may be painted over the text');
      }
    }
    item.flagsJs = [...new Set(item.flagsJs)];
    // semantic report only (never used for a verdict)
    const named = anc.find(a => a.hasAttribute('aria-label') || a.hasAttribute('aria-labelledby'));
    item.inNamedElement = named ? {tag: named.tagName.toLowerCase(), label: named.getAttribute('aria-label')} : null;
    items.push(item);
  }

  // ---- content the model cannot look inside (possible images of text)
  const content = [];
  const docW = Math.max(document.documentElement.scrollWidth, innerWidth), docH = Math.max(document.documentElement.scrollHeight, innerHeight);
  function progHidden(el) { for (const a of ancestorsInclusive(el)) { if (a.getAttribute && a.getAttribute('aria-hidden') === 'true') return true; } return false; }
  for (const el of els) {
    const tag = el.tagName.toUpperCase();
    let kind = null;
    if (tag === 'IMG') kind = 'img';
    else if (tag === 'INPUT' && (el.getAttribute('type') || '').toLowerCase() === 'image') kind = 'input image';
    else if (['CANVAS','VIDEO','OBJECT','EMBED','IFRAME'].includes(tag)) kind = tag.toLowerCase();
    else if (tag === 'IMAGE' && el.namespaceURI === 'http://www.w3.org/2000/svg') kind = 'svg image';
    else if (tag === 'INPUT') {
      // input values, placeholders and button labels are drawn by the control, not text nodes
      const ty = (el.getAttribute('type') || 'text').toLowerCase();
      if (['hidden','checkbox','radio','range','color','file','image'].includes(ty)) continue;
      if (isDisabledWidget(el)) continue;
      const shows = ['submit','reset','button'].includes(ty) || el.value || el.placeholder || ['date','time','datetime-local','month','week','number'].includes(ty);
      if (shows) kind = 'form control text (input ' + ty + ')';
    }
    if (!kind) continue;
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    if (r.width < 1 || r.height < 1 || s.visibility !== 'visible' || parseFloat(s.opacity) === 0) continue;
    if (r.right + sx <= 0 || r.bottom + sy <= 0 || r.left + sx >= docW || r.top + sy >= docH) continue;
    if (isMarkedDecorative(el) || progHidden(el)) continue;
    content.push({kind, box: [r.left + sx, r.top + sy, r.right + sx, r.bottom + sy],
                  src: (el.currentSrc || el.getAttribute('src') || el.getAttribute('data') || '').slice(0, 200),
                  alt: el.getAttribute('alt'), loaded: tag === 'IMG' ? el.naturalWidth > 0 : null});
  }
  const svgText = els.filter(e => e.namespaceURI === 'http://www.w3.org/2000/svg' && e.tagName.toLowerCase() === 'text').length;
  const cssImages = els.filter(e => /url\(/.test(getComputedStyle(e).backgroundImage)).length;
  return {items, content, svgText, cssImages, colorScheme: getComputedStyle(document.documentElement).colorScheme};
}
"""

RECT_JS = r"""
() => window.__m2.nodes.map(t => {
  const seg = new Intl.Segmenter(undefined, {granularity: 'grapheme'}); const out = [];
  for (const g of seg.segment(t.data)) {
    const r = document.createRange(); r.setStart(t, g.index); r.setEnd(t, g.index + g.segment.length);
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const q of r.getClientRects()) { if (q.width <= 0 || q.height <= 0) continue;
      x0 = Math.min(x0, q.left); y0 = Math.min(y0, q.top); x1 = Math.max(x1, q.right); y1 = Math.max(y1, q.bottom); }
    if (x1 > x0) out.push([x0 + scrollX, y0 + scrollY, x1 + scrollX, y1 + scrollY]);
  }
  return out; })
"""

# Make every text's fill transparent without touching layout. A stylesheet is
# added to the document and to every shadow root. Only properties that paint
# the glyphs (and decorations drawn in the text colour) change. Transitions
# are switched off so nothing animates towards the new values.
TRANSPARENT_JS = r"""
() => {
  const css = `*, *::before, *::after, *::marker {
    -webkit-text-fill-color: transparent !important; text-shadow: none !important;
    -webkit-text-stroke-color: transparent !important; caret-color: transparent !important;
    transition: none !important; }`;
  // decorations: only where they are drawn in the text colour (they then change with 'color', so ACT counts them as foreground)
  const roots = [document];
  (function f(r) { for (const e of r.querySelectorAll('*')) if (e.shadowRoot) { roots.push(e.shadowRoot); f(e.shadowRoot); } })(document);
  const deco = [];
  for (const r of roots) for (const e of r.querySelectorAll('*')) {
    const s = getComputedStyle(e);
    if (s.textDecorationColor === s.color) deco.push(e);
    if (s.textEmphasisColor === s.color) deco.push(e);
  }
  for (const r of roots) {
    const sh = new CSSStyleSheet(); sh.replaceSync(css);
    r.adoptedStyleSheets = [...r.adoptedStyleSheets, sh];
  }
  for (const e of deco) { e.style.setProperty('text-decoration-color', 'transparent', 'important');
                          e.style.setProperty('text-emphasis-color', 'transparent', 'important'); }
  // which text parents did not become transparent (e.g. an inline !important fill)?
  return window.__m2.nodes.map(t => { const p = t.parentElement || (t.assignedSlot) || (t.parentNode && t.parentNode.host);
    if (!p) return true; const v = getComputedStyle(p).webkitTextFillColor;
    return /rgba\(0, 0, 0, 0\)|transparent/.test(v) || /\/ 0\)$/.test(v); });
}
"""

OPACITY_ONE_JS = r"""
() => {
  const roots = [document]; let n = 0;
  (function f(r) { for (const e of r.querySelectorAll('*')) if (e.shadowRoot) { roots.push(e.shadowRoot); f(e.shadowRoot); } })(document);
  for (const r of roots) for (const e of r.querySelectorAll('*')) {
    if (parseFloat(getComputedStyle(e).opacity) < 1) { e.style.setProperty('opacity', '0.99999', 'important'); n++; }
  }
  return n;
}
"""

# What is painted over the text? Hit-test the middle of sampled characters
# (pointer-events forced on, so overlays that ignore the mouse are found too)
# and report non-ancestor elements above the text that paint something.
OVERLAY_JS = r"""
(samples) => {
  const sh = new CSSStyleSheet(); sh.replaceSync('*, *::before, *::after { pointer-events: auto !important; }');
  const roots = [document];
  (function f(r) { for (const e of r.querySelectorAll('*')) if (e.shadowRoot) { roots.push(e.shadowRoot); f(e.shadowRoot); } })(document);
  for (const r of roots) r.adoptedStyleSheets = [...r.adoptedStyleSheets, sh];
  function parentFlat(n) { if (n.assignedSlot) return n.assignedSlot; if (n.parentNode instanceof ShadowRoot) return n.parentNode.host; return n.parentNode; }
  const GRAPHIC = new Set(['IMG','CANVAS','VIDEO','IFRAME','OBJECT','EMBED','SVG','INPUT','TEXTAREA','SELECT']);
  const out = {};
  const sx0 = scrollX, sy0 = scrollY;
  for (const [id, pts] of samples) {
    const t = window.__m2.nodes[id]; const parent = parentFlat(t);
    const anc = new Set(); for (let p = parent; p; p = parentFlat(p)) if (p.nodeType === 1) anc.add(p);
    const found = new Set();
    for (const [x, y] of pts) {
      window.scrollTo(Math.max(0, x - innerWidth / 2), Math.max(0, y - innerHeight / 2));
      const vx = x - scrollX, vy = y - scrollY;
      if (vx < 0 || vy < 0 || vx >= innerWidth || vy >= innerHeight) continue;
      // hit-test in the text's own tree, so shadow-tree elements are not retargeted
      const root = t.getRootNode && t.getRootNode().elementsFromPoint ? t.getRootNode() : document;
      const stack = root.elementsFromPoint(vx, vy);
      for (const e of stack) {
        if (anc.has(e)) break;       // reached the text's own element (or an ancestor): nothing else is above it
        const s = getComputedStyle(e);
        const bg = s.backgroundColor;
        const paints = !/rgba\(0, 0, 0, 0\)|transparent/.test(bg) || s.backgroundImage !== 'none' || GRAPHIC.has(e.tagName.toUpperCase())
                       || s.backdropFilter !== 'none' || s.filter !== 'none' || e.namespaceURI === 'http://www.w3.org/2000/svg';
        if (paints) found.add(e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' (' + bg + ')');
      }
    }
    if (found.size) out[id] = [...found];
  }
  window.scrollTo(sx0, sy0);
  for (const r of roots) r.adoptedStyleSheets = r.adoptedStyleSheets.filter(x => x !== sh);
  return out;
}
"""

SWATCH_JS = r"""
(cols) => {
  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;margin:0;padding:0;border:0;opacity:1;filter:none;mix-blend-mode:normal;transform:none';
  cols.forEach((c, i) => { const d = document.createElement('div');
    d.style.cssText = 'position:absolute;left:' + (i * 4) + 'px;top:0;width:4px;height:4px;background-color:color(from ' + c + ' srgb r g b / 1)';
    box.appendChild(d); });
  document.documentElement.appendChild(box);
}
"""


# ------------------------------------------------------------------ helpers
def shot(page):
    return np.asarray(Image.open(io.BytesIO(page.screenshot(full_page=True, animations="disabled", caret="hide")))
                      .convert("RGB")).astype(np.int16)


def settle(page):
    page.evaluate("() => document.fonts ? document.fonts.ready.then(() => true) : true")
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))")
    page.wait_for_timeout(100)


LO = np.array(model.LO, dtype=np.int64)
HI = np.array(model.HI, dtype=np.int64)
COEF = np.array(model.COEF, dtype=np.int64)


def lum_interval(cols):
    """Integer bounds on L*K (as model.lum_bounds, without the flare term) for an (n, 3) array."""
    lo = (LO[cols] * COEF).sum(axis=1)
    hi = (HI[cols] * COEF).sum(axis=1)
    return lo, hi


def extremes(cols):
    """Indices of colours that may be the darkest, and that may be the brightest."""
    lo, hi = lum_interval(cols)
    dark = np.nonzero(lo <= hi.min())[0]
    bright = np.nonzero(hi >= lo.max())[0]
    return dark[:MAX_CANDIDATES], bright[:MAX_CANDIDATES], len(dark) > MAX_CANDIDATES or len(bright) > MAX_CANDIDATES


def verdict_fn(sc):
    return model.verdict_143 if sc == "1.4.3" else model.verdict_146


def hpc_verdict(fg, bg, sc, font_px, bold):
    """ACT's highest possible contrast between two sets of colours, decided by model.py.

    fg, bg: (n, 3) int arrays of distinct colours. Pass if some extreme pair
    passes; fail if every extreme pair fails (every other pair has a lower
    ratio); otherwise undecided."""
    vf = verdict_fn(sc)
    fd, fb, capped1 = extremes(fg)
    bd, bb, capped2 = extremes(bg)
    pairs = [(fg[i], bg[j]) for i in fd for j in bb] + [(fg[i], bg[j]) for i in fb for j in bd]
    verdicts, best, best_pair = [], 0.0, None
    for f, b in pairs:
        f, b = tuple(int(x) for x in f), tuple(int(x) for x in b)
        v = vf(f, b, font_px, bold)
        verdicts.append(v)
        r = model.ratio_float(f, b)
        if r > best:
            best, best_pair = r, (f, b)
    if "pass" in verdicts:
        v = "pass"
    elif all(x == "fail" for x in verdicts) and not (capped1 or capped2):
        v = "fail"
    else:
        v = "undecided"
    return v, best, best_pair


def round_half_up(a):
    return np.floor(a + 0.5)


def semantic_note(item):
    txt = item.get("text", "")
    notes = []
    if txt and not any(unicodedata.category(ch)[0] in "LN" for ch in txt):
        notes.append("contains no letters or digits: may not express anything in human language")
    named = item.get("inNamedElement")
    if named and named.get("label") is not None and len(txt.strip()) <= 2:
        notes.append(f"short visible text inside an element named by aria-label {named['label']!r}: may be a symbol, not language")
    if any(0xE000 <= ord(ch) <= 0xF8FF for ch in txt):
        notes.append("private-use code points (icon font?)")
    return notes


# ------------------------------------------------------------------ one file
def run_file(ctx, path, sc):
    url = Path(path).resolve().as_uri()
    page = ctx.new_page()
    res = {"file": str(path), "url": url, "sc": sc, "texts": [], "page_flags": [], "notes": []}
    try:
        page.goto(url, wait_until="load")
        settle(page)
        info = page.evaluate(COLLECT_JS)
        settle(page)
        N = shot(page)
        ok_transparent = page.evaluate(TRANSPARENT_JS)
        settle(page)
        rects_after = page.evaluate(RECT_JS)
        T = shot(page)
        items = [it for it in info["items"]]
        need_opacity = any(it.get("opacities") for it in items if not it.get("excluded"))
        T1 = T
        if need_opacity:
            page.evaluate(OPACITY_ONE_JS)
            settle(page)
            T1 = shot(page)
        samples = []
        for it in items:
            if it.get("excluded") or not it.get("chars"):
                continue
            cs_ = [ch for ch in it["chars"] if not ch["ws"]]
            step = max(1, len(cs_) // 24)
            samples.append([it["id"], [[(ch["box"][0] + ch["box"][2]) / 2, (ch["box"][1] + ch["box"][3]) / 2] for ch in cs_[::step]]])
        overlays = page.evaluate(OVERLAY_JS, samples) if samples else {}
        # swatches for every non-legacy colour: does Chrome paint what csscolor predicts?
        nonlegacy = sorted({it["color"] for it in items if "color" in it and not it["color"].startswith("rgb")})
        swatch = {}
        if nonlegacy:
            page.evaluate("() => { for (const s of document.adoptedStyleSheets) s.replaceSync(''); }")
            page.evaluate(SWATCH_JS, nonlegacy)
            settle(page)
            S = np.asarray(Image.open(io.BytesIO(page.screenshot(clip={"x": 0, "y": 0, "width": max(4 * len(nonlegacy), 4), "height": 4})))
                           .convert("RGB")).astype(int)
            for i, c in enumerate(nonlegacy):
                swatch[c] = tuple(int(v) for v in S[2, 4 * i + 2])
    except Exception as e:  # never crash on a page
        page.close()
        res["verdict"] = "not-representable"
        res["reasons"] = [f"page could not be processed: {type(e).__name__}: {e}"]
        return res
    page.close()

    H = min(N.shape[0], T.shape[0], T1.shape[0])
    W = min(N.shape[1], T.shape[1], T1.shape[1])
    if N.shape[:2] != T.shape[:2] or T.shape[:2] != T1.shape[:2]:
        res["page_flags"].append("page size changed between renders")
    N, T, T1 = N[:H, :W], T[:H, :W], T1[:H, :W]
    diff = np.any(N != T, axis=2)

    res["notes"].append(f"color-scheme: {info.get('colorScheme')}")
    if info.get("svgText"):
        res["notes"].append(f"{info['svgText']} SVG text element(s): outside the rule's applicability (not the child of an HTML element)")
    if info.get("cssImages"):
        res["notes"].append(f"{info['cssImages']} element(s) with CSS background images: painted pixels used as background; any text inside those images is not assessed")

    targets = []     # (verdict) per test target
    for k, it in enumerate(items):
        rec = {"text": it["text"], "parent": it["parentTag"]}
        if it.get("excluded"):
            rec["applicable"] = False
            rec["reason"] = it["excluded"]
            res["texts"].append(rec)
            continue
        if it.get("formControlUnmeasured"):
            rec.update({"applicable": True, "visible": "unknown", "verdict": "not-representable",
                        "flags": [f"text drawn by a form control ({it['formControlUnmeasured']}): no boxes to measure"]})
            targets.append("not-representable")
            res["texts"].append(rec)
            continue
        idx = it["id"]
        flags = list(it.get("flagsJs", []))
        if str(idx) in overlays:
            flags.append("something is painted over the text: " + ", ".join(overlays[str(idx)][:3]))
        # ---- colours
        colour_err = None
        try:
            fr, fgc, fb, fa = csscolor.parse(it["color"])
            c = np.array([fr, fgc, fb])
            if csscolor.out_of_gamut(it["color"]):
                rec["note_gamut"] = "text colour outside sRGB: clipped, as Chrome paints it"
        except csscolor.ColourError as e:
            colour_err = str(e)
            flags.append(f"text colour not understood: {it['color']}")
            c, fa = np.array([0.0, 0.0, 0.0]), 1.0
        try:
            fill = csscolor.parse(it["fill"])
            if colour_err is None and any(abs(a - b) > 1e-6 for a, b in zip(fill, (*c, fa))):
                flags.append("-webkit-text-fill-color differs from color")
        except csscolor.ColourError:
            flags.append(f"text fill colour not understood: {it['fill']}")
        if it.get("textShadow", "none") != "none":
            flags.append("text-shadow")
        if it.get("strokeWidth") not in (None, "0px"):
            flags.append("text stroke")
        ops = it.get("opacities") or []
        if len(ops) > 1:
            flags.append("nested group opacity")
        if not ok_transparent[idx]:
            flags.append("could not make the text transparent")
        before = [ch["box"] for ch in it["chars"]]
        after = rects_after[idx] if idx < len(rects_after) else []
        if len(before) != len(after) or any(max(abs(a - b) for a, b in zip(p, q)) > 0.01 for p, q in zip(before, after)):
            flags.append("layout changed when the text was made transparent")
        alpha = fa * (ops[0] if len(ops) == 1 else (math.prod(ops) if ops else 1.0))
        font_px, bold = it["fontSize"], it["fontWeight"] >= 700
        large = model.is_large_scale(font_px, bold)
        rec.update({"applicable": True, "color": it["color"], "fg_srgb": [round(float(x), 3) for x in c], "fg_alpha": fa,
                    "group_opacity": ops, "font_px": font_px, "font_weight": it["fontWeight"], "large_scale": large,
                    "threshold": ("3:1" if large else "4.5:1") if sc == "1.4.3" else ("4.5:1" if large else "7:1")})
        c_alt = None
        if it["color"] in swatch:
            pred = tuple(int(math.floor(v + 0.5)) for v in c)
            if pred != swatch[it["color"]]:
                c_alt = np.array(swatch[it["color"]], dtype=float)   # Chrome's own rounding of the same colour
            rec["swatch"] = {"painted": swatch[it["color"]], "predicted": pred}
            if max(abs(a - b) for a, b in zip(pred, swatch[it["color"]])) > SWATCH_TOL:
                flags.append("colour conversion disagrees with Chrome's painted swatch")
        # ---- characters
        chars_out, ink_all = [], []
        for ch, (x0, y0, x1, y1) in zip(it["chars"], before):
            if ch["ws"]:
                ra, rb, ca, cb = math.ceil(y0), math.floor(y1), math.ceil(x0), math.floor(x1)
            else:
                ra, rb, ca, cb = math.floor(y0) - 3, math.ceil(y1) + 3, math.floor(x0) - 1, math.ceil(x1) + 1
            ra, ca = max(ra, 0), max(ca, 0)
            rb, cb = min(rb, H), min(cb, W)
            if rb <= ra or cb <= ca:
                continue
            ys, xs = np.nonzero(diff[ra:rb, ca:cb])
            if len(xs) == 0:
                if ch.get("emoji"):
                    # a colour emoji is a picture: its pixels don't change with the fill, so this test can't see it
                    flags.append("colour emoji glyph not painted in the text colour (an image inside the text)")
                continue                    # not visible: making it transparent changes no pixel
            # ACT bounding box: smallest rectangle around the visible pixels, plus one pixel each side
            ya, yb = max(ra + ys.min() - 1, 0), min(ra + ys.max() + 2, H)
            xa, xb = max(ca + xs.min() - 1, 0), min(ca + xs.max() + 2, W)
            P = T[ya:yb, xa:xb].reshape(-1, 3).astype(float)        # background as painted
            P1 = T1[ya:yb, xa:xb].reshape(-1, 3).astype(float)      # same, with group opacity at 1
            F = np.clip(round_half_up(P + alpha * (c - P1)), 0, 255)  # text colour composited over each pixel
            # consistency check on the glyph pixels inside the character's own layout box: each painted
            # pixel should be a blend of the background and the composited text colour (anti-aliasing)
            ia, ib, ja, jb = max(math.ceil(y0), 0), min(math.floor(y1), H), max(math.ceil(x0), 0), min(math.floor(x1), W)
            if ib > ia and jb > ja:
                m = diff[ia:ib, ja:jb]
                if m.any():
                    tt = T[ia:ib, ja:jb][m].astype(float)
                    ff = np.clip(round_half_up(tt + alpha * (c - T1[ia:ib, ja:jb][m])), 0, 255)
                    ink_all.append((N[ia:ib, ja:jb][m].astype(float), tt, ff))
            bg_u = np.unique(P.astype(np.int64), axis=0)
            fg_u = np.unique(F.astype(np.int64), axis=0)
            v, best, pair = hpc_verdict(fg_u, bg_u, sc, font_px, bold)
            if c_alt is not None and v != "undecided":
                # the conversion and Chrome's swatch differ by a level: if that changes the verdict, it's undecided
                F2 = np.clip(round_half_up(P + alpha * (c_alt - P1)), 0, 255)
                v2, _, _ = hpc_verdict(np.unique(F2.astype(np.int64), axis=0), bg_u, sc, font_px, bold)
                if v2 != v:
                    v = "undecided"
            chars_out.append({"ch": ch["s"], "box": [int(xa), int(ya), int(xb), int(yb)], "hpc": round(best, 3),
                              "pair": pair, "n_bg_colours": int(len(bg_u)), "verdict": v})
        flags = list(dict.fromkeys(flags))
        unreliable = [f for f in flags if f.startswith(("background-clip", "-webkit-text-fill-color", "text stroke", "colour emoji", "inside a scroll container",
                                                          "could not make", "text fill colour", "text colour not understood"))]
        if not chars_out and unreliable:
            # making the fill transparent can't show whether this text is visible: its glyphs aren't painted by the fill
            rec.update({"applicable": True, "visible": "unknown", "verdict": "not-representable", "flags": sorted(set(flags))})
            targets.append("not-representable")
            res["texts"].append(rec)
            continue
        if not chars_out:
            rec["visible"] = False
            rec["reason"] = "not visible: making it transparent changes no pixel"
            if it.get("whitespace"):
                continue
            res["texts"].append(rec)
            continue
        rec["visible"] = True
        # alarm: painted glyph pixels that are not a blend of background and text colour
        if colour_err is None and ink_all:
            n_ = np.concatenate([a for a, _, _ in ink_all]); t_ = np.concatenate([b for _, b, _ in ink_all])
            f_ = np.concatenate([c_ for _, _, c_ in ink_all])
            d = f_ - t_
            den = (d * d).sum(axis=1)
            k_ = np.where(den > 0, ((n_ - t_) * d).sum(axis=1) / np.where(den > 0, den, 1), 0.0).clip(0, 1)
            resid = np.abs(n_ - (t_ + k_[:, None] * d)).max(axis=1)
            off = float((resid > ALARM_TOL).mean())
            rec["glyph_pixels_off_blend"] = round(off, 4)
            if off > ALARM_SHARE:
                flags.append(f"painted glyph pixels are not blends of the text colour and the background ({100 * off:.0f}% off)")
        flags = sorted(set(flags))
        rec["flags"] = flags
        rec["semantic"] = semantic_note(it)
        if flags:
            rec["verdict"] = "not-representable"
            targets += ["not-representable"] * len(chars_out)
        else:
            vs = [c_["verdict"] for c_ in chars_out]
            rec["verdict"] = "fail" if "fail" in vs else ("undecided" if "undecided" in vs else "pass")
            targets += vs
        worst = min(chars_out, key=lambda c_: c_["hpc"])
        rec["worst_char"] = {k_: worst[k_] for k_ in ("ch", "hpc", "pair", "verdict")}
        rec["chars"] = chars_out
        res["texts"].append(rec)

    # ---- aggregate as the ACT rule does: one outcome per test target (visible character)
    if "fail" in targets:
        verdict = "failed"
    elif "not-representable" in targets:
        verdict = "not-representable"
    elif "undecided" in targets:
        verdict = "undecided"
    elif targets:
        verdict = "passed"
    else:
        verdict = "inapplicable"
    reasons = sorted({f for t in res["texts"] for f in t.get("flags", [])})
    content = info.get("content") or []
    if content:
        res["page_flags"].append(f"{len(content)} visible image/embedded element(s) not marked decorative: any text inside them is not assessed")
        res["content"] = content
        if verdict != "failed":
            verdict = "not-representable"
            reasons.append("possible images of text (img, canvas, video, iframe, object, embed, input image or svg image)")
    if res["page_flags"] and verdict not in ("failed", "not-representable") and "page size changed between renders" in res["page_flags"]:
        verdict = "not-representable"
        reasons.append("page size changed between renders")
    res["verdict"] = verdict
    res["reasons"] = reasons
    res["semantic_condition"] = sorted({n for t in res["texts"] for n in t.get("semantic", [])})
    res["n_targets"] = len(targets)
    return res


def browser_context(pw, act_assets=None):
    browser = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=1)
    if act_assets is not None:
        base = Path(act_assets)

        def handler(route):
            rel = route.request.url.split("/WAI/content-assets/wcag-act-rules/", 1)[1].split("?")[0]
            p = base / rel
            if p.is_file():
                route.fulfill(path=str(p))
            else:
                route.abort()
        # the test cases use site-absolute paths; on file:// they are served from the ACT checkout
        ctx.route("file:///WAI/content-assets/wcag-act-rules/**", handler)
    return browser, ctx


def run_files(files, sc, out):
    results = []
    with sync_playwright() as pw:
        browser, ctx = browser_context(pw)
        for f in files:
            results.append(run_file(ctx, f, sc))
            print(f"{results[-1]['verdict']:<18} {f}", file=sys.stderr)
        browser.close()
    Path(out).write_text(json.dumps({"model": "M2", "sc": sc, "results": results}, indent=1, ensure_ascii=False) + "\n")


def run_act(act_dir, out):
    assets = Path(act_dir) / "content-assets" / "wcag-act-rules"
    tcs = [t for t in json.load(open(assets / "testcases.json"))["testcases"] if t["ruleId"] in RULES]
    results = []
    with sync_playwright() as pw:
        browser, ctx = browser_context(pw, assets)
        for t in tcs:
            sc = RULES[t["ruleId"]]
            r = run_file(ctx, assets / t["relativePath"], sc)
            r.update({"rule": t["ruleId"], "id": t["testcaseId"], "title": t["testcaseTitle"],
                      "approved": bool(t.get("approved")), "expected": t["expected"]})
            r["file"] = t["relativePath"]
            r.pop("url", None)
            results.append(r)
            print(f"{t['ruleId']} {t['testcaseTitle']:<24} {'' if t.get('approved') else '(proposed)':<11}"
                  f" expected {t['expected']:<13} M2 {r['verdict']}", file=sys.stderr)
        browser.close()
    summary = summarise(results)
    Path(out).write_text(json.dumps({"model": "M2", "summary": summary, "results": results}, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=1), file=sys.stderr)


# Test cases that turn on the semantic condition ("does not express anything
# in human language"), identified from W3C's own descriptions of the test
# cases (the rule pages), not from M2's output. Used only to report S1 a
# second way. Keys: (rule, testcase id).
SEMANTIC_CASES = {
    ("afw4f7", "2845a8409b1c07caa856d1bfbf42ed244b0de9c2"),   # Passed Example 7: "----=====++++..." string
    ("09o5cg", "2845a8409b1c07caa856d1bfbf42ed244b0de9c2"),   # Passed Example 6: the same page
    ("afw4f7", "eb4bfbbeba4e803fef10ebad17427f32e306ae82"),   # Passed Example 7 (proposed): "X" close button
    ("09o5cg", "5cd71d7ee71bddaed9ff5fbd349ce0809141e425"),   # Passed Example 6 (proposed): "X" close button
}


def summarise(results):
    def is_semantic(r):
        return (r["rule"], r["id"]) in SEMANTIC_CASES
    pf = [r for r in results if r["expected"] in ("passed", "failed")]
    ok = [r for r in pf if r["verdict"] == r["expected"]]
    flagged = [r for r in pf if r["verdict"] == "not-representable"]
    sem = [r for r in pf if is_semantic(r)]
    pf_ns = [r for r in pf if not is_semantic(r)]
    ok_ns = [r for r in pf_ns if r["verdict"] == r["expected"]]
    wrong_unflagged = [r for r in results if r["verdict"] != r["expected"] and r["verdict"] != "not-representable"]
    wrong_unflagged_pf = [r for r in pf if r["verdict"] != r["expected"] and r["verdict"] != "not-representable"]
    allok = [r for r in results if r["verdict"] == r["expected"]]
    return {
        "cases": len(results), "passed_or_failed": len(pf),
        "S1_semantic_counted_wrong": f"{len(ok)}/{len(pf)} ({100 * len(ok) / len(pf):.1f}%)",
        "S1_semantic_excluded": f"{len(ok_ns)}/{len(pf_ns)} ({100 * len(ok_ns) / len(pf_ns):.1f}%)",
        "semantic_cases": [f"{r['rule']} {r['title']}{'' if r['approved'] else ' (proposed)'}" for r in sem],
        "flagged_not_representable_of_passed_failed": f"{len(flagged)}/{len(pf)} ({100 * len(flagged) / len(pf):.1f}%)",
        "F_wrong_unflagged_passed_failed": len(wrong_unflagged_pf),
        "F_wrong_unflagged_all_69": len(wrong_unflagged),
        "agreement_all_cases": f"{len(allok)}/{len(results)}",
        "disagreements": [f"{r['rule']} {r['title']}{'' if r['approved'] else ' (proposed)'}: expected {r['expected']}, M2 {r['verdict']}"
                          + (f" [{'; '.join(r['reasons'])}]" if r.get("reasons") else "") for r in results if r["verdict"] != r["expected"]],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sc", choices=["1.4.3", "1.4.6"], help="success criterion: 1.4.3 (rule afw4f7) or 1.4.6 (rule 09o5cg)")
    ap.add_argument("files", nargs="*", help="HTML files, loaded as file:// URIs")
    ap.add_argument("--out", help="output JSON (default results.json, or act_results.json with --act)")
    ap.add_argument("--act", action="store_true", help="run every W3C ACT test case for afw4f7 and 09o5cg")
    ap.add_argument("--act-dir", default="/home/claude/act-src", help="checkout of w3c/wcag-act-rules")
    a = ap.parse_args()
    if a.act:
        run_act(a.act_dir, a.out or str(HERE / "act_results.json"))
    else:
        if not a.sc or not a.files:
            ap.error("--sc and at least one file are required (or use --act)")
        run_files(a.files, a.sc, a.out or "results.json")


if __name__ == "__main__":
    main()
