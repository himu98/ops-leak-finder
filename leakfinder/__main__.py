"""Command line: python -m leakfinder tasks.csv [--rate 15] [--out out/]"""
import argparse
import json
import os
import sys

from .load import load_tasks
from .cluster import cluster
from .analyze import analyze
from .report import render
from .n8n import draft, slug


def main(argv=None):
    p = argparse.ArgumentParser(prog="leakfinder", description="Find repeated manual work in a task export and price it.")
    p.add_argument("csv", help="task or ticket export (CSV)")
    p.add_argument("--rate", type=float, default=15.0, help="hourly cost of the people doing the work, in USD (default 15)")
    p.add_argument("--default-minutes", type=float, default=15.0, help="minutes per task when the export has no time column")
    p.add_argument("--min-count", type=int, default=3, help="ignore jobs seen fewer times than this")
    p.add_argument("--threshold", type=float, default=0.5, help="how similar titles must be to count as the same job (0-1)")
    p.add_argument("--ignore", default="", help="comma-separated words to ignore, such as client names")
    p.add_argument("--top", type=int, default=5, help="how many n8n drafts to write")
    p.add_argument("--out", default="out", help="folder for report.md, findings.json and n8n drafts")
    a = p.parse_args(argv)

    if not os.path.isfile(a.csv):
        print(f"File not found: {a.csv}", file=sys.stderr)
        return 2
    try:
        tasks, skipped, _ = load_tasks(a.csv)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    ignore = [w.strip() for w in a.ignore.split(",") if w.strip()]
    groups = cluster(tasks, a.threshold, ignore)
    findings, months = analyze(groups, a.rate, a.default_minutes, a.min_count)

    os.makedirs(os.path.join(a.out, "n8n"), exist_ok=True)
    with open(os.path.join(a.out, "report.md"), "w") as f:
        f.write(render(findings, months, len(tasks), a.rate, a.top, os.path.basename(a.csv)))
    with open(os.path.join(a.out, "findings.json"), "w") as f:
        json.dump(findings, f, indent=2)
    auto = [x for x in findings if x["automatable"]][: a.top]
    for i, finding in enumerate(auto, 1):
        with open(os.path.join(a.out, "n8n", f"{i:02d}-{slug(finding['name'])}.json"), "w") as f:
            json.dump(draft(finding), f, indent=2)

    hours = sum(x["hours_per_month"] for x in findings if x["automatable"])
    print(f"Read {len(tasks)} tasks ({skipped} skipped). Found {len(findings)} repeated jobs, "
          f"{sum(x['automatable'] for x in findings)} automatable, about {hours:,.0f} h/month.")
    print(f"Wrote {a.out}/report.md, findings.json and {len(auto)} n8n drafts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
