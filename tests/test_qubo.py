import unittest
from itertools import product
import numpy as np
from qiskit.quantum_info import SparsePauliOp
from src.qubo import (qubo_energy, qubo_matrix, ising_hamiltonian,
                      validate_energies, penalty_sweep, qiskit_label)


class QuboTests(unittest.TestCase):
    def test_every_assignment_multiple_penalties(self):
        for penalty in (0, .5, 3, 25):
            rows = validate_energies(penalty)
            self.assertEqual(len(rows), 64)
            self.assertLessEqual(max(r['absolute_error'] for r in rows), 1e-10)

    def test_matrix_convention_and_offsets(self):
        Q, constant = qubo_matrix()
        self.assertEqual(constant, 225)
        np.testing.assert_array_equal(np.diag(Q), [-133]*6)
        self.assertEqual(Q[0,1], 56)
        self.assertEqual(Q[0,3], 54)
        self.assertEqual(Q[0,4], 50)
        self.assertEqual(np.count_nonzero(np.tril(Q,-1)), 0)
        _, offset = ising_hamiltonian()
        self.assertEqual(offset, 25.5)

    def test_full_matrix_is_diagonal_with_correct_eigenvalues(self):
        op, offset = ising_hamiltonian()
        full = (op+SparsePauliOp.from_list([('IIIIII',offset)])).to_matrix()
        expected = [qubo_energy(tuple((index >> i)&1 for i in range(6))) for index in range(64)]
        np.testing.assert_allclose(full, np.diag(expected), atol=1e-10, rtol=0)
        np.testing.assert_allclose(full, full.conj().T, atol=1e-10, rtol=0)
        self.assertEqual(np.count_nonzero(np.isclose(np.linalg.eigvalsh(full),-18)), 6)

    def test_asymmetric_instance_detects_qubit_reversal(self):
        # The main graph has reversal symmetry, so use unequal weights and k != n/2.
        edges = ((0,1,2,'test'), (1,2,5,'test'))
        rows = validate_energies(8, n=3, capacity=1, edges=edges)
        self.assertEqual(len(rows),8)
        self.assertEqual(qiskit_label((1,0,0)), '001')
        self.assertNotEqual(qubo_energy((1,0,0),8,1,edges), qubo_energy((0,0,1),8,1,edges))

    def test_ground_states_and_penalty_ordering(self):
        rows=validate_energies()
        minima=[r for r in rows if r['direct_energy']==-18]
        self.assertEqual(len(minima),6)
        self.assertTrue(all(r['feasible'] for r in minima))
        sweep=penalty_sweep((0,10,11,25))
        self.assertTrue(all(r['all_ground_states_feasible'] for r in sweep))
        self.assertFalse(sweep[0]['all_feasible_below_all_infeasible'])
        self.assertFalse(sweep[1]['all_feasible_below_all_infeasible'])
        self.assertTrue(sweep[2]['all_feasible_below_all_infeasible'])
        self.assertTrue(sweep[3]['all_feasible_below_all_infeasible'])

    def test_penalty_needed_on_unbalanced_star(self):
        edges = ((0,1,1,'star'), (0,2,1,'star'), (0,3,1,'star'))
        for penalty, expected in ((0, False), (1, False), (2, True)):
            rows = validate_energies(penalty, n=4, capacity=2, edges=edges)
            minimum = min(r['direct_energy'] for r in rows)
            winners = [r for r in rows if r['direct_energy']==minimum]
            self.assertEqual(all(r['feasible'] for r in winners), expected)

    def test_empty_graph_and_capacity_boundaries(self):
        for capacity in (0,1,2):
            validate_energies(3, n=2, capacity=capacity, edges=())
        validate_energies(0, n=1, capacity=0, edges=())

    def test_invalid_inputs(self):
        for penalty in (-1, float('nan'),float('inf')):
            with self.assertRaises(ValueError):
                ising_hamiltonian(penalty)
        with self.assertRaises(ValueError):
            qubo_energy((0,0,0,0,0,2))
        with self.assertRaises(ValueError):
            qubo_matrix(capacity=7)
        with self.assertRaises(ValueError):
            ising_hamiltonian(edges=((0,1,-1,'bad'),))


if __name__ == '__main__':
    unittest.main()
