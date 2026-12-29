#!/usr/bin/env python3
"""Register: is a trait line said TO the reader, or said about somebody?

Three definitions, because two counters disagreed on 1969 (verifier 12.9, builder 8.1) and on
1971 her traits (50.0 against 15.7) and the difference is what each one counts:

  ANYWHERE   a line with no second-person marker at all (you, your, yours, yourself).
  IMPERATIVE a line with no second-person marker that also does not open on a verb, i.e. it is
             not an instruction to the reader. A boost like "By Sunday, take the key off the
             ring" carries no "you" and is still addressed; counting it as unaddressed is what
             makes an all-detail figure run high.
  TRAITS     the stricter of the two, over the 396 trait lines only, which is the slot a reader
             hears as the year describing them.

The reconciliation on 1969: traits-only ANYWHERE is 7.6%, which is the builder's 8.1; all-detail
is higher because 108 of the 756 lines are boosts and most boosts are imperatives. The two counters
were measuring different slot sets, not disagreeing about the same lines.

usage: python3 tools/qa_register.py [app/content/en_m47.json ...]   (default: every year)
Exit 1 if any file's trait-slot IMPERATIVE share is above CAP.
"""
import json, glob, os, re, sys

YOU = re.compile(r"\b(you|your|yours|yourself)\b", re.I)
VERB = re.compile(r"^(?:[A-Z][a-z']+\s+)?(?:take|give|ask|say|tell|put|keep|walk|ring|write|call|book|pay|"
                  r"check|count|hold|leave|let|make|show|stand|sit|stop|start|watch|name|pick|set|send|"
                  r"bring|carry|open|close|shut|sign|read|listen|wait|work|go|do|use|move|hand|label|"
                  r"sort|fix|note|answer|decide|choose|find|look|turn|lock|weigh|load|mix|count)\b", re.I)
CAP = 20.0


def lines_of(D, g, secs=("traits",)):
    out = []
    for d in D:
        if not str(d).isdigit():
            continue
        det = D[d].get("detail") or {}
        for sec in secs:
            for it in (det.get(sec) or []):
                if isinstance(it, dict):
                    t = it.get(g)
                    if isinstance(t, str) and t.strip():
                        out.append(t)
    return out


def share(lines):
    n = len(lines)
    if not n:
        return 0, 0.0, 0.0
    no_you = sum(1 for x in lines if not YOU.search(x))
    prose = sum(1 for x in lines if not YOU.search(x) and not VERB.match(x.strip()))
    return n, 100.0 * no_you / n, 100.0 * prose / n


def main(argv):
    named = [a for a in argv[1:] if not a.startswith("--")]
    paths = named or sorted(glob.glob("app/content/en_m*.json"))
    over = []
    print("%-14s %-2s %5s %9s %9s %9s" % ("file", "g", "lines", "no-you", "prose", "all-detail"))
    for p in paths:
        D = json.load(open(p, encoding="utf-8"))
        for g in ("m", "f"):
            n, ny, pr = share(lines_of(D, g))
            alllines = lines_of(D, g, ("traits", "chals", "boosts"))
            _, ny_all, _ = share(alllines)
            flag = "  OVER" if pr > CAP else ""
            print("%-14s %-2s %5d %8.1f%% %8.1f%% %8.1f%%%s"
                  % (os.path.basename(p)[:-5], g, n, ny, pr, ny_all, flag))
            if pr > CAP:
                over.append((os.path.basename(p)[:-5], g, round(pr, 1)))
    print("")
    print("cap %.0f%% on the trait-slot prose share; over it: %d" % (CAP, len(over)))
    for o in over:
        print("  %s %s %.1f%%" % o)
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
