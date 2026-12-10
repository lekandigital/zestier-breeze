#!/usr/bin/env python3
"""Build the blind review page and scoring sheet.

    python3 -I harness/build_review.py

Reads results/ws-*/attempt-*/capture/ and writes:
  review/index.html          review + scoring sheet (light and dark themes)
  review/media/<X>/<k>/...   copies of the renders under blind names
  results/BLIND-KEY.md       which entry is which model (kept out of review/)
The blind letters are drawn once (results/blind-key.json) and reused.
"""
import json
import secrets
import shutil
from datetime import datetime, timezone
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent
RESULTS = ROOT / "results"
REVIEW = ROOT / "review"
MEDIA = REVIEW / "media"
KEY_JSON = RESULTS / "blind-key.json"
KEY_MD = RESULTS / "BLIND-KEY.md"

ENTRANTS = {
    "ws-1": "GPT-6.2 Sol, reasoning ultra (Codex CLI 0.172.0)",
    "ws-2": "Gemini 4 Hydrogen, XHigh, standing in for Carbon High (Antigravity CLI 1.5.26)",
    "ws-3": "Claude Opus 5.5, effort max (Claude Code 2.1.336 subagent; owner switched from Fable 5.2)",
}
IMAGES = [
    "full.png", "full-pill.png", "full-pill-fixed.png",
    "checker.png", "checker-pill.png", "checker-pill-fixed.png",
    "nowebgl.png", "nowebgl-pill.png", "nowebgl-checker.png", "nowebgl-checker-pill.png",
    "param-css.png", "param-css-pill.png",
    "keyboard-focus-pill.png", "keyboard-typed-pill.png", "keyboard-typed.png",
    "resize-1180x820.png", "resize-1920x1080.png", "resize-back.png", "fresh-1280x800.png",
]


def blind_key():
    if KEY_JSON.exists():
        return json.loads(KEY_JSON.read_text())
    letters = ["A", "B", "C"]
    order = list(ENTRANTS)
    rng = secrets.SystemRandom()
    rng.shuffle(order)
    key = {ws: letters[i] for i, ws in enumerate(order)}
    KEY_JSON.write_text(json.dumps(key, indent=2) + "\n")
    lines = ["# Blind key (open only after scoring is exported)", ""]
    for ws, letter in sorted(key.items(), key=lambda kv: kv[1]):
        lines.append(f"- **Entry {letter}** = `{ws}` = {ENTRANTS[ws]}")
    KEY_MD.write_text("\n".join(lines) + "\n")
    return key


def facts(cap):
    m = json.loads((cap / "metrics.json").read_text())
    c = json.loads((cap / "crops.json").read_text()) if (cap / "crops.json").exists() else {}
    sc = m["scenarios"]
    errors = sum(len(s.get("pageErrors", [])) + sum(1 for x in s.get("console", []) if x.startswith("error")) for s in sc.values())
    blocked = sorted({u for s in sc.values() for u in s.get("blocked", [])})
    full_info = (sc.get("full") or {}).get("info") or {}
    nogl = sc.get("nowebgl") or {}
    k = sc.get("keyboard") or {}
    rr = c.get("resize_roundtrip") or {}
    return {
        "webglInUse": any(x.endswith(":ok") for x in full_info.get("webglContexts", [])),
        "pillHook": bool(full_info.get("pill")),
        "pillField": full_info.get("pillField"),
        "benchReady": bool((sc.get("full") or {}).get("ready")),
        "loadMs": (sc.get("full") or {}).get("loadMs"),
        "errors": errors,
        "errorSamples": [x for s in sc.values() for x in (s.get("pageErrors", []) + [y for y in s.get("console", []) if y.startswith("error")])][:6],
        "blocked": blocked[:6],
        "fallbackRenders": bool(((nogl.get("info") or {}).get("pill"))) and not nogl.get("pageErrors"),
        "tabsToSearch": k.get("tabsToSearch"),
        "typedOk": k.get("typedValue") == "aero glass",
        "enter": k.get("urlAfterEnter"),
        "resizeChangedPct": rr.get("pct_pixels_over_8"),
        "rmsePill": (c.get("rmse_vs_reference_pill") or {}).get("full-pill"),
        "rmsePillFixed": (c.get("rmse_vs_reference_pill") or {}).get("full-pill-fixed"),
        "rmseFull": c.get("rmse_full_vs_reference_full"),
        "chromium": m.get("chromium"),
        "gpu": m.get("gpu"),
    }


def main():
    key = blind_key()
    if MEDIA.exists():
        shutil.rmtree(MEDIA)
    (MEDIA / "reference").mkdir(parents=True)
    shutil.copy2(ROOT / "starter/reference/reference-pill.png", MEDIA / "reference/reference-pill.png")
    shutil.copy2(ROOT / "starter/reference/reference-full.png", MEDIA / "reference/reference-full.png")
    entries = []
    for ws, letter in sorted(key.items(), key=lambda kv: kv[1]):
        attempts = {}
        for k in (1, 2):
            cap = RESULTS / ws / f"attempt-{k}" / "capture"
            if not (cap / "metrics.json").exists():
                continue
            dest = MEDIA / letter / str(k)
            dest.mkdir(parents=True)
            imgs = {}
            for name in IMAGES:
                if (cap / name).exists():
                    shutil.copy2(cap / name, dest / name)
                    imgs[name.removesuffix(".png")] = f"media/{letter}/{k}/{name}"
            attempts[str(k)] = {"images": imgs, "facts": facts(cap)}
        entries.append({"id": letter, "attempts": attempts})
    manifest = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "reference": {"pill": "media/reference/reference-pill.png", "full": "media/reference/reference-full.png"},
        "entries": entries,
    }
    html = (HARNESS / "review-template.html").read_text()
    html = html.replace("/*MANIFEST*/null", json.dumps(manifest, indent=1))
    (REVIEW / "index.html").write_text(html)
    done = sum(len(e["attempts"]) for e in entries)
    print(f"review -> {REVIEW / 'index.html'} ({done} attempts across {len(entries)} entries)")


if __name__ == "__main__":
    main()
