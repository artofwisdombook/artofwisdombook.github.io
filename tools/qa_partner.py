# -*- coding: utf-8 -*-
"""partner - who the love cell names.

Cycle 48 names a partner in none of its 36 love cells in any register - family in 31, a stranger in 5 -
and cycle 09 does the same. That is the cycle's subject leaking into the love slot rather than a lane
fault, but a reader who opens her love card and meets her mother eight times should hear it from the
gate rather than from two agents noticing by hand.

Per column of 36 love cells, counts how many name a partner, how many name family, how many name a
stranger, and how many name nobody. Reported only, never blocking: the fault is not "no partner", it is
a love column whose subject is somewhere else, and that is a judgment the number makes visible.

The lists are narrow on purpose. A cell naming nobody is normal (a scene can carry the move without a
person in it); what is worth printing is a column where the partner count is zero and family is not.
"""
import re

EN_PARTNER = r"\b(husband|wife|spouse|partner|lover|boyfriend|girlfriend|fianc[eé]|fiancee|beloved)\b"
EN_FAMILY = (r"\b(mother|father|mum|mom|dad|sister|brother|aunt|uncle|cousin|son|daughter|grandmother|"
             r"grandfather|grandma|grandpa|nephew|niece|family|parents|in-law|mother-in-law|father-in-law|"
             r"sister-in-law|brother-in-law)\b")
EN_STRANGER = r"\b(stranger|neighbour|neighbor|taxi driver|the driver|a man you|a woman you|shopkeeper)\b"

AR_PARTNER = r"(زوجك|زوجها|زوجي|الزوج|جوزك|جوزها|جوزي|الجوز|شريكك|شريكها|حبيبك|حبيبها|خطيبك|خطيبها)"
AR_FAMILY = (r"(أمك|أمها|امك|امها|أبوك|أبوها|ابوك|ابوها|أخوك|أخوها|اخوك|اخوها|أختك|أختها|اختك|اختها|"
             r"خالتك|خالتها|عمتك|عمتها|خالك|خالها|عمك|عمها|جدتك|جدتها|جدك|جده|ابنك|ابنتك|بنتك|ابنها|"
             r"أهلك|اهلك|أهلها|عيلتك|عيلتها|عائلتك)")
AR_STRANGER = r"(غريب|غريبة|جيرانك|جارك|جارها|سواق|السواق|حد غريب)"

BUCKETS = (("partner", {"en": EN_PARTNER, "ar": AR_PARTNER, "arz": AR_PARTNER}),
           ("family", {"en": EN_FAMILY, "ar": AR_FAMILY, "arz": AR_FAMILY}),
           ("stranger", {"en": EN_STRANGER, "ar": AR_STRANGER, "arz": AR_STRANGER}))


def classify(text, lang):
    for name, pats in BUCKETS:
        if re.search(pats.get(lang, pats["en"]), text or "", re.I):
            return name
    return "none"


def measure(data, lang):
    """{column: {partner, family, stranger, none, cells}}"""
    out = {}
    for g in ("m", "f"):
        counts = {"partner": 0, "family": 0, "stranger": 0, "none": 0, "cells": 0}
        for i in range(36):
            dec = data.get(str(i)) or data.get(i) or {}
            life = (dec.get("detail") or {}).get("life") or {}
            got = life.get("love")
            text = got.get(g) if isinstance(got, dict) else ""
            if not isinstance(text, str) or not text.strip():
                continue
            counts["cells"] += 1
            counts[classify(text, lang)] += 1
        out[g] = counts
    return out
