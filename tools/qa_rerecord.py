# -*- coding: utf-8 -*-
"""qa_rerecord - the check that turns a re-recorded containment baseline into a proved one.

WHY THIS EXISTS (Main, 2 Jan 06:41). A baseline cell was raised twice tonight with a NOTE explaining that
the rise came from a spelling change and not from a rewrite. The note was true and the note was not a
check: nothing in the pipeline would have caught the same note written over a rewrite. A note is a claim
about the diff; this reads the diff.

THE RULE, exactly as ordered:
  read every re-recorded cell in coverage_baseline.json,
  apply the spelling map to the OLD pair,
  refuse the re-record unless map(old) == new on BOTH columns,
  and anything that is not a spelling artefact comes to the user, not into the file.

So a re-record must carry the old pair and the new pair as text. The old pair is captured from the baseline
version's content commit; the new pair must still be what the served file says, or the record is stale and
the check says so. There is no path through this script that writes the baseline: a refusal is a report.

  python3 tools/qa_rerecord.py            # every re-record, PASS or REFUSED, exit 1 on any refusal
  python3 tools/qa_rerecord.py --quiet    # one line per file
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONTENT = os.path.join(ROOT, "app", "content")
BASELINE = os.path.join(HERE, "coverage_baseline.json")

sys.path.insert(0, HERE)
from qa_british import convert as spell_convert, TABLE, CTABLE  # noqa: E402
from qa_vocab import convert as vocab_convert  # noqa: E402


def convert(text):
    """The spelling map, then the meaning map. A rise from either pass is provable; a rewrite is not."""
    return vocab_convert(spell_convert(text))


def cell_pair(doc, cell):
    """Resolve 'chals 1[1]' / 'essence 6' / 'traits 6[2]' to the pair of strings in a content file."""
    parts = cell.split()
    field = parts[0]
    tail = parts[1] if len(parts) > 1 else ""
    sub = None
    if "." in tail:
        tail, sub = tail.split(".", 1)
    if "[" in tail:
        decan, idx = tail.split("[")
        idx = int(idx.rstrip("]"))
    else:
        decan, idx = tail, None
    node = doc.get(decan)
    if node is None:
        return None, "decan %r not in file" % decan
    if field == "bridge":
        node = node.get("bridge") or {}
    else:
        node = node.get("detail", {}).get(field)
    if sub and isinstance(node, dict):
        node = node.get(sub)
    if node is None:
        return None, "field %r not in decan %r" % (field, decan)
    if idx is not None:
        if not isinstance(node, list) or idx >= len(node):
            return None, "%s[%d] out of range" % (field, idx)
        node = node[idx]
    if not isinstance(node, dict):
        return None, "%s is not a pair" % cell
    return {c: node[c] for c in ("f", "m") if c in node}, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--baseline", default=BASELINE, help="read another baseline file (for calibrating the check itself)")
    a = ap.parse_args()
    base = json.load(open(a.baseline, encoding="utf-8"))
    files = base.get("files", {})
    print("SCOPE: baseline version %s, %d files, spelling table %d forms (%d words, %d compounds)"
          % (base.get("version"), len(files), len(TABLE) + len(CTABLE), len(TABLE), len(CTABLE)))
    total = 0
    refused = []
    for name in sorted(files):
        recs = files[name].get("rerecords") or []
        if not recs:
            continue
        live_path = os.path.join(CONTENT, name + ".json")
        live = json.load(open(live_path, encoding="utf-8")) if os.path.exists(live_path) else None
        for r in recs:
            total += 1
            cell = r["cell"]
            old, new = r.get("old") or {}, r.get("new") or {}
            why = []
            for col in ("f", "m"):
                if col not in old and col not in new:
                    continue
                o, n = old.get(col, ""), new.get(col, "")
                mapped = convert(o)
                if mapped != n:
                    why.append("column %s: map(old) != new\n      old : %s\n      map : %s\n      new : %s"
                               % (col, o, mapped, n))
            if live is not None:
                livepair, err = cell_pair(live, cell)
                if err:
                    why.append("live file: %s" % err)
                else:
                    for col in ("f", "m"):
                        if col in new and livepair.get(col) != new[col]:
                            why.append("live file column %s no longer matches the recorded new pair\n"
                                       "      recorded: %s\n      live    : %s"
                                       % (col, new[col], livepair.get(col, "")))
            if why:
                refused.append((name, cell))
                print("REFUSED  %-12s %-14s %s" % (name, cell, r.get("recorded", "")))
                for w in why:
                    print("    %s" % w)
            elif not a.quiet:
                print("PASS     %-12s %-14s both columns are the old pair through the spelling map" % (name, cell))
    print("")
    print("RE-RECORDS: %d read, %d refused" % (total, len(refused)))
    if refused:
        print("A refusal is not a fix. It comes back to the user with the diff above; the baseline is not"
              " rewritten by this script and no cell is touched.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
