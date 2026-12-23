"""Group task titles that describe the same job.

"Send weekly report to Acme - Mar 3" and "send weekly report to Beta (Mar 10)"
are the same piece of work. Titles are reduced to a set of meaningful words,
then grouped greedily by word overlap (Jaccard similarity).
"""
import re

STOP = set("""a an the to for of on in at and or with from by is are be this that
re fw fwd please pls asap urgent new our your my their it as via per""".split())
MONTHS = set("jan feb mar apr may jun jul aug sep sept oct nov dec january february march april june july august september october november december".split())
DAYS = set("mon tue wed thu fri sat sun monday tuesday wednesday thursday friday saturday sunday".split())

_TOKEN = re.compile(r"[a-z][a-z']+")
_NOISE = [
    re.compile(r"\S+@\S+"),                 # emails
    re.compile(r"https?://\S+"),            # links
    re.compile(r"#?\b[A-Z]{2,}-\d+\b"),     # ticket ids like OPS-123
    re.compile(r"\d+"),                     # numbers and dates
]


def signature(title, ignore=()):
    text = title
    for rx in _NOISE:
        text = rx.sub(" ", text)
    words = _TOKEN.findall(text.lower())
    drop = STOP | MONTHS | DAYS | set(w.lower() for w in ignore)
    return frozenset(w for w in words if w not in drop and len(w) > 2)


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def cluster(tasks, threshold=0.5, ignore=()):
    """Return a list of groups. Each group is a dict with its tasks and core words."""
    groups = []
    for task in tasks:
        sig = signature(task["title"], ignore)
        if not sig:
            continue
        best, best_score = None, 0.0
        for g in groups:
            score = jaccard(sig, g["core"])
            if score > best_score:
                best, best_score = g, score
        if best is not None and best_score >= threshold:
            best["tasks"].append(task)
            best["sigs"].append(sig)
            # core = words seen in at least half the titles of the group
            counts = {}
            for s in best["sigs"]:
                for w in s:
                    counts[w] = counts.get(w, 0) + 1
            need = len(best["sigs"]) / 2
            best["core"] = frozenset(w for w, c in counts.items() if c >= need) or best["core"]
        else:
            groups.append({"tasks": [task], "sigs": [sig], "core": sig})
    return groups
