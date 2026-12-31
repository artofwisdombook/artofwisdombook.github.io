# -*- coding: utf-8 -*-
"""lifeprint - the content fingerprint of the 108 her-life cells.

A file sha cannot travel between agents: JSON is re-serialised in transit, so the same content arrives
with a different hash and a lane's sha claim cannot be checked by anyone else. The reader's method on
1 Jan proved the way round it: hash the content, not the file. Take her three life cells for every decan
in decan order, work then love then pressure, join with newlines, sha256.

  sha256("\\n".join(her life.work, life.love, life.pressure for decans 0..35))

The build prints it for every file it gates, so a claim about what a lane changed is checkable by anyone
holding the file, and a substitution test - swap the cells you think changed and re-hash - answers whether
two copies differ in content or only in serialisation.
"""
import hashlib

SLOTS = ("work", "love", "pressure")


def cells(data):
    out = []
    for i in range(36):
        dec = data.get(str(i)) or data.get(i) or {}
        life = (dec.get("detail") or {}).get("life") or {}
        for slot in SLOTS:
            got = life.get(slot)
            text = got.get("f") if isinstance(got, dict) else ""
            out.append(text if isinstance(text, str) else "")
    return out


def fingerprint(data):
    return hashlib.sha256("\n".join(cells(data)).encode("utf-8")).hexdigest()
