#!/usr/bin/env python3
"""Replay the 9:31 PM Codex own-model runs' edits to sol-ultra-demo, starting from the
rebuilt 7:13 PM revision. Writes snapshots at the given UTC cutoffs."""
import glob, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay as R

HOME = os.path.expanduser("~")
SESS = f"{HOME}/.codex/sessions/2026/12/09"
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sol-ultra-revision-7.13pm")
LIVE = f"{HOME}/Dev/misccomputerthings/aero-glass-benchmark/sol-ultra-demo"
DEMO = "/Users/lekan/Dev/misccomputerthings/aero-glass-benchmark/sol-ultra-demo/"
R.KEEP = lambda p: p.startswith(DEMO) or p.startswith("sol-ultra-demo/")
R.MAP = lambda p: p[len(DEMO):] if p.startswith(DEMO) else p[len("sol-ultra-demo/"):]
SRC = ("21-30-57", "21-31-14", "21-31-16", "21-33-35")
R.FILES = [glob.glob(f"{SESS}/rollout-2026-12-09T{t}-*.jsonl")[0] for t in SRC]
R.CUTOFF = "2026-12-10T09:00:00"
PAGE_FILES = ("index.html", "styles.css", "glass.js", "app.js")


def steps():
    out = []
    for s in R.collect():
        if s["kind"] == "patch":
            if DEMO not in s["body"] and "sol-ultra-demo/" not in s["body"]: continue
            out.append(s)
        else:
            if re.search(r"sol-ultra-demo/(index\.html|styles\.css|glass\.js|app\.js)'\)\s*\n[^\n]*\.read_text\(\)[\s\S]*write_text", s["body"]) or \
               re.search(r"(?:cat >>?|tee)\s*\S*sol-ultra-demo/", s["body"]) or re.search(r"sed -i[^\n]*sol-ultra-demo", s["body"]):
                out.append(s)
    return out


def snapshot(root, dest):
    shutil.rmtree(dest, ignore_errors=True); shutil.copytree(root, dest)


def main():
    cuts = sys.argv[2:]  # list of label=UTC-ISO
    out = sys.argv[1]
    work = os.path.join(out, "_work"); shutil.rmtree(out, ignore_errors=True)
    demo = os.path.join(work, "sol-ultra-demo"); shutil.copytree(BASE, demo, ignore=shutil.ignore_patterns("verify-render"))
    log = []; cuts = [c.split("=", 1) for c in cuts]; ci = 0
    for s in steps():
        while ci < len(cuts) and s["ts"] > cuts[ci][1]:
            snapshot(demo, os.path.join(out, cuts[ci][0])); log.append(f"--- snapshot {cuts[ci][0]} at {cuts[ci][1]}"); ci += 1
        if s["kind"] == "patch":
            bad = re.search(r"(?i)error|failed|invalid|verification", s["out"]) is not None
            log.append(f"{s['ts'][11:19]} {s['src']} PATCH (original {'FAILED' if bad else 'ok'})")
            if bad: log.append("  skipped: " + s["out"][:160]); continue
            if not R.apply_patch(s["body"], demo, log): log.append("  !!! replay failed")
        else:
            log.append(f"{s['ts'][11:19]} {s['src']} SHELL {s['body'].splitlines()[0][:60]}")
            g = os.path.join(demo, "assets", "aero-bg-graded.png")
            if "aero-bg-graded.png" in s["body"] and not os.path.exists(g): shutil.copy2(os.path.join(LIVE, "assets", "aero-bg-graded.png"), g)
            body = s["body"]
            # 9:48 PM step: rewrites app.js, then converts the graded PNG to RGB. The PNG is copied
            # above in its final (already converted) form, so only the app.js part is replayed.
            cut = body.find("file = Path('sol-ultra-demo/assets/aero-bg-graded.png')")
            if cut > 0: body = body[:cut] + "PY"; log.append("  (PNG conversion skipped: final PNG copied)")
            r = subprocess.run(["/bin/zsh", "-c", body], cwd=work, capture_output=True, text=True)
            if r.returncode: log.append(f"  !!! exit {r.returncode}: {r.stderr[:300]}")
    for label, ts in cuts[ci:]:
        snapshot(demo, os.path.join(out, label)); log.append(f"--- snapshot {label} at {ts} (end)")
    snapshot(demo, os.path.join(out, "final"))
    print("\n".join(log))
    print("\n=== final vs live sol-ultra-demo")
    for f in PAGE_FILES:
        a = open(os.path.join(out, "final", f), "rb").read(); b = open(os.path.join(LIVE, f), "rb").read()
        print(f, "IDENTICAL" if a == b else f"DIFFERENT ({len(a)} vs {len(b)} bytes)")


main()
