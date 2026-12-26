"""Print one reading the way a person reads it, with word counts per line.

usage: review.py <lang> <cycle> <decan> [--words]
       review.py dates <key> <lang>
"""
import sys

import common
import rules


def dump(block, gender, show_words):
    order = [("name", block.get("name")), ("bridge", block.get("bridge"))]
    d = block.get("detail") or {}
    order.append(("image", d.get("image")))
    order.append(("traits", [t.get(gender) for t in (d.get("traits") or [])]))
    order.append(("chals", [t.get(gender) for t in (d.get("chals") or [])]))
    order.append(("boosts", [t.get(gender) for t in (d.get("boosts") or [])]))
    order.append(("life", [(d.get("life") or {}).get(k, {}).get(gender) for k in ("work", "love", "pressure")]))
    for field in ("themes", "chalThemes"):
        names = [((g.get("name") or {}).get(gender), g.get("items")) for g in (d.get(field) or [])]
        order.append((field, [str(n) for n in names]))
    order.append(("essence", d.get("essence")))
    order.append(("step", d.get("step")))

    for label, node in order:
        if node is None:
            continue
        if isinstance(node, dict):
            node = node.get(gender)
        if isinstance(node, str):
            node = [node]
        if isinstance(node, list) and node and isinstance(node[0], list):
            node = [x for sub in node for x in sub]
        print("[%s]" % label)
        for item in node:
            if item is None:
                continue
            lines = common.text_lines(item)
            for ln in lines:
                if show_words:
                    print("  %2d  %s" % (rules.word_count(ln), ln))
                else:
                    print("  " + ln)
        print()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show = "--words" in sys.argv
    if args[0] == "dates":
        key, lang = args[1], args[2]
        entry = common.load_dates()[key]
        genders = ["m", "f"] if entry.get("gender") == "both" else [entry["gender"]]
        for g in genders:
            print("===== %s %s %s" % (key, lang, g))
            dump(entry[lang], g, show)
        return 0
    lang, cycle, decan = args[0], int(args[1]), args[2]
    block = common.load_content(lang, cycle)[decan]
    for g in ("m", "f"):
        print("===== %s_m%d decan %s %s" % (lang, cycle, decan, g))
        dump(block, g, show)
    return 0


if __name__ == "__main__":
    sys.exit(main())
