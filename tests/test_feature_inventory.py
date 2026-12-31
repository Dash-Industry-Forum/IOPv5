#!/usr/bin/env python3
"""Invariants of the Part 13 feature inventory and its coverage matrix.

The generator docs/editor-candidate/feature-inventory-review.py curates the feature records
and writes the review table, the Part 13 clauses and the feature coverage matrix. These tests
check that

* every feature has exactly one assignment (part, external, unsupported, future) with the
  fields it needs (home anchor, external specification, target, rationale);
* the support status fits the assignment;
* the coverage verdicts and assignments add up to the number of features, in the CSV and in
  the counts of the generated summary;
* the identifiers of the matrix are known requirements and Part 12 statements;
* the assignment check rejects a record without an assignment;
* the generated files are up to date (the generator's --check).

Usage:
    python tests/test_feature_inventory.py
"""
from __future__ import annotations

import collections
import csv
import importlib.util
import io
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / 'docs' / 'editor-candidate' / 'feature-inventory-review.py'


def load():
    spec = importlib.util.spec_from_file_location('feature_inventory_review', GEN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = load()
ERRORS, REQ = M.analyse()


class FeatureInventory(unittest.TestCase):
    def test_no_errors(self):
        self.assertEqual(ERRORS, [])

    def test_one_assignment_per_feature(self):
        for f in M.FEATURES:
            d = M.disposition(f)
            self.assertIn(d, M.DISPOSITIONS, f['id'])
            if d == 'part':
                self.assertTrue(f['owner'], f['id'])
                self.assertNotEqual(f['status'], 'not addressed', f['id'])
            if d == 'external':
                self.assertTrue(f['ext'], f['id'])
            if d in ('unsupported', 'future'):
                self.assertEqual(f['status'], 'not addressed', f['id'])
                self.assertTrue(f['why'], f['id'])
            if d == 'future':
                self.assertTrue(f['target'], f['id'])

    def test_no_feature_without_authority(self):
        """Revision 0.3 had 26 features without a home; each now has an assignment."""
        homeless = [f['id'] for f in M.FEATURES if not f['owner'] and M.disposition(f) == 'part']
        self.assertEqual(homeless, [])

    def test_matrix_counts(self):
        rows = list(csv.DictReader(io.StringIO(M.matrix_csv())))
        self.assertEqual(len(rows), len(M.FEATURES))
        self.assertEqual(len({r['feature_id'] for r in rows}), len(rows))
        self.assertTrue(all(r['coverage_verdict'] in M.VERDICTS for r in rows))
        by_v = collections.Counter(r['coverage_verdict'] for r in rows)
        by_d = collections.Counter(r['assignment'] for r in rows)
        self.assertEqual(sum(by_v.values()), len(M.FEATURES))
        self.assertEqual(sum(by_d.values()), len(M.FEATURES))
        md = M.matrix_md()
        for v, n in by_v.items():
            self.assertIn(f'| {v} | {M.VERDICTS[v]} | {n} |', md)

    def test_verdict_rules(self):
        for f in M.FEATURES:
            v = M.verdict(f)
            if v == 'checked':
                self.assertTrue(f['_stm'], f['id'])
            if v in ('specified', 'informative'):
                self.assertFalse(f['_stm'], f['id'])
            if v == 'by reference':
                self.assertEqual(M.disposition(f), 'external', f['id'])
                self.assertFalse(f['_reqs'], f['id'])

    def test_identifiers_known(self):
        stm = set()
        with open(M.CATALOGUE, encoding='utf-8') as fh:
            for row in csv.DictReader(fh):
                if row['statement_state'] != 'retired':
                    stm.add(row['proposed_statement_id'])
        for f in M.FEATURES:
            for rid in f['_reqs']:
                self.assertIn(rid, REQ, f['id'])
                self.assertIn(M.AGREEMENT[rid], ('agreed', 'editor-resolved', 'open'), rid)
            for s in f['_stm']:
                self.assertIn(s[0], stm, f['id'])

    def test_check_rejects_missing_assignment(self):
        f = next(x for x in M.FEATURES if M.disposition(x) == 'unsupported')
        saved = f['why']
        try:
            f['why'] = ''
            self.assertTrue(any(f['id'] in e for e in M.check_dispositions()))
        finally:
            f['why'] = saved

    def test_generated_files_current(self):
        r = subprocess.run([sys.executable, str(GEN), '--check'], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
