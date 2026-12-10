"""Write the 8 Aero glass prompts (2 prompts x normal/Gemini web x multi-model/own model) to ~/Downloads.

Verbatim sources:
- normal prompt 1: the owner's own text (Codex sessions 2026-12-09 18:39 and 19:08)
- normal prompt 2: the owner's pasted "Aero glass model benchmark" plan (Claude session 918165fe)
- Gemini web prompts 1 and 2: the Codex rewrite for Gemini web (session 01a25d47, 19:08), last reply
"""
import json
import re
from pathlib import Path

HOME = Path.home()
OUT = Path("/private/tmp/claude-501/s/914781595004/scratchpad/regen-check/out")
CLAUDE_T = HOME / ".claude/projects/-Users-lekan-Dev-misccomputerthings/918165fe-8cc0-4816-978a-d368516aff27.jsonl"
CODEX_T = HOME / ".codex/sessions/2026/12/09/rollout-2026-12-09T19-08-08-01a25d47-5feb-77c3-a695-45dd23b19fd7.jsonl"

# ---------- sources ----------
P1 = ("i want to see if a frontier could reproduce it. what would be the best way to reproduce it, "
      "encouraging 3js for glass like style and transparency, just html, maybe blender somehow")
PATHS = ("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png\n"
         "/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png")


def claude_prompt2():
    for line in CLAUDE_T.open():
        o = json.loads(line)
        if o.get("type") != "user":
            continue
        c = o.get("message", {}).get("content")
        texts = [c] if isinstance(c, str) else [x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text"]
        for t in texts:
            if "# Aero glass model benchmark" in t and "## Run and score" in t:
                t = t[t.index("# Aero glass model benchmark"):]
                t = t.split("</pasted_content")[0]
                return t.strip()
    raise SystemExit("prompt 2 not found")


def codex_gemini_prompts():
    last = None
    for line in CODEX_T.open():
        o = json.loads(line)
        p = o.get("payload") or {}
        if o.get("type") == "event_msg" and p.get("type") == "agent_message":
            last = p.get("message") or ""
    blocks = re.findall(r"```text\n(.*?)\n```", last, re.S)
    assert len(blocks) == 2, len(blocks)
    return blocks[0].strip(), blocks[1].strip()


P2 = claude_prompt2()
G1, G2 = codex_gemini_prompts()

# ---------- the persistence additions ----------
# Modelled on the standard "keep going until solved" agent prompts (OpenAI's <persistence> block:
# "keep going until ... completely resolved, before ending your turn ... Only terminate your turn
# when you are sure ... Never stop ... when you encounter uncertainty"), Anthropic's long-horizon
# guidance ("do not stop tasks early ... continue working systematically until complete") and the
# owner's own Codex goal text ("Do not stop midway ... Make reasonable assumptions and proceed").

PERSIST_PLAN_MULTI = (
    "Whatever you suggest, each model keeps going until its page looks exactly like the reference before it ends its turn: "
    "it screenshots the page, compares it side by side with the reference, fixes the biggest difference, and repeats. "
    "It only stops when it is sure no visible difference is left. \"Close\" or \"good enough\" is not done, and it never "
    "stops or hands back because it is unsure: it picks the most reasonable fix and keeps going."
)
PERSIST_PLAN_OWN = (
    "Whatever you suggest, keep going until your page looks exactly like the reference before you end your turn: "
    "screenshot it, compare it side by side with the reference, fix the biggest difference, and repeat. "
    "Only stop when you are sure no visible difference is left. \"Close\" or \"good enough\" is not done, and never "
    "stop or hand back because you are unsure: pick the most reasonable fix and keep going."
)
PERSIST_PLAN_OWN_WEB = (
    "Whatever you recommend, keep going until your page looks exactly like the references before you end your turn: "
    "check it against them (preview it if you can; if you can't, trace your code against them region by region), "
    "fix the biggest difference, and repeat. Only stop when you are sure no visible difference is left. "
    "\"Close\" or \"good enough\" is not done, and never stop or hand back because you are unsure: pick the most "
    "reasonable fix and keep going."
)

PERSIST_BUILD = """<persistence>
- You are an agent: keep going until your demo looks exactly like the reference images before you end your turn and hand back.
- Work in a loop. Screenshot your page at 1535 × 1024, compare it side by side with the references (the whole frame, and the pill enlarged to the size of the pill reference), fix the biggest difference you can see, and screenshot again. Repeat.
- Only end your turn when you are sure a careful side-by-side comparison shows no visible difference left. "Close", "good enough" and "a working first version" are not done.
- Never stop or hand back because you hit a problem or are unsure. Work out the most reasonable fix, note the assumption, and keep going.
</persistence>"""

PERSIST_BUILD_WEB = """<persistence>
- Keep going until the page looks exactly like reference.png and e7-glass-pill-search-bar.png before you end your turn and hand the file back.
- Work in a loop. If you can run or preview the page, compare what it shows with the references side by side. If you can't, go through the references region by region (the pill's center, rims and highlights, each panel, the icons, the bubbles and flares) and check that your code draws each one the same way. Fix the biggest difference, then check again. Repeat.
- Only end your turn when you are sure nothing visible differs from the references. "Close", "good enough" and "a working first version" are not done.
- Never stop or hand back a partial file because you are unsure. Choose the most reasonable fix and keep going. When I send you a screenshot of your page, keep going the same way until it matches.
</persistence>"""


def quote(block):
    return "\n".join("> " + l if l else ">" for l in block.splitlines())


# ---------- set 1: multi-model test ----------
BRIEF_LINE_END = "Include a CSS fallback and a way to swap the wallpaper for the supplied checkerboard."
assert P2.count(BRIEF_LINE_END) == 1
p2_multi = P2.replace(BRIEF_LINE_END, BRIEF_LINE_END + "\n>\n" + quote(PERSIST_BUILD))

p1_multi = f"{P1}\n\n{PERSIST_PLAN_MULTI}\n\n{PATHS}\n"
g1_multi = f"{G1}\n\n{PERSIST_PLAN_MULTI}\n"
g2_multi = f"{G2}\n\n{PERSIST_BUILD_WEB}\n"

# ---------- set 2: the model does it for itself (no multi-model test) ----------
p1_own = ("i want to see if you could reproduce it. what would be the best way for you to reproduce it, "
          "encouraging 3js for glass like style and transparency, just html, maybe blender somehow"
          f"\n\n{PERSIST_PLAN_OWN}\n\n{PATHS}\n")

p2_own = P2
edits = [
    ("# Aero glass model benchmark", "# Aero glass demo"),
    ("## Give each model the same brief", "## Your brief"),
    ("Start each model in a fresh folder with both reference images, the repo’s clean wallpaper, and a locally pinned copy of Three.js `0.180.0`. Give them the same browser tools and keep previous lab implementations out of the starting folders.",
     "Work in a fresh folder with both reference images, the repo’s clean wallpaper, and a locally pinned copy of Three.js `0.180.0`. Keep previous lab implementations out of it."),
    ("Keep that study outside the scored browser runs.", "Keep that study separate from the browser demo."),
    ("## Run and score", "## Check your work"),
]
for old, new in edits:
    assert p2_own.count(old) == 1, old
    p2_own = p2_own.replace(old, new)
# the three bullets: lineup goes (no other models), captures and scoring become self-checks
start = p2_own.index("- **Lineup.**")
p2_own = p2_own[:start] + (
    "- **Screenshots.** Use one Chromium build at 1535 × 1024 and DPR 1. Crop the rendered pill from the full frame and enlarge it to 1024 × 162 to compare it side by side with the pill reference. Check the checkerboard version and the forced CSS fallback too.\n"
    "- **Priorities.** Pill fidelity matters most (40%), then the full layout and panel materials (25%), live refraction (20%), and keyboard search, resizing, and fallback (15%). On the checkerboard, grid lines should visibly bend near the rim while the search icon stays sharp."
)
p2_own = p2_own.replace(BRIEF_LINE_END, BRIEF_LINE_END + "\n>\n" + quote(PERSIST_BUILD))

G1_OWN_EDITS = [
    ("I want to see how closely a frontier model could reproduce the Aero glass in these two images.",
     "I want to see how closely you can reproduce the Aero glass in these two images."),
    ("What’s the best way to reproduce this as a browser demo", "What’s the best way for you to reproduce this as a browser demo"),
]
g1_own = G1
for old, new in G1_OWN_EDITS:
    assert g1_own.count(old) == 1, old
    g1_own = g1_own.replace(old, new)
g1_own = f"{g1_own}\n\n{PERSIST_PLAN_OWN_WEB}\n"
g2_own = g2_multi  # the Gemini web build prompt never mentioned other models

FILES = {
    "Aero Glass Prompt 1 concise - multi-model.md": p1_multi,
    "Aero Glass Prompt 2 implementation - multi-model.md": p2_multi.rstrip() + "\n",
    "Aero Glass Prompt 1 concise - multi-model - Gemini web.md": g1_multi,
    "Aero Glass Prompt 2 implementation - multi-model - Gemini web.md": g2_multi,
    "Aero Glass Prompt 1 concise - own model.md": p1_own,
    "Aero Glass Prompt 2 implementation - own model.md": p2_own.rstrip() + "\n",
    "Aero Glass Prompt 1 concise - own model - Gemini web.md": g1_own,
    "Aero Glass Prompt 2 implementation - own model - Gemini web.md": g2_own,
}
for name, text in FILES.items():
    path = OUT / name
    assert not path.exists(), path
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path} ({len(text)} chars)")
