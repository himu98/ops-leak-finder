"""Read a task or ticket export (CSV) into plain dicts.

Column names differ between tools, so a few common spellings are accepted.
"""
import csv
from datetime import datetime

ALIASES = {
    "title": ["title", "summary", "name", "subject", "task"],
    "created": ["created", "created_at", "date", "opened", "created date"],
    "minutes": ["minutes", "time_spent_min", "time spent (min)", "duration_min", "time_min"],
    "assignee": ["assignee", "owner", "assigned to", "agent"],
}
DATE_FORMATS = ["%Y-%m-%d", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%d/%m/%Y", "%m/%d/%Y"]


def _pick(header, key):
    lower = {h.strip().lower(): h for h in header}
    for alias in ALIASES[key]:
        if alias in lower:
            return lower[alias]
    return None


def parse_date(text):
    text = (text or "").strip()
    for candidate in (text, text[:19], text[:16], text[:10]):
        for fmt in DATE_FORMATS:
            try:
                return datetime.strptime(candidate, fmt)
            except ValueError:
                continue
    return None


def load_tasks(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = {k: _pick(reader.fieldnames or [], k) for k in ALIASES}
        if not cols["title"]:
            raise ValueError("No title column found. Expected one of: " + ", ".join(ALIASES["title"]))
        tasks, skipped = [], 0
        for row in reader:
            title = (row.get(cols["title"]) or "").strip()
            if not title:
                skipped += 1
                continue
            minutes = None
            if cols["minutes"]:
                try:
                    minutes = float(row.get(cols["minutes"]) or "")
                except ValueError:
                    minutes = None
            tasks.append({
                "title": title,
                "created": parse_date(row.get(cols["created"])) if cols["created"] else None,
                "minutes": minutes,
                "assignee": (row.get(cols["assignee"]) or "").strip() if cols["assignee"] else "",
            })
    return tasks, skipped, cols
