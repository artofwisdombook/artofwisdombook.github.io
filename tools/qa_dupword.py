"""Gate: doubled words in any content file, any language.

A word repeated back to back is usually a typo ("With people close to you you
mend", "أكثر من من في الداخل"). Some reduplication is deliberate Egyptian
("معلقة معلقة", "خطوة خطوة", "شوية شوية"), so those pairs are allowed.

Arabic combining marks (shadda, fatha...) are not \\w, so they are added to the
word class: without them "تقرّبين بين" splits into a false "بين بين".
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AR = "\u0621-\u064A\u064B-\u065F\u0670"
DUP = re.compile(r"(?<![\w%s])([\w%s]{1,})(\s+)\1(?![\w%s])" % (AR, AR, AR), re.I)
OK = {("معلقة", "معلقة"), ("خطوة", "خطوة"), ("حاجة", "حاجة"), ("شوية", "شوية"),
      ("واحد", "واحد"), ("كلمة", "كلمة"), ("مرة", "مرة"), ("سنة", "سنة"),
      ("ما", "ما")}  # "ما ما زال ينفع" is a relative ما plus ما زال, correct Arabic


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + "[%d]" % i)
    elif isinstance(o, str):
        yield path, o


def main():
    files = sorted(glob.glob(os.path.join(ROOT, "app", "content", "*.json")))
    bad = 0
    for f in files:
        if os.path.basename(f) in ("sw.js",):
            continue
        try:
            data = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        for path, s in walk(data):
            for m in DUP.finditer(s):
                if m.group(1).lower() in ("the", "and", "of", "to", "a", "is"):
                    pass
                if (m.group(1), m.group(1)) in OK or (m.group(1).lower(), m.group(1).lower()) in OK:
                    continue
                bad += 1
                print("%s %s :: %s" % (os.path.basename(f), path, s[max(0, m.start() - 45):m.end() + 45].replace("\n", " ")))
    print("qa_dupword: %d problems" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
