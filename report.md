# Flight departure scheduling optimization — Parts A–C draft

## 1. Abstract
A synthetic six-flight problem is modeled as balanced weighted Max-Cut. Exhaustive enumeration examines 64 assignments, of which 20 meet equal window capacities. The optimal cut is 18 out of total conflict weight 24. This draft also derives and validates the QUBO and Ising encoding; QAOA experiments remain unperformed.

## 2. Introduction
Small scheduling instances provide a tractable setting for studying optimization formulations and eventually QAOA. An exact baseline is necessary to evaluate approximate solutions honestly.

## 3. Problem statement
Each of six fictional flights receives one of two window labels, with exactly three flights per window. Shared fictional corridors incur weight 3 and shared ground teams weight 2 when flights share a window. These arbitrary soft penalties are not airport safety rules. No clock times or within-window sequencing are modeled.

## 4. Weighted Max-Cut formulation
For binary x_i, maximize C(x) = sum over edges of w_ij(x_i+x_j−2x_ix_j), subject to sum_i x_i=3. The term in parentheses equals one exactly when its endpoints differ. Total weight W=24 is constant, so minimizing residual conflict W−C is equivalent to maximizing C.

## 5. QUBO and Hamiltonian derivation
Write $E(x)=-C(x)+\lambda(\sum_i x_i-3)^2$. Because $x_i^2=x_i$, an upper-triangular QUBO matrix has $Q_{ii}=-d_i-5\lambda$, $Q_{ij}=2w_{ij}+2\lambda$ for $i<j$, and constant $9\lambda$. Here $d_i$ is weighted degree and absent edges have weight zero. This convention counts each pair once.

From $Z|0\rangle=|0\rangle$ and $Z|1\rangle=-|1\rangle$, define $\hat x_i=(I-Z_i)/2$. The cut indicator becomes $(I-Z_iZ_j)/2$. Since there are six qubits and capacity three, the capacity deviation operator is $-\frac12\sum_iZ_i$. Squaring and using $Z_i^2=I$ gives

$$H_C=\left(-\frac W2+\frac{3\lambda}{2}\right)I+\frac12\sum_{(i,j)\in E}w_{ij}Z_iZ_j+\frac{\lambda}{2}\sum_{i<j}Z_iZ_j.$$

Thus $H_C|x\rangle=E(x)|x\rangle$. At $\lambda=25$, the identity offset is 25.5; pair coefficients are 14, 13.5 or 12.5. The code returns the nonconstant operator and offset separately. The ground energy is -43.5 before restoring the offset and -18 afterward.

Since $C\le W=24$, lambda > 24 guarantees infeasible energies are positive while feasible energies are nonpositive. This is sufficient, not necessary. Exhaustive evaluation shows that this graph already has feasible ground states at lambda 0. Ordering every feasible assignment below every infeasible one requires lambda > 10 here; at 10 there is a tie. A separate four-vertex star test confirms that other instances need a positive penalty.

## 6. QAOA methodology
Deferred to Part D. Planned experiments use exact statevectors, standard X mixing, and depths 1 and 2. No quantum results are reported.

## 7. Classical baseline
The implementation enumerates all 2^6 assignments and filters on capacity. A separate test enumerates three-element subsets and recomputes scores directly from flight attributes. A graph argument independently bounds the cut by 18: each corridor triangle contributes at most 6 and the three team edges contribute at most 6 combined. A feasible schedule attains that bound.

## 8. Experimental results
There are 9 edges, 64 assignments, 20 feasible assignments, and six optimal labeled assignments. The lexicographically first optimum is 001110 in flight order: window 0 contains AQ101, AQ102, AQ106; window 1 contains AQ103, AQ104, AQ105. Cut weight is 18 and residual conflict is 6. Complementary optima describe the same partition with swapped window labels. All scores and figures are computed by the notebook; runtime for enumeration/selection is saved in results/classical_summary.json and depends on the machine and run. It excludes plotting and imports.

The direct objective, matrix expression, and Qiskit statevector expectations agree on all 64 assignments at penalty 25 with observed maximum absolute error 0 (test tolerance 1e-10). Tests also cover additional penalties, an asymmetric instance to detect qubit-ordering errors, and the full diagonal matrix. All 14 tests pass. These are encoding checks, not QAOA performance results.

## 9. Limitations
The instance is tiny, synthetic, and deliberately interpretable. It omits real separation constraints, delays and time sequencing. Exact enumeration scales exponentially. Future simulation will not establish quantum speedup, and installing Qiskit does not constitute a quantum experiment.

## 10. Conclusion
The verified classical optimum supplies ground truth for subsequent QUBO and QAOA stages. Parts D–F and final submission checks remain. The final report must be edited to 3–5 pages after QAOA results are available.

## 11. References
[NordIQuEst, Solving Flight Scheduling Optimization using QAOA](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html). Consulted December 2, 2026. This reference concerns tail assignment and Exact Cover, whereas this project uses balanced weighted Max-Cut.

[IBM Quantum: SparsePauliOp API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.SparsePauliOp), consulted December 3, 2026.

## AI-use disclosure
OpenAI Codex assisted with code generation, mathematical derivation, automated checks, and draft writing. Student review and understanding should be represented accurately in the final submission.
