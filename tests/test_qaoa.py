import unittest
import numpy as np
from scipy.linalg import expm
from qiskit.quantum_info import SparsePauliOp, Statevector
from src.qubo import qubo_energy
from src.qaoa import assignments, build_circuit, summarize_distribution


class QaoaTests(unittest.TestCase):
    def test_zero_angles_and_cost_only_have_uniform_probabilities(self):
        for gamma in (0.,.123):
            state=Statevector.from_instruction(build_circuit([gamma],[0.]))
            np.testing.assert_allclose(state.probabilities(),np.full(64,1/64),atol=1e-12)

    def test_dense_evolution_matches_gate_circuit_up_to_global_phase(self):
        # Construct full cost directly from classical energies, independent of Pauli mapping.
        energies=np.array([qubo_energy(x) for x in assignments()])
        mixer=SparsePauliOp.from_sparse_list([('X',[i],1) for i in range(6)],num_qubits=6).to_matrix()
        for gammas,betas in (([.031],[.23]),([.017,-.043],[.19,.37])):
            expected=np.full(64,1/8,dtype=complex)
            for gamma,beta in zip(gammas,betas):
                expected=np.exp(-1j*gamma*energies)*expected
                expected=expm(-1j*beta*mixer)@expected
            actual=Statevector.from_instruction(build_circuit(gammas,betas)).data
            self.assertAlmostEqual(abs(np.vdot(expected,actual)),1.,places=10)
            np.testing.assert_allclose(abs(expected)**2,abs(actual)**2,atol=1e-11)

    def test_identity_extra_layer_preserves_p1(self):
        first=Statevector.from_instruction(build_circuit([.03],[.2]))
        second=Statevector.from_instruction(build_circuit([.03,0],[.2,0]))
        self.assertTrue(first.equiv(second))

    def test_uniform_metrics_and_sampling_are_distinct(self):
        probabilities=np.full(64,1/64)
        counts=np.ones(64,dtype=int)
        summary,rows=summarize_distribution(probabilities,counts)
        self.assertAlmostEqual(summary['expected_energy'],25.5)
        self.assertAlmostEqual(summary['exact_feasible_probability'],20/64)
        self.assertAlmostEqual(summary['exact_optimal_probability'],6/64)
        self.assertEqual(summary['best_feasible_sampled_cut'],18)
        self.assertEqual(len(rows),64)
        counts=np.zeros(64,dtype=int);counts[0]=10
        summary,_=summarize_distribution(probabilities,counts)
        self.assertIsNone(summary['best_feasible_sampled_cut'])
        self.assertEqual(summary['sampled_feasible_fraction'],0)
        self.assertAlmostEqual(summary['exact_feasible_probability'],20/64)

    def test_fixed_seed_sampling_repeats(self):
        state=Statevector.from_instruction(build_circuit([.03],[.2]))
        state.seed(4134); first=state.sample_counts(256)
        state.seed(4134); second=state.sample_counts(256)
        self.assertEqual(first,second)
        self.assertEqual(sum(first.values()),256)

    def test_invalid_angles(self):
        for gamma,beta in (([],[]),([1],[1,2]),([float('nan')],[0])):
            with self.assertRaises(ValueError):
                build_circuit(gamma,beta)


if __name__=='__main__':
    unittest.main()
