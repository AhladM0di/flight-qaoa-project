"""Teaching cells shared by notebook construction and the Part C update."""
import nbformat as nbf
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell


def cells():
    return [
md(r'''## Part C: QUBO and Ising Hamiltonian
### 1. Encode capacity as an energy penalty
**Intuition:** valid schedules pay no capacity penalty; invalid schedules pay according to their squared deviation from three flights.
$$E(x)=-C(x)+\lambda\left(\sum_{i=0}^5 x_i-3\right)^2.$$
Here $\lambda\ge0$ controls penalty strength. Maximizing the cut becomes minimizing its negative.
A valid optimum `001110` has $E=-18$. The invalid assignment `001010` has two ones and cut 16, giving $E=-16+\lambda=9$ at $\lambda=25$.

**Conservative guarantee:** since $0\le C(x)\le W=24$, every infeasible assignment has $E\ge-W+\lambda$ and every feasible assignment has $E\le0$. Therefore $\lambda>W$ makes **every feasible assignment strictly better than every infeasible one**. We choose 25 for this encoding demonstration, not because it is proven best for QAOA training.

**Professor question:** Does this make all circuit samples feasible? **Answer:** No. It orders energies; a variational circuit can still assign probability to higher-energy invalid states.'''),
md(r'''### 2. Derive the QUBO matrix
Let $d_i=\sum_{j:(i,j)\in E}w_{ij}$ denote weighted degree, and set $w_{ij}=0$ for absent edges. Since $x_i^2=x_i$,
$$\left(\sum_i x_i-3\right)^2=-5\sum_i x_i+2\sum_{i<j}x_ix_j+9.$$
Thus
$$E(x)=\sum_i(-d_i-5\lambda)x_i+\sum_{i<j}(2w_{ij}+2\lambda)x_ix_j+9\lambda.$$
We use an **upper-triangular** matrix $Q$ with $E=x^TQx+c_Q$. Its upper entries are the full pair coefficients; lower entries are zero. In a symmetric convention each off-diagonal entry would instead be half the pair coefficient.
For this graph $d_i=8$. At $\lambda=25$, diagonal entries are $-133$, pair entries are 56 (corridor), 54 (team), or 50 (no edge), and $c_Q=225$.

**Code:** `qubo_energy` evaluates the original expression; `qubo_matrix` constructs the expanded matrix independently. Comparing them catches expansion and double-counting errors.'''),
code(r'''import numpy as np
from src.qubo import (DEFAULT_PENALTY, qubo_energy, qubo_matrix,
                      ising_hamiltonian, validate_energies, penalty_sweep,
                      export_results as export_qubo_results)
Q, qubo_constant = qubo_matrix()
print('Penalty:', DEFAULT_PENALTY)
print('Upper-triangular Q:\n', Q)
print('QUBO constant:', qubo_constant)
for bits in ('001110', '001010'):
    x = tuple(map(int,bits))
    print(bits, 'energy =', qubo_energy(x), 'matrix energy =', np.array(x) @ Q @ np.array(x)+qubo_constant)'''),
md(r'''### 3. Convert bits into operators
Use $Z|0\rangle=|0\rangle$ and $Z|1\rangle=-|1\rangle$. Then
$$\hat x_i=\frac{I-Z_i}{2},\qquad \hat x_i|x\rangle=x_i|x\rangle.$$
Each $Z_i$ acts on qubit $i$ and as identity on the others. The classical cut indicator becomes
$$\hat x_i+\hat x_j-2\hat x_i\hat x_j=\frac{I-Z_iZ_j}{2}.$$
For $n=6$ and capacity $k=3$,
$$\sum_i\hat x_i-3I=-\frac12\sum_iZ_i,$$
$$\lambda\left(\sum_i\hat x_i-3I\right)^2=\frac{\lambda}{4}\left(6I+2\sum_{i<j}Z_iZ_j\right).$$
Combining the negative cut and penalty gives
$$\boxed{H_C=\left(-\frac W2+\frac{3\lambda}{2}\right)I
+\frac12\sum_{(i,j)\in E}w_{ij}Z_iZ_j
+\frac{\lambda}{2}\sum_{i<j}Z_iZ_j.}$$
Consequently $H_C|x\rangle=E(x)|x\rangle$, the theoretical prediction tested below.

The code returns $H'=H_C-c_I I$ and the offset $c_I=25.5$ separately. The coefficients in $H'$ are 14, 13.5, and 12.5 for the three pair types. Capacity creates interactions even on pairs without conflict edges. The optimal eigenvalue of $H'$ is $-43.5$; restoring 25.5 gives $-18$.

**Generalization used only for tests:** with $a=n/2-k$, the constant is $-W/2+\lambda(a^2+n/4)$, the coefficient of each $Z_i$ is $-\lambda a$, and each pair coefficient is $(w_{ij}+\lambda)/2$.

**Professor question:** Why remove the identity term? **Answer:** It shifts every energy equally and contributes only a global phase during cost evolution. It must still be restored in numerical energy comparisons.

**API reference:** [IBM Qiskit SparsePauliOp](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.SparsePauliOp). `from_sparse_list` specifies qubit indices explicitly.'''),
code(r'''operator, ising_offset = ising_hamiltonian()
print('Nonconstant operator H\u2032:')
print(operator)
print('Identity offset:', ising_offset)
energy_rows = validate_energies()
max_error = max(row['absolute_error'] for row in energy_rows)
print('Assignments checked:', len(energy_rows))
print('Maximum absolute error:', max_error)
print('Ground energy:', min(row['hamiltonian_energy'] for row in energy_rows))
print('Ground states:', [row['bits'] for row in energy_rows if row['hamiltonian_energy']==-18])
assert max_error < 1e-10'''),
md(r'''### 4. Validate bit ordering and all basis states
Assignments use flight order $x_0\ldots x_5$. Qiskit labels display $q_5\ldots q_0$, so `Statevector.from_label` receives the reversed string. We compare the original objective, the QUBO matrix expression, and the Qiskit expectation plus offset on all 64 assignments.

**Subtlety:** this graph has a reversal symmetry, so its energies alone could hide a bit-ordering mistake. A separate asymmetric three-qubit example with unequal weights checks ordering without that symmetry. We also compare the full Hamiltonian matrix with an independently constructed diagonal energy matrix, and check its six ground eigenvalues.

**Professor question:** Why test more than the optimum? **Answer:** A wrong Hamiltonian can accidentally preserve one minimum while giving incorrect energies elsewhere. QAOA evolves the whole state, so all basis energies matter.'''),
md(r'''### 5. Test penalty strength rather than assuming it
Two different requirements are tested: (1) all ground states are feasible; (2) every feasible state has lower energy than every infeasible state. Requirement (2) is stronger.
This particular dataset already satisfies (1) at $\lambda=0$: unconstrained maxima happen to be balanced. The largest infeasible cut is 16, achieved with capacity deviation one; the smallest feasible cut is 6. Thus the best infeasible energy is $-16+\lambda$ for $\lambda\ge0$, and requirement (2) holds precisely when $\lambda>10$. At 10 the energies tie. The generic bound $\lambda>24$ is sufficient but conservative.

A test on a four-vertex unit-weight star shows why this observation is instance-specific: the unconstrained optimum is an invalid 1/3 split with cut 3, whereas balanced cuts score 2. At $\lambda=1$ infeasible and feasible ground states tie; at $\lambda=2$ all ground states are feasible.

**Professor question:** Is 25 the optimal penalty for QAOA? **Answer:** No. It is a transparent sufficient choice. Finite-depth performance depends on the penalty and optimizer, and has not yet been measured.'''),
code(r'''sweep = penalty_sweep()
header = '| Lambda | Ground energy | All ground states feasible? | Best infeasible energy | Every feasible better? |\n|---|---|---|---|---|\n'
display(Markdown(header + '\n'.join(
    f"| {r['penalty']} | {r['ground_energy']} | {r['all_ground_states_feasible']} | {r['best_infeasible_energy']} | {r['all_feasible_below_all_infeasible']} |" for r in sweep)))
qubo_summary, _ = export_qubo_results(Path('results'))
print('Saved QUBO matrix, all 64 energy comparisons, penalty sweep, and Pauli coefficients.')'''),
md('''### 6. Reproducible checks and next stage
The test suite covers both the classical baseline and this encoding. All calculations here are deterministic; no measurement sampling or QAOA optimization has been performed.

The next stage is Part D: build cost and X-mixer layers, start with p=1, and optimize noiseless expected energy. The report will ultimately be 3–5 pages with labelled figures and AI assistance disclosed.'''),
code(r'''suite = unittest.defaultTestLoader.discover('tests')
checks = unittest.TextTestRunner(verbosity=2).run(suite)
assert checks.wasSuccessful()''')]
