"""Turn a Claude Code subagent transcript into a resumable top-level session on the box.
Only sessionId, isSidechain, agentId and cwd change; every entry is kept.
  python3 convert-subagent-transcript.py <subagent.jsonl> <new-cwd>   -> prints the new session id and file"""
import json, os, sys, uuid
src, cwd = sys.argv[1], sys.argv[2]
sid = str(uuid.uuid4())
proj = os.path.expanduser("~/.claude/projects/") + "".join(c if c.isalnum() else "-" for c in cwd)
os.makedirs(proj, exist_ok=True)
n = 0
with open(f"{proj}/{sid}.jsonl", "w") as out:
    for line in open(src):
        if not line.strip():
            continue
        d = json.loads(line)
        if "sessionId" in d: d["sessionId"] = sid
        if d.get("isSidechain"): d["isSidechain"] = False
        d.pop("agentId", None)
        if "cwd" in d: d["cwd"] = cwd
        out.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"); n += 1
print(sid, f"{proj}/{sid}.jsonl", n)
