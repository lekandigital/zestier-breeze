#!/usr/bin/env python3
"""Rebuild sol-ultra-demo as it stood at the end of the 7:13 PM revision, by replaying
every page-writing step from the Codex rollouts of thread 01a25d3c (and its helpers)."""
import glob, json, os, re, shutil, subprocess, sys, unicodedata

HOME = os.path.expanduser("~")
SESS = f"{HOME}/.codex/sessions/2026/12/09"
FILES = [glob.glob(f"{SESS}/rollout-2026-12-09T{t}-*.jsonl")[0] for t in ("18-56-01", "18-56-36", "18-56-50", "18-56-56", "18-57-00")]
STARTER = f"{HOME}/Dev/misccomputerthings/aero-glass-benchmark/starter"
OUT = sys.argv[1] if len(sys.argv) > 1 else None
CUTOFF = os.environ.get("CUTOFF", "2026-12-10T00:14:00")  # 7:13 PM revision end; 00:08:00 = first attempt (7:07 PM)
PAGE = re.compile(r"(?:^|[\s'\"/])(index\.html|styles\.css|glass\.js|app\.js)\b")


def tl(s): return re.sub(r"\\([`$\\])", r"\1", s)
def dq(s): return json.loads('"' + s.replace("\\'", "'") + '"')


def collect():
    steps = []
    for f in FILES:
        rows = [json.loads(l) for l in open(f)]
        outs = {}
        for r in rows:
            p = r.get("payload") or {}
            if p.get("type") in ("function_call_output", "custom_tool_call_output"):
                outs[p.get("call_id")] = json.dumps(p.get("output"))
        for d in rows:
            p = d.get("payload") or {}
            if p.get("type") not in ("function_call", "custom_tool_call") or p.get("name") != "exec": continue
            if d["timestamp"] > CUTOFF: continue
            a = p.get("arguments") or p.get("input") or ""
            for m in re.finditer(r"tools\.apply_patch\(\s*(?:`((?:[^`\\]|\\.)*)`|\"((?:[^\"\\]|\\.)*)\")"
                                 r"|cmd:\s*(?:`((?:[^`\\]|\\.)*)`|\"((?:[^\"\\]|\\.)*)\")", a, re.S):
                if m.group(1) is not None: kind, body = "patch", tl(m.group(1))
                elif m.group(2) is not None: kind, body = "patch", dq(m.group(2))
                elif m.group(3) is not None: kind, body = "cmd", tl(m.group(3))
                else: kind, body = "cmd", dq(m.group(4))
                steps.append(dict(ts=d["timestamp"], src=os.path.basename(f)[19:27], kind=kind, body=body,
                                  out=outs.get(p.get("call_id"), "")))
    steps.sort(key=lambda s: s["ts"])
    return steps


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return s.translate(str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-",
                                      "‘": "'", "’": "'", "“": '"', "”": '"', " ": " "}))


def seek(lines, pat, start, eof=False):
    if not pat: return start
    n = len(pat)
    for fn in (lambda x: x, str.rstrip, str.strip, lambda x: norm(x).strip()):
        rng = [len(lines) - n] if eof else []
        rng += list(range(start, len(lines) - n + 1))
        for i in rng:
            if i < 0: continue
            if all(fn(lines[i + k]) == fn(pat[k]) for k in range(n)): return i
    return -1


KEEP = lambda p: True
MAP = lambda p: p


def apply_patch(text, root, log):
    L = text.split("\n"); i = 0
    while i < len(L) and not L[i].startswith("*** Begin Patch"): i += 1
    i += 1
    while i < len(L):
        l = L[i]
        if l.startswith("*** End Patch"): return True
        if l.startswith("*** Add File: ") and not KEEP(l[14:].strip()):
            log.append(f"  (not page) add {l[14:].strip()}"); i += 1
            while i < len(L) and not L[i].startswith("*** "): i += 1
            continue
        if l.startswith("*** Add File: "):
            path = os.path.join(root, MAP(l[14:].strip())); i += 1; body = []
            while i < len(L) and not L[i].startswith("*** "):
                body.append(L[i][1:] if L[i].startswith("+") else L[i]); i += 1
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w").write("\n".join(body) + "\n"); log.append(f"  add {l[14:].strip()}"); continue
        if l.startswith("*** Delete File: "):
            if KEEP(l[17:].strip()): os.remove(os.path.join(root, MAP(l[17:].strip())))
            i += 1; continue
        if l.startswith("*** Update File: ") and not KEEP(l[17:].strip()):
            log.append(f"  (not page) {l[17:].strip()}"); i += 1
            while i < len(L) and not (L[i].startswith("*** ") and L[i] != "*** End of File"): i += 1
            continue
        if l.startswith("*** Update File: "):
            rel = MAP(l[17:].strip()); path = os.path.join(root, rel); i += 1
            if i < len(L) and L[i].startswith("*** Move to: "): i += 1  # not used here
            chunks, cur = [], None
            while i < len(L) and not (L[i].startswith("*** ") and L[i] != "*** End of File"):
                x = L[i]
                if x.startswith("@@"):
                    cur = dict(ctx=x[2:].strip() or None, old=[], new=[], eof=False); chunks.append(cur)
                elif x == "*** End of File":
                    cur["eof"] = True
                else:
                    if cur is None: cur = dict(ctx=None, old=[], new=[], eof=False); chunks.append(cur)
                    t, b = (x[:1], x[1:]) if x else (" ", "")
                    if t == " ": cur["old"].append(b); cur["new"].append(b)
                    elif t == "-": cur["old"].append(b)
                    elif t == "+": cur["new"].append(b)
                    else: raise ValueError("bad patch line: " + x)
                i += 1
            src = open(path).read().split("\n")
            trail = src and src[-1] == ""
            if trail: src.pop()
            pos, reps = 0, []
            for c in chunks:
                if c["ctx"]:
                    k = seek(src, [c["ctx"]], pos)
                    if k < 0: log.append(f"  FAIL ctx in {rel}: {c['ctx'][:60]}"); return False
                    pos = k + 1
                if not c["old"]:
                    reps.append((len(src), 0, c["new"])); continue
                k = seek(src, c["old"], pos, c["eof"])
                old = c["old"]
                if k < 0 and old and old[-1] == "":
                    old = old[:-1]; k = seek(src, old, pos, c["eof"])
                    new = c["new"][:-1] if c["new"] and c["new"][-1] == "" else c["new"]
                else:
                    new = c["new"]
                if k < 0:
                    log.append(f"  FAIL hunk in {rel}: {c['old'][:2]}"); return False
                reps.append((k, len(old), new)); pos = k + len(old)
            for k, n, new in sorted(reps, reverse=True):
                src[k:k + n] = new
            open(path, "w").write("\n".join(src) + "\n"); log.append(f"  update {rel} ({len(chunks)} hunks)"); continue
        i += 1
    return True


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(STARTER, OUT)
    log = []
    for s in collect():
        first = s["body"].split("\n")[0][:70]
        if s["kind"] == "patch":
            orig_failed = re.search(r"(?i)error|failed|invalid", s["out"]) is not None
            log.append(f"{s['ts'][11:19]} {s['src']} PATCH (original {'FAILED' if orig_failed else 'ok'})")
            if orig_failed: log.append("  skipped, as in the original run"); continue
            if not apply_patch(s["body"], OUT, log): log.append("  !!! replay failed")
        else:
            writes = PAGE.search(s["body"]) and re.search(r"cat >>?\s*(index\.html|styles\.css|glass\.js|app\.js)|write_text|sed -i|perl -pi", s["body"])
            if not writes or "/tmp/aero-verify" in s["body"] or "cp -R starter" in s["body"]: continue
            log.append(f"{s['ts'][11:19]} {s['src']} SHELL {first}")
            r = subprocess.run(["/bin/zsh", "-c", s["body"]], cwd=OUT, capture_output=True, text=True)
            if r.returncode: log.append(f"  !!! exit {r.returncode}: {r.stderr[:200]}")
    print("\n".join(log))


if __name__ == '__main__': main()
