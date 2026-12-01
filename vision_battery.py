#!/usr/bin/env python3
"""Vision battery for beehive-nutrition-baxter render sweep (new-site first sign-off).
OpenRouter google/gemini-2.5-flash, threaded (GPU-cooperation: local vision router untouched).
Lineage: jalisgo battery per websites-build references/visual-verify.md."""
import base64, json, os, sys, urllib.request, concurrent.futures as cf

SHOTDIR = "/Users/rleon/.hermes/profiles/websites/cache/scratch/beehive-shots"
OUT = "/Users/rleon/.hermes/projects/websites/sites/beehive-nutrition-baxter/evidence/vision-results.json"

def key():
    for l in open(os.path.expanduser("~/.hermes/.env")):
        if l.strip().startswith("OPENROUTER_API_KEY"):
            return l.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("no OPENROUTER_API_KEY")

Q = ("This is a full-page {tag} screenshot (width {w}px) of Beehive Nutrition, a nutrition cafe "
     "website (honey/espresso serif identity). List every visual or layout defect: misaligned "
     "columns/grids, text overflowing or clipped, uneven margins/spacing, overlapping elements, "
     "stretched or cropped images, broken nav/footer, inconsistent widths, unreadable contrast, "
     "anything visually off. Name the section and what exactly is wrong. Do NOT flag: faint "
     "honeycomb/decor pattern behind text, blank Google-map tiles inside the contact-page iframe, "
     "ordinary footer line-wrapping, dashed-border end-dash asymmetry, 1-2px alignment nits, or "
     "text sitting ON TOP of a faint decor element. If the contact-page map area shows only an "
     "empty box, reply VERDICT: MAP-BLANK. Otherwise end with VERDICT: CLEAN or VERDICT: DEFECTS "
     "followed by the numbered defect list.")

def shot_prompt(path):
    tag = "mobile" if path.endswith("mobile.png") else "desktop"
    w = 390 if tag == "mobile" else 1280
    return Q.format(tag=tag, w=w)

def one(path):
    data = base64.b64encode(open(path, "rb").read()).decode()
    body = {
        "model": "google/gemini-2.5-flash",
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": shot_prompt(path)},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{data}"}}]}],
        "max_tokens": 700,
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    err = "no attempts ran"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                j = json.loads(r.read())
            txt = j["choices"][0]["message"]["content"]
            v = "DEFECTS"
            for probe in ("VERDICT: CLEAN", "VERDICT: MAP-BLANK", "VERDICT: DEFECTS"):
                if probe in txt:
                    v = probe.split(": ")[1]; break
            return {"shot": os.path.basename(path), "verdict": v, "text": txt.strip()[:1200]}
        except Exception as e:
            err = str(e)[:160]
            import time; time.sleep(4 * (attempt + 1))
    return {"shot": os.path.basename(path), "verdict": "ERROR", "text": err}

KEY = key()
shots = sorted(os.path.join(SHOTDIR, f) for f in os.listdir(SHOTDIR) if f.endswith(".png"))
with cf.ThreadPoolExecutor(max_workers=5) as ex:
    results = list(ex.map(one, shots))
json.dump(results, open(OUT, "w"), indent=1)
for r in results:
    print(r["verdict"], r["shot"])
bad = [r for r in results if r["verdict"] not in ("CLEAN", "MAP-BLANK")]
print("BATTERY:", "PASS" if not bad else f"{len(bad)} to adjudicate", "|",
      sum(r["verdict"] == "CLEAN" for r in results), "clean,",
      sum(r["verdict"] == "MAP-BLANK" for r in results), "map-blank")
