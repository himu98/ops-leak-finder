"""Turn task groups into priced findings."""
from statistics import median

# Words that usually mean the work is copying, chasing or formatting,
# which a workflow can do. Each maps to the trigger and steps an n8n draft gets.
PATTERNS = [
    ("report",     "Schedule", "Build and send a recurring report",     ["Pull the numbers", "Format the summary", "Send to the recipients"]),
    ("invoice",    "Schedule", "Create and send invoices",              ["Read billable items", "Create the invoice", "Email it and log it"]),
    ("reconcile",  "Schedule", "Reconcile two records",                 ["Read both sources", "Match rows", "Flag mismatches"]),
    ("remind",     "Schedule", "Send reminders",                        ["Find who is due", "Send the reminder", "Log who was reminded"]),
    ("follow",     "Schedule", "Chase people who have not replied",     ["Find open items past due", "Send a follow-up", "Escalate after two tries"]),
    ("onboard",    "Webhook",  "Onboard a new customer or hire",        ["Receive the signup", "Create accounts and folders", "Send the welcome pack"]),
    ("access",     "Webhook",  "Grant or remove access",                ["Receive the request", "Check it is approved", "Update the tool and confirm"]),
    ("export",     "Schedule", "Move data from one tool to another",    ["Read the source", "Transform the rows", "Write to the destination"]),
    ("copy",       "Schedule", "Move data from one tool to another",    ["Read the source", "Transform the rows", "Write to the destination"]),
    ("update",     "Webhook",  "Keep a record in sync",                 ["Receive the change", "Find the matching record", "Update it"]),
    ("upload",     "Webhook",  "File incoming documents",               ["Receive the file", "Rename and sort it", "Save it and notify the owner"]),
    ("reset",      "Webhook",  "Handle a self-service request",         ["Receive the request", "Verify the requester", "Do the reset and reply"]),
    ("refund",     "Webhook",  "Process a standard refund",             ["Receive the request", "Check the policy rules", "Issue it or route to a human"]),
    ("schedule",   "Webhook",  "Book meetings",                         ["Receive the request", "Offer free slots", "Confirm and add to calendar"]),
    ("check",      "Schedule", "Run a routine check",                   ["Read the current state", "Compare with the expected state", "Alert if something is off"]),
    ("send",       "Schedule", "Send a routine message",                ["Collect the details", "Fill the template", "Send and log it"]),
]
DEFAULT_PATTERN = ("", "Manual Trigger", "Review before automating", ["Write down the exact steps", "Find which steps repeat", "Automate the repeated part"])


def ordered_name(title, core):
    """Core words in the order they appear in the first title."""
    import re
    seen, out = set(), []
    for w in re.findall(r"[a-z][a-z']+", title.lower()):
        if w in core and w not in seen:
            seen.add(w)
            out.append(w)
    return " ".join(out) or " ".join(sorted(core))


def cadence(dates):
    # several tasks on the same day (one per client) are one occurrence
    dates = sorted({d.date() for d in dates if d})
    if len(dates) < 3:
        return "unknown", None
    gaps = [(b - a).total_seconds() / 86400 for a, b in zip(dates, dates[1:])]
    g = median(gaps)
    if g <= 1.5:
        label = "daily"
    elif g <= 9:
        label = "weekly"
    elif g <= 20:
        label = "every two weeks"
    elif g <= 40:
        label = "monthly"
    else:
        label = "irregular"
    return label, round(g, 1)


def match_pattern(core):
    for word, trigger, label, steps in PATTERNS:
        if any(w.startswith(word) for w in core):
            return word, trigger, label, steps
    return DEFAULT_PATTERN


def analyze(groups, hourly_rate=15.0, default_minutes=15.0, min_count=3):
    all_dates = [t["created"] for g in groups for t in g["tasks"] if t["created"]]
    span_days = max(((max(all_dates) - min(all_dates)).days + 1) if all_dates else 30, 30)
    months = span_days / 30.4

    findings = []
    for g in groups:
        tasks = g["tasks"]
        if len(tasks) < min_count:
            continue
        logged = [t["minutes"] for t in tasks if t["minutes"] is not None]
        minutes = median(logged) if logged else default_minutes
        per_month = len(tasks) / months
        hours = per_month * minutes / 60
        word, trigger, label, steps = match_pattern(g["core"])
        cad, gap = cadence([t["created"] for t in tasks])
        people = sorted({t["assignee"] for t in tasks if t["assignee"]})
        findings.append({
            "name": ordered_name(tasks[0]["title"], g["core"]),
            "example": tasks[0]["title"],
            "count": len(tasks),
            "per_month": round(per_month, 1),
            "minutes_each": round(minutes, 1),
            "minutes_source": "logged" if logged else "assumed",
            "hours_per_month": round(hours, 1),
            "cost_per_month": round(hours * hourly_rate, 2),
            "cadence": cad,
            "median_gap_days": gap,
            "people": people,
            "trigger": trigger,
            "automation": label,
            "steps": steps,
            "automatable": bool(word),
        })
    findings.sort(key=lambda f: (f["automatable"], f["hours_per_month"]), reverse=True)
    return findings, round(months, 1)
