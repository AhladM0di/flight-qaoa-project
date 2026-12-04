"""Audit integration between saved experiments and the comparison artifacts."""
from pathlib import Path
import json
import shutil
import tempfile
import unittest
from src.comparison import load_comparison

RESULTS=Path(__file__).resolve().parents[1]/'results'


class ComparisonTests(unittest.TestCase):
    def test_saved_records_reconcile(self):
        rows=load_comparison(RESULTS)
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[0]['best_feasible_cut'],18)
        self.assertIsNone(rows[0]['sampled_feasible_fraction'])
        self.assertIsNone(rows[0]['optimized_expected_energy'])
        self.assertEqual(rows[0]['returned_solution_energy'],-18)
        for row in rows[1:]:
            self.assertEqual(row['shots'],4096)
            self.assertLessEqual(row['exact_optimal_probability'],row['exact_feasible_probability'])
            self.assertLessEqual(row['sampled_optimal_fraction'],row['sampled_feasible_fraction'])
            self.assertGreaterEqual(row['optimized_expected_energy'],-18-1e-10)

    def test_stale_summary_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            for filename in ('classical_summary.json','qaoa_p1_summary.json','qaoa_p1_probabilities.csv'):
                shutil.copyfile(RESULTS/filename,Path(temp)/filename)
            path=Path(temp)/'qaoa_p1_summary.json'
            summary=json.loads(path.read_text());summary['expected_energy']+=1
            path.write_text(json.dumps(summary))
            with self.assertRaises(AssertionError):
                load_comparison(temp)


if __name__=='__main__':
    unittest.main()
