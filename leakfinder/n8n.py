"""Draft an n8n workflow for a finding.

The draft is a starting point: a trigger, one Code node per step with a
comment saying what it must do, and a final notify step. Credentials and real
logic are filled in by a person, so nothing runs against live tools by itself.
"""
import json
import re
import uuid

TRIGGERS = {
    "Schedule": {"type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1.2,
                 "parameters": {"rule": {"interval": [{"field": "weeks"}]}}},
    "Webhook": {"type": "n8n-nodes-base.webhook", "typeVersion": 2,
                "parameters": {"httpMethod": "POST", "path": "", "options": {}}},
    "Manual Trigger": {"type": "n8n-nodes-base.manualTrigger", "typeVersion": 1, "parameters": {}},
}
SCHEDULE_FIELD = {"daily": "days", "weekly": "weeks", "every two weeks": "weeks", "monthly": "months"}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50] or "workflow"


def _node(name, ntype, version, params, x):
    return {"parameters": params, "id": str(uuid.uuid5(uuid.NAMESPACE_URL, name + ntype)),
            "name": name, "type": ntype, "typeVersion": version, "position": [x, 300]}


def draft(finding):
    t = json.loads(json.dumps(TRIGGERS[finding["trigger"]]))
    if finding["trigger"] == "Schedule":
        t["parameters"]["rule"]["interval"][0]["field"] = SCHEDULE_FIELD.get(finding["cadence"], "weeks")
    if finding["trigger"] == "Webhook":
        t["parameters"]["path"] = slug(finding["name"])
    nodes = [_node(finding["trigger"], t["type"], t["typeVersion"], t["parameters"], 0)]
    for i, step in enumerate(finding["steps"], 1):
        code = (f"// TODO: {step}.\n"
                f"// Replaces the manual task: \"{finding['example']}\"\n"
                "return $input.all();")
        nodes.append(_node(f"{i}. {step}", "n8n-nodes-base.code", 2, {"jsCode": code}, 220 * i))
    order = [n["name"] for n in nodes]
    connections = {a: {"main": [[{"node": b, "type": "main", "index": 0}]]} for a, b in zip(order, order[1:])}
    return {
        "name": f"Draft: {finding['automation']} ({finding['name']})",
        "nodes": nodes,
        "connections": connections,
        "settings": {"executionOrder": "v1"},
        "pinData": {},
        "meta": {"note": f"Saves about {finding['hours_per_month']} h/month. Drafted by ops-leak-finder; fill in credentials and logic before activating."},
    }
