# -*- coding: utf-8 -*-
"""Frame inventory across the whole tree, both columns, per year.

For each live year and each column (m, f) it reports:
  no-address  lines with no second-person marker (English only; Arabic carries the
              person on the verb and the suffix, so a regex cannot count it honestly)
  label-mid   lines carrying a known section label anywhere except position 0
  top frames  the three most-shared 3-word runs in that column, with how many of
              the 36 decans carry them

and then lists every 3-word frame carried by six or more decans, with the files and
columns that carry it, so a habit borrowed across years is visible in one place.

usage: python3 tools/qa_inventory.py [--served] [--dir DIR] [--out FILE]
       --served fetches https://artofwisdombook.github.io/app/content/ (the published
       tree); otherwise it reads app/content from the clone.
"""
import argparse, collections, json, os, re, sys, urllib.request

LABELS = ("at work", "at home", "in love", "under pressure", "at the workplace",
          "with people close", "with the people you", "close to home",
          "at the family table", "in the shared house", "when the pressure",
          "في العمل", "في البيت", "في الحب", "تحت الضغط", "لما الضغط",
          "حين يزيد الضغط", "مع القريب", "مع اللي قريب", "مع الناس القريبين")
YOU = re.compile(r"\byou\b|\byour\b|\byours\b|\byourself\b|\byou're\b", re.I)
BASE = "https://artofwisdombook.github.io/app/content/"
MIN_SHARED = 6


def pick(node, g):
    if isinstance(node, dict):
        v = node.get(g)
        return v if isinstance(v, str) else ""
    return node if isinstance(node, str) else ""


def slots(block, g):
    out = [pick(block["name"], g), pick(block["detail"]["image"], g)]
    for key in ("traits", "chals", "boosts"):
        out += [pick(e, g) for e in block["detail"][key]]
    for key in ("work", "love", "pressure"):
        out.append(pick(block["detail"]["life"][key], g))
    out.append(pick(block["detail"]["essence"], g))
    out.append(pick(block["detail"]["step"], g))
    return [x for x in out if x.strip()]


def load(lang, year, served, folder, version):
    if served:
        url = "%s%s_m%02d.json?cb=inventory-%s" % (BASE, lang, year, version)
        return json.loads(urllib.request.urlopen(url, timeout=25).read())
    return json.load(open(os.path.join(folder, "%s_m%02d.json" % (lang, year)), encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--served", action="store_true")
    ap.add_argument("--dir", default="app/content")
    ap.add_argument("--out", default="/downloads/aow_frame_inventory.md")
    ap.add_argument("--version", default="", help="cache-buster label for --served")
    args = ap.parse_args()

    rows, frames = [], collections.defaultdict(list)
    for lang in ("arz", "ar", "en"):
        for year in range(7, 28):
            data = load(lang, year, args.served, args.dir, args.version or "x")
            for g in ("m", "f"):
                lines = []
                for k in sorted(data.keys(), key=int):
                    lines += slots(data[k], g)
                no_you = None if lang != "en" else sum(1 for x in lines if not YOU.search(x))
                label_mid = sum(1 for x in lines
                                if any(x.lower().find(lab) > 0 for lab in LABELS))
                counts = collections.Counter(" ".join(x.split()[:3]) for x in lines)
                rows.append((lang, year, g, len(lines), no_you, label_mid,
                             counts.most_common(3)))
                for run, n in counts.items():
                    if n >= MIN_SHARED:
                        frames[run].append(("%s_m%02d.%s" % (lang, year, g), n))

    where = ("the published tree at %s" % (args.version or "the site")) if args.served else args.dir
    out = ["# Frame inventory - %s" % where, "",
           "36 decans x 28 slots per column (name, image, 11 traits, 7 chals, 3 boosts,",
           "life work/love/pressure, essence, step) = 1,008 lines per column per year.", "",
           "- **no-address**: lines with no second-person marker. English only (n/a elsewhere).",
           "- **label-mid**: lines carrying a section label anywhere except position 0.",
           "- **top frames**: the three most-shared 3-word runs, with the number of the 36 decans", "",
           "## Per year, per column", "",
           "| file | col | lines | no-address | label-mid | top frame | 2nd | 3rd |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for lang, year, g, n, no_you, label_mid, top in rows:
        ny = "n/a" if no_you is None else "%d (%d%%)" % (no_you, round(100.0 * no_you / n))
        cells = ["%dx `%s`" % (cnt, run) for run, cnt in top] + [""] * 3
        out.append("| %s_m%02d | %s | %d | %s | %d | %s | %s | %s |"
                   % (lang, year, g, n, ny, label_mid, cells[0], cells[1], cells[2]))
    out += ["", "## Frames carried by %d or more decans, and where they appear" % MIN_SHARED, ""]
    multi = [r for r in frames if len({f.split(".")[0] for f, _ in frames[r]}) >= 2]
    for run in sorted(multi, key=lambda r: (-max(n for _, n in frames[r]), r)):
        out.append("- `%s` - %s" % (run, ", ".join("%s %d" % (f, n) for f, n in sorted(frames[run]))))
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("%d rows, %d phrases carried by %d+ decans in two or more files -> %s"
          % (len(rows), len(multi), MIN_SHARED, args.out))


if __name__ == "__main__":
    main()
