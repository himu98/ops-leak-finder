"""Make a realistic 3-month task export for a small e-commerce venture.

Fixed seed, so the sample and the README numbers never change.
"""
import csv
import random
from datetime import date, timedelta

random.seed(7)
START = date(2026, 9, 1)
DAYS = 91
CLIENTS = ["Acme", "Brightline", "Corto", "Delmar"]
PEOPLE = ["Rina", "Tomas", "Aisha", "Ken"]
rows = []


def add(d, title, minutes, who):
    rows.append({"id": f"OPS-{len(rows)+1001}", "title": title, "created": d.isoformat(),
                 "time_spent_min": max(3, round(random.gauss(minutes, minutes * 0.2))), "assignee": who})


for i in range(DAYS):
    d = START + timedelta(days=i)
    wd = d.weekday()
    if wd < 5:
        add(d, f"Copy new Shopify orders into fulfilment sheet {d:%b %d}", 25, "Rina")
        if random.random() < 0.6:
            add(d, f"Reset password for customer #{random.randint(1000,9999)}", 8, "Ken")
        if random.random() < 0.35:
            add(d, f"Refund request order #{random.randint(10000,99999)} - damaged item", 12, "Ken")
    if wd == 0:
        for c in CLIENTS:
            add(d, f"Send weekly report to {c} ({d:%d/%m})", 40, "Tomas")
    if wd == 4:
        add(d, f"Follow up with suppliers who have not confirmed stock, week {d.isocalendar()[1]}", 30, "Aisha")
        add(d, "Check ad spend vs budget in Meta and Google", 20, "Tomas")
    if d.day == 1:
        for c in CLIENTS:
            add(d, f"Create invoice for {c} - {d:%B}", 20, "Aisha")
        add(d, f"Reconcile Stripe payouts with bank statement {d:%B}", 90, "Aisha")
    if random.random() < 0.12:
        add(d, f"Onboard new wholesale customer {random.choice(['Nordic Home','Kade','Ollo','Pim & Co'])}", 45, "Rina")
    if random.random() < 0.07:
        add(d, random.choice(["Plan Q1 campaign ideas", "Interview warehouse candidate", "Fix broken banner on homepage",
                              "Negotiate shipping rates with courier", "Write job post for packer"]), 60, random.choice(PEOPLE))

with open("data/sample_tasks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "title", "created", "time_spent_min", "assignee"])
    w.writeheader()
    w.writerows(rows)
print(len(rows), "rows")
