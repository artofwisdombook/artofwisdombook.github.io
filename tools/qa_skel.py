# -*- coding: utf-8 -*-
"""Section skeleton detector.

For each section, strip every line to a word skeleton (punctuation removed,
Arabic diacritics removed), take every run of N consecutive words, and count how
many decans share that run. A section's number is the highest decan count found.

Usage: python3 qa_skel.py <part.json> [--n 4] [--max 8] [--json]
Exit 1 when any section exceeds --max.
"""
import json, os, re, sys, collections

AR_DIAC = re.compile(r"[\u064b-\u0652\u0670\u0640]")
STRIP = re.compile(r"[^\w\s\u0600-\u06ff]", re.U)

def skel(line, n):
    s = AR_DIAC.sub("", line)
    s = STRIP.sub(" ", s)
    w = [x for x in s.split() if x]
    return [" ".join(w[i:i+n]) for i in range(max(0, len(w)-n+1))]

MAX_SHARED = 8
BASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skel_baseline.json")
ORDER = ("traits","chals","boosts","life.work","life.love","life.pressure")

COLUMNS = ("m", "f")


def pick(node, g):
    """A line of one gender. Legacy files hold some slots as plain strings that
    serve both genders; those count for both columns."""
    if isinstance(node, dict):
        v = node.get(g)
        return v if isinstance(v, str) else ""
    return node if isinstance(node, str) else ""


SECTIONS = {
    "traits":  lambda d, g: [pick(i, g) for i in d["detail"]["traits"]],
    "chals":   lambda d, g: [pick(i, g) for i in d["detail"]["chals"]],
    "boosts":  lambda d, g: [pick(i, g) for i in d["detail"]["boosts"]],
    "life.work":     lambda d, g: [pick(d["detail"]["life"]["work"], g)],
    "life.love":     lambda d, g: [pick(d["detail"]["life"]["love"], g)],
    "life.pressure": lambda d, g: [pick(d["detail"]["life"]["pressure"], g)],
}

def measure(part, n=4, g="m"):
    out = {}
    for name, get in SECTIONS.items():
        owners = collections.defaultdict(set)
        for k, dec in part.items():
            for line in get(dec, g):
                for run in set(skel(line, n)):
                    owners[run].add(k)
        best = max(((len(v), r) for r, v in owners.items()), default=(0, ""))
        out[name] = {"count": best[0], "run": best[1]}
    return out

def top(part, n=3, k=3, g="m"):
    """Top k shared runs per section: [(decan count, run), ...], biggest first."""
    out = {}
    for name, get in SECTIONS.items():
        owners = collections.defaultdict(set)
        for key, dec in part.items():
            for line in get(dec, g):
                for run in set(skel(line, n)):
                    owners[run].add(key)
        best = sorted(((len(v), r) for r, v in owners.items()), reverse=True)[:k]
        out[name] = best
    return out


def top_mid(part, n=3, k=1, g="m"):
    """Most-shared runs that do NOT open the line - the stamp that hid in the body.

    A prefix check calls a year clean while every line ends the same way; this counts
    every run except the one starting at the first word.
    """
    out = {}
    for name, get in SECTIONS.items():
        owners = collections.defaultdict(set)
        for key, dec in part.items():
            for line in get(dec, g):
                runs = skel(line, n)
                # ignore runs that start on the first or second word: those are the opening
                for run in set(runs[2:]):
                    owners[run].add(key)
        best = sorted(((len(v), r) for r, v in owners.items()), reverse=True)[:k]
        out[name] = best
    return out


def load_base():
    try:
        with open(BASE_PATH, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}


def save_base(base):
    with open(BASE_PATH, "w", encoding="utf-8") as fh:
        json.dump(base, fh, ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == "__main__":
    path = sys.argv[1]
    n = 4; mx = 8; as_json = "--json" in sys.argv
    if "--n" in sys.argv: n = int(sys.argv[sys.argv.index("--n")+1])
    if "--max" in sys.argv: mx = int(sys.argv[sys.argv.index("--max")+1])
    part = json.load(open(path, encoding="utf-8"))
    res = measure(part, n)
    bad = [k for k, v in res.items() if v["count"] > mx]
    if as_json:
        print(json.dumps({"file": path, "n": n, "max": mx, "sections": res, "over": bad}, ensure_ascii=False))
    else:
        print("%s  (%d decans, %d-word runs, cap %d)" % (path, len(part), n, mx))
        for k in ("traits","chals","boosts","life.work","life.love","life.pressure"):
            v = res[k]
            flag = "  OVER" if v["count"] > mx else ""
            print("  %-14s %3d   %s%s" % (k, v["count"], v["run"], flag))
    sys.exit(1 if bad else 0)
