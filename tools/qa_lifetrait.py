# -*- coding: utf-8 -*-
"""lifetrait - does a life cell restate one of her own trait lines?

The mean of maxima hides the fault. On 1 Jan cycle 44 was cleared by three agents, the reader's own count
on the file was 5, and the lane's was 14: a cell that restates one of her eleven traits scores about 0.09
across the mean because ten of the eleven do not match, so a mean of 0.16 reads clean while fourteen cells
sit at 0.40 or above. So both numbers are printed, per register: the MEAN of each cell's best match against
her eleven traits, and the COUNT of cells at or above 0.40.

THE CUT IS THE STRICT ONE (Main, 1 Jan 15:00). Every token of two letters or more, no prefix or suffix
stripping. The lenient cut (qa_copydice.words, three letters or more, Arabic stemming) reads arz_m49's boosts at
8 of 108 over 0.60 where the strict cut reads 0, and its worst 0.77 against 0.59 - the stemming makes two
different sentences look like one. The strict number is the one Main measures and the one that agrees with the
reader. A cell is
compared with the eleven trait lines of the same column in the same decan - her life cell against her
traits, his against his. Reported, never blocking: a life cell may legitimately echo a trait, and the
judgment belongs to the reader.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_copydice, qa_leafdice

THRESHOLD = 0.40
# THE CEILING IS 0.60, NOT 0.50 (Main, 1 Jan 11:47). Between 0.40 and 0.60 is shared subject matter on a card
# about one person: gating that would keep a register off the site for being coherent. Above 0.60, every cell
# Main opened on the en_m06 merge was a sentence lifted whole from the life cell of the same decan - "You meet a
# tight week with a plan for next year" as both the trait and the first sentence of the pressure cell. So 0.60
# blocks and 0.40 reports. The 0.40 count is still printed every time, because the mean hides the fault.
CEILING = 0.60
SLOTS = ("work", "love", "pressure")


def measure(data, lang):
    """{"mean": m, "over": n, "cells": n, "worst": [(dice, decan, slot, trait index)]}"""
    best_all = []
    for i in range(36):
        dec = data.get(str(i)) or data.get(i) or {}
        det = dec.get("detail") or {}
        traits = det.get("traits") or []
        life = det.get("life") or {}
        # ESSENCE IS A SLOT HERE TOO (Main, 1 Jan 14:58). d30's essence on arz_m49 was trait[0] with the middle
        # swapped - the reader meets the same sentence under her name and again three lines down - and no measure
        # in the gate looked at essence against her own traits. Same measure, same ceiling, one more line.
        for slot in SLOTS + ("essence",):
            got = det.get("essence") if slot == "essence" else life.get(slot)
            text = got.get("f") if isinstance(got, dict) else ""
            if not isinstance(text, str) or not text.strip():
                continue
            mine = qa_leafdice.words_strict(text, lang)
            best, at = 0.0, -1
            for j, t in enumerate(traits):
                other = t.get("f") if isinstance(t, dict) else ""
                d = qa_copydice.dice(mine, qa_leafdice.words_strict(other or "", lang))
                if d > best:
                    best, at = d, j
            best_all.append((round(best, 4), i, slot, at))
    if not best_all:
        return None
    vals = [b[0] for b in best_all]
    # per cell, so the ceiling can tell a pre-existing echo from one the change introduced
    cellmap = {"%d|%s" % (b[1], b[2]): b[0] for b in best_all}
    return {"mean": sum(vals) / len(vals), "over": sum(1 for v in vals if v >= THRESHOLD),
            "cells": len(vals), "worst": sorted(best_all, reverse=True)[:5], "cellmap": cellmap}


# EVERY LEAF TYPE AGAINST HER OWN TRAITS (Main, 1 Jan 14:59). The her-against-his row finds the COPY fault; this
# row finds the SHAPE fault, and they are different questions. A boost is defined as "3 concrete acts for this
# week" and a trait is a quality, so a boost that restates a trait is not a copy - it is a boost that is not an
# act. The dice is only the detector; the verdict is "is this something she does this week, or a statement about
# her". The m49 lane measured boosts 49 of 108 at or above 0.60 against her own traits, chals 4, bridge 2, life
# 0, essence 0, step 0 - boosts are the outlier in every register, because a boost written beside a trait list
# drifts into summarising it.
LEAF_TYPES = ("traits", "chals", "boosts", "life", "step", "bridge", "essence")
_ACT_STOP = set("""a an the this that these those it he she they we i you your his her their our my nobody no one
nothing not never there here what when if and but so then because as at in on for with without some any every
each all one both most few many is are was were been being has had will would can could""".split())


def _leaf_cells(dec, kind):
    det = dec.get("detail") or {}
    if kind in ("traits", "chals", "boosts"):
        for t in det.get(kind) or []:
            yield (t or {}).get("f") or ""
    elif kind == "life":
        life = det.get("life") or {}
        for slot in SLOTS:
            node = life.get(slot) or {}
            yield (node or {}).get("f") or ""
    elif kind in ("step", "essence"):
        yield ((det.get(kind) or {}).get("f")) or ""
    elif kind == "bridge":
        yield ((dec.get("bridge") or {}).get("f")) or ""


def _opens_on_act(text):
    import re
    s = (text or "").strip()
    if not s:
        return False
    last = re.split(r"(?<=[.!?])\s+", s)[-1]
    w = re.findall(r"[A-Za-z']+", last.lower())
    return bool(w) and w[0] not in _ACT_STOP


def measure_all(data, lang):
    """Per leaf type, her cells against the nearest of her eleven traits in the same decan. For boosts also the
    count of those cells that do not open on an act, which is the shape verdict rather than the copy verdict."""
    out = {}
    for i in range(36):
        dec = data.get(str(i)) or data.get(i) or {}
        traits = (dec.get("detail") or {}).get("traits") or []
        if not traits:
            continue
        for kind in LEAF_TYPES:
            if kind == "traits":
                continue
            for text in _leaf_cells(dec, kind):
                if not isinstance(text, str) or not text.strip():
                    continue
                mine = qa_leafdice.words_strict(text, lang)
                best = 0.0
                for t in traits:
                    d = qa_copydice.dice(mine, qa_leafdice.words_strict((t or {}).get("f") or "", lang))
                    if d > best:
                        best = d
                row = out.setdefault(kind, {"n": 0, "over": 0, "notact": 0, "worst": 0.0})
                row["n"] += 1
                if best >= CEILING:
                    row["over"] += 1
                    if kind == "boosts" and not _opens_on_act(text):
                        row["notact"] += 1
                if best > row["worst"]:
                    row["worst"] = best
    return out
