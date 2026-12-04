# Flight departure scheduling optimization — Parts A–F draft

## 1. Abstract
A synthetic six-flight problem is modeled as balanced weighted Max-Cut. Exhaustive enumeration examines 64 assignments, of which 20 meet equal window capacities. The optimal cut is 18 out of total conflict weight 24. This draft also derives and validates the QUBO and Ising encoding; Noiseless QAOA experiments at p=1 and p=2 sample optimal schedules, with optimal probabilities of approximately 13.00% and 34.10%, respectively.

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
Prepare $|+\rangle^{\otimes6}$ using Hadamard gates. Each layer applies $e^{-i\gamma H\prime}$ followed by $e^{-i\beta\sum_iX_i}$, where $H\prime=H_C-25.5I$. Implement a term $J_{ij}Z_iZ_j$ with RZZ angle $2\gamma J_{ij}$ and each mixer with RX angle $2\beta$. The omitted constant contributes only a global phase, but is included in reported expectations. Cost terms commute, so no Trotter approximation is introduced.

COBYLA minimizes exact statevector expected energy with four seeded starts per depth, up to 500 evaluations per start, tolerance 1e-6 and initial radius 0.4. The optimizer uses scaled gamma variables $u=14\gamma$, initialized alongside beta uniformly in [0, pi]; these are initial ranges, not bounds. The lowest final expectation selects the restart. Initialization seeds are 4135 and 4136. After optimization, 4,096 measurement shots use seeds 14135 and 14136. Training is exact-expectation based; measurement frequencies are finite-shot estimates. No noise model or quantum hardware is used. Every restart's termination status and objective is retained, including runs that exhaust their budget.

## 7. Classical baseline
The implementation enumerates all 2^6 assignments and filters on capacity. A separate test enumerates three-element subsets and recomputes scores directly from flight attributes. A graph argument independently bounds the cut by 18: each corridor triangle contributes at most 6 and the three team edges contribute at most 6 combined. A feasible schedule attains that bound.

## 8. Experimental results
There are 9 edges, 64 assignments, 20 feasible assignments, and six optimal labeled assignments. The lexicographically first optimum is 001110 in flight order: window 0 contains AQ101, AQ102, AQ106; window 1 contains AQ103, AQ104, AQ105. Cut weight is 18 and residual conflict is 6. Complementary optima describe the same partition with swapped window labels. All scores and figures are computed by the notebook; runtime for enumeration/selection is saved in results/classical_summary.json and depends on the machine and run. It excludes plotting and imports.

The direct objective, matrix expression, and Qiskit statevector expectations agree on all 64 assignments at penalty 25 with observed maximum absolute error 0 (test tolerance 1e-10). Tests also cover additional penalties, an asymmetric instance to detect qubit-ordering errors, and the full diagonal matrix. All 22 tests pass, including circuit agreement with independent dense-matrix evolution at both depths, fixed-seed measurement sampling and no-feasible-sample handling.


### Noiseless QAOA results

| Metric | p=1 | p=2 |
|---|---:|---:|
| Expected energy | -3.429724 | -12.867429 |
| Best feasible sampled cut | 18.000000 | 18.000000 |
| Exact feasible probability | 0.679807 | 0.952020 |
| Sampled feasible fraction | 0.692871 | 0.944580 |
| Exact optimal probability | 0.129984 | 0.341048 |
| Sampled optimal fraction | 0.132080 | 0.323242 |

p=1 best-found angles (radians): gamma = [0.10450825508824078]; beta = [1.3130807284527433].

p=2 best-found angles (radians): gamma = [0.14917224334330464, 0.14448865178695575]; beta = [1.0146881882472953, 0.7148703928636744].

Both depths sampled a feasible cut of 18 (best-sample approximation ratio 1). This does not imply deterministic success. The p=1 modes are 000111 and 111000, with cut 6; the p=2 modes are the six optimal schedules. Neither expected energy reaches the theoretical lower bound -18. Finite depth and limited local optimization explain this gap; the experiment does not isolate their individual effects. Finite-shot fractions fluctuate around the exact probabilities even without noise. Four starts provide no global-optimality certificate.

Figure drafts: `results/qaoa_p1_probabilities.png` and `results/qaoa_p2_probabilities.png` show all 64 exact probabilities with measured frequencies; `results/qaoa_convergence.png` shows best-so-far energy within each of four restarts. Each restart is plotted separately rather than concatenated as a single optimization trajectory.

Timings are saved with each experiment. Optimizer wall time includes circuit building, statevector simulation, expectation evaluation and optimizer bookkeeping; these sub-times overlap with the total and must not be added again. Final-state construction and sampling are timed separately. Imports, plots and export are excluded. No quantum speedup is inferred.

### Consolidated classical comparison

The audited table in `results/comparison.md` compares exact enumeration, QAOA p=1 and p=2 on best feasible cut, approximation ratio, feasibility, optimal-solution probability, expected energy and execution time. All three return or sample cut 18, giving best-solution ratio 1. Exact enumeration returns energy -18; it has no optimized expected energy or measurement fraction, so those entries are N/A. The comparison checks every saved outcome against the model before generating the table.

![Best feasible cut and optimal-solution frequency](results/classical_qaoa_comparison.png)

*Figure 1 (draft numbering). Left: exact optimum and best feasible cut among 4,096 shots at each QAOA depth. Right: exact optimal probabilities and observed optimal fractions, with the theoretical uniform-random reference of 9.375%. Equal best scores do not imply equal output distributions.*

Uniform draws have optimal probability 6/64, so the probability of at least one optimum in 4,096 independent draws is $1-(58/64)^{4096}$, effectively one. Thus merely sampling an optimum does not establish an advantage over random search on this instance. The higher per-shot optimal probabilities are informative but do not account for training cost or establish computational advantage.

The five required figure types are present in `results/`: graph, allocation, probability histograms, comparison and convergence. The notebook places each beside its computation; final report selection and numbering remain part of layout preparation.

## 9. Limitations
The instance is tiny, synthetic, and deliberately interpretable. It omits real separation constraints, delays and time sequencing. Exact enumeration scales exponentially. The simulations establish neither hardware performance nor quantum speedup. The large conservative penalty may affect optimization; no penalty-performance tuning study was performed.

## 10. Conclusion
The verified encoding and noiseless circuits provide a reproducible small QAOA demonstration. Both depths sample exact optima, while their success probabilities differ. The consolidated comparison and all five required figure types are complete. Final report figure placement, 3–5 page formatting, and clean-environment submission checks remain.

## 11. References
[NordIQuEst, Solving Flight Scheduling Optimization using QAOA](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html). Consulted December 2, 2026. This reference concerns tail assignment and Exact Cover, whereas this project uses balanced weighted Max-Cut.

[IBM Quantum: SparsePauliOp API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.SparsePauliOp), consulted December 3, 2026.

[IBM QuantumCircuit](https://quantum.cloud.ibm.com/docs/en/api/qiskit/2.3/qiskit.circuit.QuantumCircuit) and [SciPy COBYLA](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-cobyla.html), consulted December 3, 2026.

## AI-use disclosure
OpenAI Codex assisted with code generation, mathematical derivation, automated checks, and draft writing. Student review and understanding should be represented accurately in the final submission.
