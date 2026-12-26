"""Gate: dates.json integrity and coverage.

Checks every exact-date reading: key format and a real calendar date, a valid
gender, only known languages, and a complete name/bridge/detail block with the
genders the entry claims. Prints per-date language coverage.
"""
import re
import sys

import common

KEY = re.compile(r"^(\d{1,2})-(\d{1,2})-(\d{4})$")
LANGS = ("arz", "ar", "en")


def block_ok(block, genders):
    problems = []
    for field in ("name", "bridge"):
        if not isinstance(block.get(field), dict):
            problems.append("missing %s" % field)
            continue
        for g in genders:
            if not isinstance(block[field].get(g), str) or not block[field][g].strip():
                problems.append("%s.%s empty" % (field, g))
    d = block.get("detail")
    if not isinstance(d, dict):
        problems.append("missing detail")
        return problems
    for field in common.DETAIL_FIELDS:
        if field not in d:
            problems.append("detail.%s missing" % field)
    for field in ("image", "essence", "step"):
        v = d.get(field) or {}
        for g in genders:
            if not isinstance(v.get(g), str) or not v[g].strip():
                problems.append("detail.%s.%s empty" % (field, g))
    for field in ("traits", "chals", "boosts"):
        for i, item in enumerate(d.get(field) or []):
            for g in genders:
                if not item.get(g):
                    problems.append("detail.%s[%d].%s empty" % (field, i, g))
    for field in ("work", "love", "pressure"):
        v = (d.get("life") or {}).get(field) or {}
        for g in genders:
            if not isinstance(v.get(g), str) or not v[g].strip():
                problems.append("detail.life.%s.%s empty" % (field, g))
    for field in ("themes", "chalThemes"):
        groups = d.get(field) or []
        if len(groups) != 3:
            problems.append("detail.%s has %d groups" % (field, len(groups)))
        for i, grp in enumerate(groups):
            nm = grp.get("name") or {}
            for g in genders:
                if not isinstance(nm.get(g), str) or not nm[g].strip():
                    problems.append("detail.%s[%d].name.%s empty" % (field, i, g))
            if not grp.get("items"):
                problems.append("detail.%s[%d].items empty" % (field, i))
    return problems


def main():
    dates = common.load_dates()
    problems = []
    cover = []
    for key, entry in sorted(dates.items()):
        m = KEY.match(key)
        if not m:
            problems.append("%s: key is not d-m-yyyy" % key)
            continue
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            problems.append("%s: impossible day/month" % key)
        gender = entry.get("gender")
        if gender not in ("m", "f", "both"):
            problems.append("%s: gender %r" % (key, gender))
            continue
        genders = ["m", "f"] if gender == "both" else [gender]
        langs = [k for k in entry if k != "gender"]
        bad = [k for k in langs if k not in LANGS]
        if bad:
            problems.append("%s: unknown language keys %s" % (key, bad))
        cover.append((key, gender, langs))
        for lang in langs:
            if lang in LANGS:
                for p in block_ok(entry[lang], genders):
                    problems.append("%s/%s: %s" % (key, lang, p))

    print("dates: %d entries" % len(dates))
    counts = {l: sum(1 for _, _, ls in cover if l in ls) for l in LANGS}
    print("coverage: " + ", ".join("%s %d" % (l, counts[l]) for l in LANGS))
    for key, gender, langs in cover:
        missing = [l for l in LANGS if l not in langs]
        if missing:
            print("  %s (%s): missing %s" % (key, gender, ",".join(missing)))
    for p in problems:
        print("PROBLEM " + p)
    print("qa_dates: %d problems" % len(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
