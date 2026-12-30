"""Regenerates README.md and GOAL.md from curriculum.json and the articles that exist.

An article counts as read once its file exists. A day is done when all 3 exist.
Ticks you add by hand to practice tasks in GOAL.md ("- [x]") are kept.
Run: python3 tools/update_readme.py
"""
import json, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((root / "curriculum.json").read_text())
steps, days = data["steps"], data["days"]
exists = lambda a: (root / a["path"]).exists()
NAMES = {"architecture": "Architecture", "go": "Go", "react": "React"}


def bar(n, total, width=20):
    f = round(width * n / total) if total else 0
    return "█" * f + "░" * (width - f)


done_days = [d for d in days if all(exists(a) for a in d["articles"])]
nxt = next((d for d in days if not all(exists(a) for a in d["articles"])), None)

# ---------- GOAL.md ----------
goal_path = root / "GOAL.md"
ticked = set()
if goal_path.exists():
    ticked = set(re.findall(r"^- \[x\] \*\*Practice:\*\* (.+)$", goal_path.read_text(), re.M))

g = ["# My goal: become a Software Architect\n",
     "Eight steps. Each step has architecture articles to read (with matching Go and React articles on the same days) "
     "and one practice task to do on a real system. Tick the practice task yourself by changing `[ ]` to `[x]`.\n"]
cur = nxt["step"] if nxt else None
for s in steps:
    sd = [d for d in days if d["step"] == s["step"]]
    n = sum(1 for d in sd if d in done_days)
    state = "✅ Done" if n == len(sd) else ("👉 Now" if s["step"] == cur else "Not started" if n == 0 else "In progress")
    g.append(f"## Step {s['step']}: {s['name']}  ·  {state}\n")
    g.append(f"{s['why']}\n")
    g.append(f"`{bar(n, len(sd), 10)}` {n} / {len(sd)} days · Days {sd[0]['day']}–{sd[-1]['day']}\n")
    for d in sd:
        a = d["articles"][0]
        mark = "x" if d in done_days else " "
        title = f"[{a['title']}]({a['path']})" if exists(a) else a["title"]
        g.append(f"- [{mark}] Day {d['day']}: {title}")
    p = s["practice"]
    g.append(f"- [{'x' if p in ticked else ' '}] **Practice:** {p}\n")
g.append("## After the 60 days\n")
g.append("- Keep writing ADRs for real decisions at work.\n- Volunteer to lead one design review a month.\n"
         "- Do architecture katas (practice designing a system from a short brief) with colleagues.\n"
         "- Read *Fundamentals of Software Architecture* and *Software Architecture: The Hard Parts* (Richards & Ford) cover to cover.\n")
goal_path.write_text("\n".join(g) + "\n")

# ---------- README.md ----------
r = ["# Go-React-Fun\n",
     "Daily reading on the way to becoming a **Software Architect**. Every day has **3 articles**: "
     "one architecture pattern, one Go article and one React article. Architecture is the main track; "
     "Go and React show how the ideas look in real backend and frontend code, so you can review it.\n",
     "➡️ **My goal and progress in simple steps: [GOAL.md](GOAL.md)**\n",
     "## Progress\n"]
total = len(days)
r.append(f"`{bar(len(done_days), total)}` **{len(done_days)} / {total} days**\n")
if nxt:
    s = steps[nxt["step"] - 1]
    r.append(f"**Current step:** {s['step']}. {s['name']}  ")
    r.append(f"**Next day:** Day {nxt['day']}: " + " · ".join(a["title"] for a in nxt["articles"]) + "\n")
else:
    r.append("**All 60 days complete.**\n")

if done_days:
    last = done_days[-1]
    r.append(f"## Today's reading (Day {last['day']})\n")
    for a in last["articles"]:
        r.append(f"1. **{NAMES[a['track']]}:** [{a['title']}]({a['path']})")
    r.append("")

r.append("## All days in order\n")
for s in steps:
    r.append(f"\n### Step {s['step']}: {s['name']}\n")
    r.append("| Day | Architecture | Go | React | |")
    r.append("|---|---|---|---|---|")
    for d in [d for d in days if d["step"] == s["step"]]:
        cells = [f"[{a['title']}]({a['path']})" if exists(a) else a["title"] for a in d["articles"]]
        r.append(f"| {d['day']} | " + " | ".join(cells) + f" | {'✅' if d in done_days else ''} |")
r.append("\n---\nHow articles are written: [LESSON_GUIDE.md](LESSON_GUIDE.md)\n")
(root / "README.md").write_text("\n".join(r) + "\n")
print(f"{len(done_days)}/{total} days done; next day: {nxt['day'] if nxt else '-'}")
