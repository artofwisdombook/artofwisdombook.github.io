# -*- coding: utf-8 -*-
"""lifetrait - does a life cell restate one of her own trait lines?

The mean of maxima hides the fault. On 1 Jan cycle 44 was cleared by three agents, the reader's own count
on the file was 5, and the lane's was 14: a cell that restates one of her eleven traits scores about 0.09
across the mean because ten of the eleven do not match, so a mean of 0.16 reads clean while fourteen cells
sit at 0.40 or above. So both numbers are printed, per register: the MEAN of each cell's best match against
her eleven traits, and the COUNT of cells at or above 0.40.

The cut is the standard one (qa_copydice.words and dice), Arabic through common.words_ar. A cell is
compared with the eleven trait lines of the same column in the same decan - her life cell against her
traits, his against his. Reported, never blocking: a life cell may legitimately echo a trait, and the
judgment belongs to the reader.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_copydice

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
        for slot in SLOTS:
            got = life.get(slot)
            text = got.get("f") if isinstance(got, dict) else ""
            if not isinstance(text, str) or not text.strip():
                continue
            mine = qa_copydice.words(text, lang)
            best, at = 0.0, -1
            for j, t in enumerate(traits):
                other = t.get("f") if isinstance(t, dict) else ""
                d = qa_copydice.dice(mine, qa_copydice.words(other or "", lang))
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
