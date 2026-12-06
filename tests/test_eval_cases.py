import json
from pathlib import Path
import unittest

class EvaluationCorpusTests(unittest.TestCase):
    def test_unique_and_complete(self):
        cases=json.loads((Path(__file__).parent/'evaluations/cases.json').read_text())
        self.assertGreaterEqual(len(cases), 10)
        self.assertEqual(len({case['id'] for case in cases}), len(cases))
        for case in cases:
            self.assertTrue(case['prompt'] and case['must'] and case['fail'])
