"""Offline checks for the approved illustrative Spanish reference."""
import hashlib
import re
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent


class WeeklyListReview(unittest.TestCase):
    def test_reference_bytes(self):
        copy = HERE / 'weekly-list-review-es.md'
        expected = (HERE / 'weekly-list-review-es.sha256').read_text().strip()
        self.assertEqual(hashlib.sha256(copy.read_bytes()).hexdigest(), expected)

    def test_same_example_gives_checks_and_roles_at_all_levels(self):
        copy = (HERE / 'weekly-list-review-es.md').read_text(encoding='utf-8')
        self.assertIn('la revisión semanal de una lista', copy)
        self.assertIn('Es un ejemplo, no un resultado medido.', copy)
        sections = re.split(r'^### D([1-5]) · ', copy, flags=re.M)
        self.assertEqual(sections[1::2], list('12345'))
        for level, section in zip(sections[1::2], sections[2::2]):
            with self.subTest(level=level):
                self.assertEqual(section.count('**Qué comprobar:**'), 1)
                self.assertEqual(section.count('**Quién hace qué:**'), 1)
        self.assertEqual(re.findall(r'^\*\*(Antes|Durante|Después): ([^*]+)\.\*\*', copy, re.M), [
            ('Antes', 'Planear · Detectar riesgos · Preparar'),
            ('Durante', 'Actuar'),
            ('Después', 'Responder · Verificar · Medir'),
        ])
