import csv
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta

from leakfinder.load import load_tasks, parse_date
from leakfinder.cluster import signature, cluster
from leakfinder.analyze import analyze, cadence
from leakfinder.n8n import draft
from leakfinder.__main__ import main

HERE = os.path.dirname(__file__)
SAMPLE = os.path.join(HERE, "..", "data", "sample_tasks.csv")


def write_csv(rows, header):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="")
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(rows)
    f.close()
    return f.name


class Load(unittest.TestCase):
    def test_date_formats(self):
        self.assertEqual(parse_date("2026-09-01").day, 1)
        self.assertEqual(parse_date("2026-09-01T10:15:00Z").hour, 10)
        self.assertEqual(parse_date("15/09/2026").month, 9)
        self.assertIsNone(parse_date("soon"))

    def test_column_aliases(self):
        p = write_csv([["Send report", "2026-09-01", "30", "Ana"]], ["Summary", "Created Date", "Time Spent (min)", "Owner"])
        tasks, skipped, _ = load_tasks(p)
        self.assertEqual(tasks[0]["minutes"], 30.0)
        self.assertEqual(tasks[0]["assignee"], "Ana")

    def test_missing_title_column(self):
        p = write_csv([["x"]], ["foo"])
        with self.assertRaises(ValueError):
            load_tasks(p)

    def test_blank_titles_skipped(self):
        p = write_csv([["", "2026-09-01"], ["Real task", "2026-09-02"]], ["title", "created"])
        tasks, skipped, _ = load_tasks(p)
        self.assertEqual((len(tasks), skipped), (1, 1))


class Cluster(unittest.TestCase):
    def test_signature_drops_noise(self):
        s = signature("FW: Send weekly report to ACME (OPS-123) on Mar 3, 2026 ops@acme.com")
        self.assertEqual(s, frozenset({"send", "weekly", "report", "acme"}))

    def test_ignore_words(self):
        self.assertNotIn("acme", signature("Send weekly report to Acme", ["acme"]))

    def test_same_job_different_clients_grouped(self):
        tasks = [{"title": f"Send weekly report to {c}"} for c in ["Acme", "Beta", "Corto"]]
        self.assertEqual(len(cluster(tasks)), 1)

    def test_different_jobs_kept_apart(self):
        tasks = [{"title": "Send weekly report to Acme"}, {"title": "Reset password for customer"}]
        self.assertEqual(len(cluster(tasks)), 2)


class Analyze(unittest.TestCase):
    def test_cadence(self):
        d = datetime(2026, 9, 1)
        self.assertEqual(cadence([d + timedelta(days=7 * i) for i in range(5)])[0], "weekly")
        self.assertEqual(cadence([d + timedelta(days=i) for i in range(10)])[0], "daily")
        self.assertEqual(cadence([d])[0], "unknown")

    def test_same_day_counts_once_for_cadence(self):
        d = datetime(2026, 9, 7)
        dates = [d + timedelta(days=7 * w) for w in range(4) for _ in range(4)]
        self.assertEqual(cadence(dates)[0], "weekly")

    def test_hours_and_cost(self):
        d = datetime(2026, 9, 1)
        tasks = [{"title": "Copy orders into sheet", "created": d + timedelta(days=i), "minutes": 30, "assignee": "R"} for i in range(30)]
        f, months = analyze(cluster(tasks), hourly_rate=20)
        self.assertEqual(len(f), 1)
        self.assertAlmostEqual(f[0]["hours_per_month"], 15.2, delta=0.3)
        self.assertEqual(f[0]["trigger"], "Schedule")
        self.assertTrue(f[0]["automatable"])

    def test_default_minutes_when_not_logged(self):
        tasks = [{"title": "Check stock levels", "created": None, "minutes": None, "assignee": ""} for _ in range(4)]
        f, _ = analyze(cluster(tasks), default_minutes=10)
        self.assertEqual((f[0]["minutes_each"], f[0]["minutes_source"]), (10, "assumed"))

    def test_rare_jobs_dropped(self):
        tasks = [{"title": "Plan Q1 campaign", "created": None, "minutes": 60, "assignee": ""}] * 2
        self.assertEqual(analyze(cluster(tasks))[0], [])


class N8n(unittest.TestCase):
    def test_draft_is_connected_chain(self):
        f = {"name": "send weekly report", "example": "Send weekly report", "trigger": "Schedule", "cadence": "weekly",
             "automation": "Build and send a recurring report", "steps": ["A", "B", "C"], "hours_per_month": 5}
        wf = draft(f)
        names = [n["name"] for n in wf["nodes"]]
        self.assertEqual(len(names), 4)
        for a, b in zip(names, names[1:]):
            self.assertEqual(wf["connections"][a]["main"][0][0]["node"], b)
        self.assertEqual(wf["nodes"][0]["parameters"]["rule"]["interval"][0]["field"], "weeks")
        self.assertEqual(len({n["id"] for n in wf["nodes"]}), 4)


class EndToEnd(unittest.TestCase):
    def test_sample_run(self):
        out = tempfile.mkdtemp()
        code = main([SAMPLE, "--ignore", "acme,brightline,corto,delmar", "--out", out])
        self.assertEqual(code, 0)
        with open(os.path.join(out, "report.md")) as fh:
            report = fh.read()
        self.assertIn("Send weekly report", report)
        self.assertNotIn("Plan Q1 campaign", report)  # one-off work is not flagged
        drafts = os.listdir(os.path.join(out, "n8n"))
        self.assertEqual(len(drafts), 5)
        for d in drafts:
            with open(os.path.join(out, "n8n", d)) as fh:
                json.load(fh)

    def test_bad_path(self):
        self.assertEqual(main(["nope.csv"]), 2)


if __name__ == "__main__":
    unittest.main()
