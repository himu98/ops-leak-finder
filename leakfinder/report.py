"""Write the findings as a short Markdown report a founder can read in two minutes."""


def money(x):
    return f"${x:,.0f}"


def render(findings, months, total_tasks, hourly_rate, top=5, source=""):
    auto = [f for f in findings if f["automatable"]]
    hours = sum(f["hours_per_month"] for f in auto)
    cost = sum(f["cost_per_month"] for f in auto)
    lines = [
        "# Ops Leak Report",
        "",
        f"Source: `{source}`, {total_tasks} tasks over about {months} months. Hourly cost used: {money(hourly_rate)}.",
        "",
        f"**{len(auto)} repeated jobs look automatable. Together they take about {hours:,.0f} hours a month, roughly {money(cost)} of time.**",
        "",
        "| # | Repeated job | Times / month | Min each | Hours / month | Cost / month | Cadence | Suggested automation |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, f in enumerate(findings, 1):
        mark = "" if f["minutes_source"] == "logged" else "*"
        lines.append(f"| {i} | {f['example']} | {f['per_month']} | {f['minutes_each']}{mark} | {f['hours_per_month']} | "
                     f"{money(f['cost_per_month'])} | {f['cadence']} | {f['automation'] if f['automatable'] else 'Look at it by hand first'} |")
    lines += ["", "\\* minutes assumed, not logged in the export.", "", f"## Top {min(top, len(auto))} to automate first", ""]
    for i, f in enumerate(auto[:top], 1):
        who = ", ".join(f["people"]) if f["people"] else "not recorded"
        lines += [
            f"### {i}. {f['automation']}: \"{f['example']}\"",
            f"- Happens {f['count']} times in the export ({f['cadence']}), done by: {who}.",
            f"- Takes about {f['hours_per_month']} hours a month ({money(f['cost_per_month'])}).",
            f"- Draft workflow: {f['trigger']} trigger, then " + "; ".join(s.lower() for s in f["steps"]) + ".",
            "",
        ]
    lines += [
        "## Read this before building",
        "- Numbers come from the export only. A task logged once a week but done daily will be undercounted.",
        "- Check each top item with the person who does it. Some repeated work needs a judgement call and should stay manual.",
        "- The n8n drafts are outlines with TODO steps. They need credentials and real logic before they run.",
    ]
    return "\n".join(lines) + "\n"
