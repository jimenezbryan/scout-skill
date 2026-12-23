"""Offline presentation for validated Scout findings."""
from html import escape
import json
from pathlib import Path
import re
from string import Template


def md(value):
    return re.sub(r"([\\*_\[\]{}()#+.!|~>\x60-])", r"\\\1", escape(" ".join(value.split())))


def changes(doc, previous):
    if previous is None:
        return ["No prior report supplied. This is the baseline."]
    old = {f["id"]: f for f in previous["findings"]}
    new = {f["id"]: f for f in doc["findings"]}
    lines = []
    for key in sorted(old.keys() | new.keys()):
        if key not in old:
            state = "New in this report"
        elif key not in new:
            state = "Absent from this report, recheck before closing"
        elif old[key] == new[key]:
            state = "Repeated"
        else:
            state = "Details changed"
        lines.append(key + " · " + state)
    return lines or ["Both reports have zero findings."]


def as_list(items):
    return "".join("<li>" + escape(item) + "</li>" for item in items)


def card(f):
    e = {key: escape(str(value)) for key, value in f.items() if key != "evidence"}
    refs = "".join('<li><code>' + escape(r["path"]) + ":" + str(r["line"]) +
                   "</code> " + escape(r["note"]) + "</li>" for r in f["evidence"])
    obs = "<p><strong>Observed</strong> " + e["observation"] + "</p>" if "observation" in e else ""
    model = "<p><strong>Suggested reviewer</strong> " + e["model"] + "</p>" if "model" in e else ""
    return f"""<article id="{e['id']}" data-priority="{e['priority']}" data-effort="{e['difficulty']}" data-value="{e['value']}">
<div class="meta"><span>{e['priority']}</span> {e['id']} · {e['confidence']}</div>
<h3>{e['title']}</h3><div class="rank">Value {e['value']}/5 &nbsp; · &nbsp; {e['difficulty']} effort</div>
<p>{e['problem']}</p><p><strong>Why it matters</strong> {e['impact']}</p>
<p><strong>Change</strong> {e['fix']}</p><p><strong>Pass condition</strong> {e['acceptance']}</p>
{obs}{model}<details open><summary>Source evidence</summary><ul>{refs}</ul></details></article>"""


def render(doc, previous=None):
    rows = sorted(doc["findings"], key=lambda f: (
        ("Now", "Next", "Later").index(f["priority"]), -f["value"],
        ("Small", "Medium", "Large").index(f["difficulty"]), f["id"]))
    notes = changes(doc, previous)
    shell = Template(Path(__file__).with_name("template.html").read_text(encoding="utf-8"))
    page = shell.substitute(
        project=escape(doc["project"]), revision=escape(doc["revision"]), scope=escape(doc["scope"]),
        checks=escape(doc["checks"]), limitations=escape(doc["limitations"]),
        features=as_list(doc["features"] or ["No features recorded."]),
        cards="".join(card(f) for f in rows), count=len(rows),
        now=sum(f["priority"] == "Now" for f in rows), changes=as_list(notes))
    intro = [md(doc["project"]) + " · " + md(doc["revision"]), md(doc["scope"])]
    plan = ["# Implementation proposal", *intro, "Confirm each item before changing the product."]
    for f in rows:
        plan.extend(["## " + f["id"] + " · " + md(f["title"]),
                     f"{f['priority']} · {f['difficulty']} · {f['value']}/5 · {f['confidence']}",
                     md(f["problem"]), md(f["impact"])])
        if f["confidence"] == "hypothesis":
            plan.append("- [ ] Validate before implementation. " + md(f["acceptance"]))
        else:
            plan.append("- [ ] " + md(f["fix"]) + "\n- [ ] Check. " + md(f["acceptance"]))
        if "model" in f:
            plan.append("Suggested reviewer — " + md(f["model"]))
        plan.extend(md(e["path"]) + ":" + str(e["line"]) + " — " + md(e["note"]) for e in f["evidence"])
    if not rows:
        plan.append("No supported change proposed within this scope.")
    plan.extend(["## Limits", md(doc["limitations"])])
    return {
        "Report.html": page,
        "Findings.json": json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
        "Implementation-Plan.md": "\n\n".join(plan) + "\n",
        "Feature-Inventory.md": "# Reviewed capabilities\n\n" + "\n\n".join(intro) + "\n\n" +
                                "".join("- " + md(f) + "\n" for f in doc["features"]),
        "Changes.md": "# Report comparison\n\n" + "\n\n".join(intro) + "\n\n" +
                      "".join("- " + md(n) + "\n" for n in notes),
    }
