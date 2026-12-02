import unittest
from itertools import combinations
from src.classical import FLIGHTS, EDGES, build_edges, cut_score, enumerate_assignments, solve


class ClassicalTests(unittest.TestCase):
    def test_dataset(self):
        self.assertEqual(len({f['flight'] for f in FLIGHTS}), 6)
        self.assertEqual(len(EDGES), 9)
        self.assertEqual(sum(w for _, _, w, _ in EDGES), 24)
        self.assertEqual(build_edges(), EDGES)
        self.assertEqual(len({(i, j) for i,j,_,_ in EDGES}), 9)
        self.assertTrue(all(i < j and w > 0 and reason for i,j,w,reason in EDGES))

    def test_enumeration(self):
        rows = enumerate_assignments()
        self.assertEqual(len(rows), 64)
        self.assertEqual(len({r['bits'] for r in rows}), 64)
        self.assertEqual(sum(r['feasible'] for r in rows), 20)

    def test_independent_xor_and_complement_all_assignments(self):
        for row in enumerate_assignments():
            x = tuple(map(int, row['bits']))
            independent = sum(w for i,j,w,_ in EDGES if x[i] != x[j])
            self.assertEqual(row['cut'], independent)
            self.assertEqual(cut_score(tuple(1-bit for bit in x)), independent)
            self.assertTrue(0 <= independent <= 24)

    def test_independent_feasible_optimum(self):
        # Separate combinations enumeration and direct resource comparison.
        scores = []
        for selected in combinations(range(6), 3):
            score = 0
            for i in selected:
                for j in set(range(6))-set(selected):
                    score += 3*(FLIGHTS[i]['corridor'] == FLIGHTS[j]['corridor'])
                    score += 2*(FLIGHTS[i]['team'] == FLIGHTS[j]['team'])
            scores.append(score)
        _, result = solve()
        self.assertEqual(max(scores), 18)
        self.assertEqual(result['optimal_cut'], max(scores))
        self.assertEqual(len(result['optimal_assignments']), scores.count(18))
        self.assertEqual(scores.count(18), 6)

    def test_examples(self):
        self.assertEqual(cut_score((0,0,0,0,0,0)), 0)
        self.assertEqual(cut_score((0,0,0,1,1,1)), 6)
        self.assertEqual(cut_score((0,0,1,1,1,0)), 18)

    def test_capacity(self):
        self.assertEqual(sum(r['feasible'] for r in enumerate_assignments(capacity=0)), 1)
        with self.assertRaises(ValueError):
            enumerate_assignments(capacity=7)


if __name__ == '__main__':
    unittest.main()
