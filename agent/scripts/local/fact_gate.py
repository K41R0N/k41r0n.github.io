#!/usr/bin/env python3
"""Source-silence gate for the facts pass. Stdlib only, deterministic, no network.

The facts pass already maps every number and long quotation in a draft to a
verbatim source span (writing.py). It did not cover the claim "the source does
not say / address / mention X". A model asserted that kind of silence about a
source that did address the point (Spiral, 2026-11-30), so it is now a gate.

Rule: every sentence in the artifact that asserts source silence needs an
entry in the receipt's absence_claims:
  {draft_quote, source: "input:facts:N", absence_terms: [>=2 terms]}
and every term must be absent from the cited source text (case-insensitive,
punctuation-normalised). A term that appears in the source, an uncovered
silence sentence, a quote not in the artifact, or an unknown source blocks
the pass. A pass means the terms are absent from that text; it does not prove
the source is silent on the idea in other words.

check() returns a list of problems; empty means the gate passed.
"""
import re

SILENCE = [
    r"\b(?:the |this )?(?:source|essay|piece|notes?|draft|text)\s+(?:does not|doesn't|did not|didn't|has not|hasn't|never|fails to)\s+(?:say|said|state|mention|address|discuss|cover|explain|name|specify)\b",
    r"\b(?:not|never)\s+(?:addressed|mentioned|covered|stated|discussed)\s+(?:in|by)\s+the\s+(?:source|essay|piece|notes?)\b",
    r"\bthe source (?:is )?silent\b",
    r"\bsource has not said\b",
]
_RX = [re.compile(p, re.I) for p in SILENCE]


def _norm(t):
    t = t.lower().replace('\u2019', "'").replace('\u2018', "'")
    return re.sub(r'\s+', ' ', re.sub(r"[^a-z0-9' ]+", ' ', t)).strip()


def _sentences(t):
    return [s.strip() for s in re.split(r'(?<=[.?!])\s+|\n+', t) if s.strip()]


def silence_sentences(text):
    return [s for s in _sentences(text) if any(rx.search(s) for rx in _RX)]


def check(artifact_text, absence_claims, source_texts):
    problems = []
    claims = absence_claims or []
    if not isinstance(claims, list):
        return ['absence_claims must be a list']
    for s in silence_sentences(artifact_text):
        if not any(isinstance(c, dict) and isinstance(c.get('draft_quote'), str) and c['draft_quote'].strip()
                   and (s in c['draft_quote'] or c['draft_quote'] in s) for c in claims):
            problems.append(f'source-silence claim has no absence_claims entry: {s[:120]}')
    for i, c in enumerate(claims):
        if not isinstance(c, dict):
            problems.append(f'absence_claims[{i}] is not an object')
            continue
        q = c.get('draft_quote')
        if not isinstance(q, str) or q not in artifact_text:
            problems.append(f'absence_claims[{i}] draft_quote is not in the artifact')
        src = c.get('source')
        if src not in source_texts:
            problems.append(f'absence_claims[{i}] source is not a selected facts input: {src}')
            continue
        terms = c.get('absence_terms')
        if not isinstance(terms, list) or len({_norm(t) for t in terms if isinstance(t, str) and len(_norm(t)) >= 3}) < 2:
            problems.append(f'absence_claims[{i}] needs at least two distinct absence_terms of 3+ characters (name the idea in different words)')
            continue
        body = ' ' + _norm(source_texts[src]) + ' '
        for t in terms:
            if isinstance(t, str) and len(_norm(t)) >= 3 and f' {_norm(t)} ' in body:
                problems.append(f'absence_claims[{i}] term appears in the source, so the source is not silent: {t}')
    return problems
