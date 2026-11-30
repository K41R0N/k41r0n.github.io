#!/usr/bin/env python3
"""Sentence-level flags for LLM writing patterns. Stdlib only, advisory, deterministic.

Patterns follow Wikipedia's "Signs of AI writing" (the list his deny list is tied
to, knowledge/decisions in the owner's memory; see knowledge/voice/refs). This
reports the exact sentences so a person can judge them. It is a flag, never
proof: his own 2022 pieces trip the same rules (1-3 hits each) because "not only
... but" is ordinary rhetoric, and a piece he read back as GPT-aided scored
zero. It never fails a draft and never certifies one (evals/contract.md rules 2, 11).

Usage: pattern_flags.py FILE...   (prints counts and flagged sentences; exit 0)
"""
import re
import sys

VOCAB = ("additionally boasts bolstered crucial delve emphasizing enduring garner intricate intricacies interplay "
         "landscape meticulously pivotal underscore underscores underscored underscoring tapestry testament vibrant "
         "enhance enhancing fostering foster highlighting showcasing leverage multifaceted prioritize quietly dependable "
         "echoed universally clearer").split()
ING = r"(?:highlighting|underscoring|emphasizing|ensuring|reflecting|symbolizing|contributing to|cultivating|fostering|encompassing|enhancing|showcasing)"
NEG = r"(?:isn't|aren't|wasn't|weren't|doesn't|don't|didn't|won't|it's not|that's not|this isn't)"
SENTENCE_PATTERNS = [
    ('negative-parallelism: not just/only X, but Y', r"\bnot (?:just|only|merely|simply)\b"),
    ('negative-parallelism: not X, but Y', r"\b" + NEG + r"\b[^.?!\n]{0,90}?[,;]?\s*\b(?:but|it's|it is|they're|instead)\b"),
    ('y-rather-than-x', r"\brather than\b"),
    ('copulative-avoidance', r"\b(?:serves as|stands as|acts as|functions as|marks a|remains a testament|is a testament)\b"),
    ('superficial-ing-tail', r",\s+" + ING + r"\b[^.?!]*[.?!]?$"),
    ('outline-conclusion', r"\b(?:despite (?:its|these|this|the)\b[^.]{0,60}challenges|faces (?:several|new|many) challenges|future outlook|future directions|the future of [^.]{0,40} lies)\b"),
    ('vague-attribution', r"\b(?:experts (?:say|argue|believe|agree)|many (?:argue|believe|experts|critics|researchers)|some (?:argue|say|believe)|studies (?:show|suggest|have shown)|critics (?:argue|say))\b"),
    ('em-dash', "\u2014"),
]
_SP = [(n, re.compile(rx, re.I)) for n, rx in SENTENCE_PATTERNS]
_VOC = re.compile(r"\b(" + "|".join(VOCAB) + r")\b", re.I)
_CROSS_FIRST = re.compile(r"\b(?:isn't|aren't|wasn't|weren't|doesn't|don't|didn't|not)\b", re.I)
_CROSS_SECOND = re.compile(r"\s*(?:It's|It is|That's|That is|They're|This is|The question is|Instead|Rather)\b")


def strip_front(text):
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end > 0:
            text = text[end + 4:]
    return text


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.?!])\s+|\n+', strip_front(text)) if s.strip()]


def flags(text):
    """Return a list of {pattern, sentence}. Order follows the text."""
    sents = sentences(text)
    out = []
    for i, s in enumerate(sents):
        for name, rx in _SP:
            if rx.search(s):
                out.append({'pattern': name, 'sentence': s})
        for m in _VOC.finditer(s):
            out.append({'pattern': 'ai-vocabulary: ' + m.group(1).lower(), 'sentence': s})
        if i + 1 < len(sents) and _CROSS_FIRST.search(s) and _CROSS_SECOND.match(sents[i + 1]):
            out.append({'pattern': 'negative-parallelism: not X. It is Y (across sentences)', 'sentence': s + ' || ' + sents[i + 1]})
    return out


def summary(items):
    counts = {}
    for f in items:
        counts[f['pattern'].split(':')[0]] = counts.get(f['pattern'].split(':')[0], 0) + 1
    return counts


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 64
    for path in argv[1:]:
        items = flags(open(path, encoding='utf-8').read())
        print(f'== {path}: {len(items)} flags {summary(items)}')
        for f in items:
            print(f"  [{f['pattern']}] {f['sentence'][:240]}")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
