#!/usr/bin/env python3
"""qa_scene - does the column have a world in it, or only a shape?

The 1977 candidate passed every counter with a male column that had no scene: 95 sentences
in his 108 life cells opened "Somebody" or "Nobody", and not one named person appeared.
Hers had Renate, Sana and Fady, a bench, a basin and a lease. Nothing in the battery read
for that, so this does.

Three counts per column per year, never per file, because his and hers fail differently:
  people   distinct capitalised names used mid-sentence and not after a place preposition
  places   distinct capitalised names after in/at/to/from/near/round/outside/inside
  somebody sentences opening "Somebody" or "Nobody" (the subject a writer reaches for
           when there is no scene to put there)

A column can have places and no people (a diorama) or people and no rooms (a list of
names); those are different faults, so they are counted apart.

This is a REPORT. It exits 0 always. Nothing blocks on it until Main has seen the
distribution across the served years.

usage: python3 tools/qa_scene.py [FILE ...]   (default: every served en year)
"""
import glob, json, os, re, sys

STOP = set("""i monday tuesday wednesday thursday friday saturday sunday january february march
april may june july august september october november december christmas easter ramadan eid
god sir madam mr mrs ms dr english arabic egypt cairo giza nile""".split())
PLACE_PREP = set("in at to from near round around outside inside into through past behind".split())
SECTIONS = (("traits", 11), ("chals", 7), ("boosts", 3),
            ("life.work", 1), ("life.love", 1), ("life.pressure", 1))
EXTRA = ("image", "essence", "step")


def cells(D, g):
    out = []
    for dec in [k for k in D if str(k).isdigit()]:
        det = D[dec].get("detail") or {}
        for sec, n in SECTIONS:
            if sec.startswith("life."):
                v = (det.get("life") or {}).get(sec.split(".")[1]) or {}
                t = v.get(g) if isinstance(v, dict) else v
                if isinstance(t, str):
                    out.append(t)
            else:
                for it in (det.get(sec) or [])[:n]:
                    if isinstance(it, dict) and isinstance(it.get(g), str):
                        out.append(it[g])
        for sec in EXTRA:
            v = det.get(sec) or {}
            if isinstance(v, dict) and isinstance(v.get(g), str):
                out.append(v[g])
    return out


def scene(texts):
    people, places, somebody = set(), set(), 0
    for t in texts:
        for s in re.split(r'(?<=[.!?])\s+', t):
            w = re.findall(r"[A-Za-z']+", s)
            if not w:
                continue
            if re.match(r'^(Somebody|Nobody)\b', s.strip()):
                somebody += 1
            for i, tok in enumerate(w[1:], start=1):
                if not tok[:1].isupper() or tok.lower() in STOP or tok.isupper():
                    continue
                prev = w[i - 1].lower()
                (places if prev in PLACE_PREP else people).add(tok)
    return len(people), len(places), somebody


def main(argv):
    paths = [a for a in argv[1:] if not a.startswith('-')]
    if not paths:
        paths = sorted(glob.glob(os.path.join('app', 'content', 'en_m*.json')))
    print("%-16s %-22s %-22s" % ("file", "his people/places/somebody", "her people/places/somebody"))
    for p in paths:
        try:
            D = json.load(open(p, encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            continue
        if len([k for k in D if str(k).isdigit()]) != 36:
            continue
        m = scene(cells(D, 'm'))
        f = scene(cells(D, 'f'))
        print("%-16s %5d %5d %5d          %5d %5d %5d"
              % (os.path.basename(p)[:-5], m[0], m[1], m[2], f[0], f[1], f[2]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
