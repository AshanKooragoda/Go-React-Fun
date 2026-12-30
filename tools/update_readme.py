"""Regenerates README.md from curriculum.json and the lesson files that exist.

A lesson counts as learned when its file exists.
Run: python3 tools/update_readme.py
"""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((root / "curriculum.json").read_text())
lessons = data["lessons"]
done = [l for l in lessons if (root / l["path"]).exists()]
done_days = {l["day"] for l in done}
nxt = next((l for l in lessons if l["day"] not in done_days), None)

NAMES = {"architecture": "Architecture", "go": "Go", "react": "React", "review": "Review"}


def bar(n, total, width=20):
    f = round(width * n / total) if total else 0
    return "█" * f + "░" * (width - f)


out = []
out.append("# Go-React-Fun\n")
out.append("Daily concept notes for understanding **software architecture**, **Go** and **React** well enough to review code with confidence, including code written by AI.\n")
out.append("One lesson a day, in order. The weekly rhythm is Architecture → Go → React → Architecture → Go → React → Review. "
           "Each note explains the concept, shows a diagram, and ends with what to look for in code review.\n")
out.append("## Progress\n")
out.append("| Track | Done | |")
out.append("|---|---|---|")
for t in ["architecture", "go", "react", "review"]:
    tot = sum(1 for l in lessons if l["track"] == t)
    n = sum(1 for l in done if l["track"] == t)
    out.append(f"| {NAMES[t]} | {n} / {tot} | `{bar(n, tot)}` |")
out.append(f"| **All** | **{len(done)} / {len(lessons)}** | `{bar(len(done), len(lessons))}` |\n")
if nxt:
    out.append(f"**Next up:** Day {nxt['day']} · {NAMES[nxt['track']]} · {nxt['title']}\n")
else:
    out.append("**All 84 lessons complete.**\n")

out.append("## Review checklist\n")
out.append("Everything learned so far, as things to check in a code review. It grows by one line per lesson.\n")
if done:
    for l in done:
        if l["reviewFocus"]:
            out.append(f"- [ ] **{l['title']}** ({NAMES[l['track']]}): {l['reviewFocus']}")
    out.append("")
else:
    out.append("_Starts filling in after Day 1._\n")

out.append("## All lessons in order\n")
week = 0
for l in lessons:
    if l["week"] != week:
        week = l["week"]
        out.append(f"\n### Week {week}\n")
        out.append("| Day | Track | Lesson | |")
        out.append("|---|---|---|---|")
    mark = "✅" if l["day"] in done_days else ""
    title = f"[{l['title']}]({l['path']})" if l["day"] in done_days else l["title"]
    out.append(f"| {l['day']} | {NAMES[l['track']]} | {title} | {mark} |")
out.append("")

(root / "README.md").write_text("\n".join(out) + "\n")
print(f"{len(done)}/{len(lessons)} done; next: {nxt['day'] if nxt else '-'}")
