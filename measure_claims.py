#!/usr/bin/env python3
"""measure_claims.py — live-DOM adjudication of the 14 vision-sheet claims.
Playwright + real Chrome; measures nav geometry, wraps, borders, gaps, timeline
overflow, map containers, footer right edges. JSON-lines output; verdict math in Python.
"""
import json, sys
from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ORIGIN = "https://beehive-nutrition-baxter-demo.up.railway.app"
PAGES = ["/", "/menu", "/loaded-teas", "/beauty-teas", "/protein-shakes",
         "/the-story", "/contact", "/privacy", "/thanks", "/nonexistent-xyz"]

PROBE = r"""() => {
  var out = {};
  var d = document;
  function rect(e){ if(!e) return null; var r = e.getBoundingClientRect();
    return {l:Math.round(r.left),r:Math.round(r.right),t:Math.round(r.top),
            b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; }
  out.innerW = window.innerWidth;
  out.clientW = d.documentElement.clientWidth;
  // --- nav ---
  var nav = d.querySelector('nav.main');
  var items = nav ? nav.querySelectorAll('a, button') : [];
  var navItems = []; var navOverlap = 0;
  var arr = [];
  for (var i=0;i<items.length;i++) arr.push(items[i]);
  for (var i=0;i<arr.length;i++){
    var e = arr[i]; var cs = getComputedStyle(e); var r = rect(e);
    r.txt = (e.textContent||'').trim().replace(/\s+/g,' ').slice(0,28);
    r.cy = Math.round((r.t + r.b)/2);
    navItems.push(r);
  }
  for (var i=0;i<navItems.length;i++) for (var j=i+1;j<navItems.length;j++){
    var a=navItems[i], b=navItems[j];
    if (a.l < b.r-1 && b.l < a.r-1 && a.t < b.b-1 && b.t < a.b-1) navOverlap++;
  }
  var navWrap = nav ? getComputedStyle(nav).flexWrap : '';
  var navBox = rect(nav);
  out.nav = {items: navItems, overlap_pairs: navOverlap, flex_wrap: navWrap,
             box: navBox, scrollW: nav ? nav.scrollWidth : 0, clientW: nav ? nav.clientWidth : 0};
  // nav rows: group by top band
  var tops = {}; for (var i=0;i<navItems.length;i++){ var k = Math.round(navItems[i].t/8); if(!tops[k]) tops[k]=[]; tops[k].push(i); }
  out.nav.row_count = Object.keys(tops).length;
  // --- lead paragraph alignment + justify check ---
  var leads = d.querySelectorAll('p.lead, p.section-lead, .btxt p');
  var la = [];
  for (var i=0;i<leads.length;i++){ var cs2=getComputedStyle(leads[i]);
    la.push({align: cs2.textAlign, maxW: cs2.maxWidth, text: (leads[i].textContent||'').trim().slice(0,40)}); }
  out.leads = la;
  // --- story grid / timeline ---
  var sg = d.querySelector('.story-grid');
  if (sg) {
    var cs3 = getComputedStyle(sg); var r3 = rect(sg);
    var kids = sg.children; var last = kids.length ? rect(kids[kids.length-1]) : null;
    out.story_grid = {overflow_y: cs3.overflowY, clientH: sg.clientHeight, scrollH: sg.scrollHeight,
                      rect: r3, kids: kids.length, last_bottom: last ? last.b : null,
                      last_clipped: last ? (last.b > r3.b + 1 && cs3.overflowY !== 'visible') : null};
  }
  // --- menu rows divider widths ---
  var rows = d.querySelectorAll('.menurow');
  var rw = []; for (var i=0;i<rows.length;i++){ var rr = rect(rows[i]);
    rw.push({w: rr.w, l: rr.l, borderTop: getComputedStyle(rows[i]).borderTopWidth + ' ' + getComputedStyle(rows[i]).borderTopStyle}); }
  if (rw.length) out.menu_rows = rw;
  // --- footer right edge ---
  var foot = d.querySelector('.footbar') || d.querySelector('.foot');
  var maxR = 0;
  if (foot) { var tw = d.createTreeWalker(foot, NodeFilter.SHOW_TEXT); var n;
    var frects = foot.querySelectorAll('*'); var fr = [];
    for (var i=0;i<frects.length;i++){ var rr2 = rect(frects[i]); if (rr2.w > 0 && rr2.h > 0) fr.push(rr2.r); }
    if (fr.length) maxR = Math.max.apply(null, fr); }
  out.foot_right_max = maxR;
  // --- buttons on page: nav CTA vs .btn/.btn.ghost heights+border ---
  var btns = [];
  var allb = d.querySelectorAll('a.btn, a.bcta, .btn.ghost, a.btn.ghost');
  var seen = {};
  for (var i=0;i<allb.length;i++){
    var e2 = allb[i]; var cls = e2.className; if (seen[cls + ':' + (e2.textContent||'').trim().slice(0,12)]) continue;
    seen[cls + ':' + (e2.textContent||'').trim().slice(0,12)] = 1;
    var cs4 = getComputedStyle(e2); var r4 = rect(e2);
    btns.push({cls: cls, txt: (e2.textContent||'').trim().slice(0,20), h: r4.h,
               padT: cs4.paddingTop, padB: cs4.paddingBottom,
               border: cs4.borderTopWidth + ' ' + cs4.borderTopStyle});
  }
  out.buttons = btns;
  // --- brand subline clipping ---
  var bs = d.querySelector('.bsub');
  if (bs) { var cs5 = getComputedStyle(bs);
    out.brand_sub = {rect: rect(bs), lineHeight: cs5.lineHeight, scrollH: bs.scrollHeight, clientH: bs.clientHeight,
                     overflow: cs5.overflow, parentOverflow: getComputedStyle(bs.parentElement).overflow}; }
  // --- main block gap rhythm ---
  var main = d.querySelector('main') || d.querySelector('.main');
  var gaps = [];
  if (main) { var mk = main.querySelectorAll(':scope > section, :scope > .wrap, :scope > .pad');
    var blocks = []; for (var i=0;i<mk.length;i++){ blocks.push(rect(mk[i])); }
    for (var i=1;i<blocks.length;i++) gaps.push(blocks[i].t - blocks[i-1].b); }
  out.main_gaps = gaps;
  var upd = null; var ps = d.querySelectorAll('p, .softnote, .factline');
  for (var i=0;i<ps.length;i++){ if ((ps[i].textContent||'').indexOf('Updated') >= 0) { upd = rect(ps[i]); break; } }
  out.updated_rect = upd;
  // --- map frame container ---
  var mf = d.querySelector('.mapframe');
  if (mf) { var r5 = rect(mf); var ifr = mf.querySelector('iframe');
    out.mapframe = {rect: r5, iframe_rect: rect(ifr), title: ifr ? (ifr.getAttribute('title')||'') : null,
                    loading: ifr ? ifr.getAttribute('loading') : null}; }
  // --- 404 alignment ---
  var h1 = d.querySelector('h1');
  if (h1) { var cs6 = getComputedStyle(h1); var p2 = h1.closest('section') || h1.parentElement;
    out.h1 = {align: cs6.textAlign, rect: rect(h1), parent_rect: rect(p2), parent_align: getComputedStyle(p2).textAlign}; }
  return out;
}"""

def main():
    fails = []
    for path in PAGES:
        for vp, w, h in (("desktop", 1280, 900), ("mobile", 390, 844)):
            with sync_playwright() as p:
                b = p.chromium.launch(executable_path=CHROME, headless=True)
                pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                pg.goto(ORIGIN + path, wait_until="networkidle", timeout=45000)
                pg.wait_for_timeout(800)
                data = pg.evaluate(PROBE)
                b.close()
            data.update({"page": path, "vp": vp})
            print(json.dumps(data))
    return 0

if __name__ == "__main__":
    sys.exit(main())
