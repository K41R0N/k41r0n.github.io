"""Tests for fact_gate, pattern_flags and gold_set_check. Fixtures are invented and generic.
Run: python3 -m unittest discover -s agent/evals/writing -v
"""
import json, shutil, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/local'))
sys.path.insert(0, str(ROOT / 'scripts/local/voice'))
import fact_gate as fg
import pattern_flags as pf
import gold_set_check as gs

SRC = {'input:facts:1': 'The pilot ran for six weeks and the team reported lower costs after the switch.'}


class FactGate(unittest.TestCase):
    def test_no_silence_claim_passes(self):
        self.assertEqual(fg.check('The pilot ran six weeks.', [], SRC), [])

    def test_uncovered_silence_blocks(self):
        self.assertTrue(fg.check('The source does not say who paid.', [], SRC))

    def test_covered_silence_passes(self):
        c = [{'draft_quote': 'The source does not say who paid.', 'source': 'input:facts:1', 'absence_terms': ['funding', 'paid for']}]
        self.assertEqual(fg.check('The source does not say who paid.', c, SRC), [])

    def test_false_silence_blocks(self):
        c = [{'draft_quote': 'The source does not mention costs.', 'source': 'input:facts:1', 'absence_terms': ['costs', 'budget']}]
        self.assertTrue(any('appears in the source' in p for p in fg.check('The source does not mention costs.', c, SRC)))

    def test_one_term_blocks_and_bad_source_blocks(self):
        a = 'The source does not say who paid.'
        self.assertTrue(fg.check(a, [{'draft_quote': a, 'source': 'input:facts:1', 'absence_terms': ['funding']}], SRC))
        self.assertTrue(fg.check(a, [{'draft_quote': a, 'source': 'input:facts:9', 'absence_terms': ['funding', 'grant']}], SRC))

    def test_quote_not_in_artifact_blocks(self):
        c = [{'draft_quote': 'invented', 'source': 'input:facts:1', 'absence_terms': ['funding', 'grant']}]
        self.assertTrue(fg.check('Plain text.', c, SRC))


class PatternFlags(unittest.TestCase):
    def test_flags_and_advisory(self):
        t = "It's not only fast but also cheap. The tool serves as a bridge, highlighting the gap. We shipped it."
        names = [f['pattern'] for f in pf.flags(t)]
        self.assertTrue(any(n.startswith('negative-parallelism') for n in names))
        self.assertIn('copulative-avoidance', names)
        self.assertIn('superficial-ing-tail', names)

    def test_clean_text_and_frontmatter(self):
        self.assertEqual(pf.flags('---\ntitle: not only a test but more\n---\nWe shipped it on Friday.'), [])


class GoldSet(unittest.TestCase):
    def test_repo_manifest_valid(self):
        self.assertEqual(gs.check(), [])

    def test_hash_mismatch_and_holdout_detected(self):
        d = Path(tempfile.mkdtemp())
        try:
            m = json.loads((ROOT / 'knowledge/voice/gold-set.json').read_text())
            e = m['entries'][0]
            (d / Path(e['path']).parent).mkdir(parents=True)
            (d / e['path']).write_text('changed')
            self.assertTrue(any('mismatch' in x for x in gs.check(ROOT / 'knowledge/voice/gold-set.json', root=d)))
            m['holdout'] = ['x']
            (d / 'm.json').write_text(json.dumps(m))
            self.assertTrue(any('holdout' in x for x in gs.check(d / 'm.json', root=d)))
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
