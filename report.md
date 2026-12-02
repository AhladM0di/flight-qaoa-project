# Flight departure scheduling optimization — stage-1 draft

## 1. Abstract
A synthetic six-flight problem is modeled as balanced weighted Max-Cut. Exhaustive enumeration examines 64 assignments, of which 20 meet equal window capacities. The optimal cut is 18 out of total conflict weight 24. This draft covers only the dataset and classical baseline; quantum experiments remain unperformed.

## 2. Introduction
Small scheduling instances provide a tractable setting for studying optimization formulations and eventually QAOA. An exact baseline is necessary to evaluate approximate solutions honestly.

## 3. Problem statement
Each of six fictional flights receives one of two window labels, with exactly three flights per window. Shared fictional corridors incur weight 3 and shared ground teams weight 2 when flights share a window. These arbitrary soft penalties are not airport safety rules. No clock times or within-window sequencing are modeled.

## 4. Weighted Max-Cut formulation
For binary x_i, maximize C(x) = sum over edges of w_ij(x_i+x_j−2x_ix_j), subject to sum_i x_i=3. The term in parentheses equals one exactly when its endpoints differ. Total weight W=24 is constant, so minimizing residual conflict W−C is equivalent to maximizing C.

## 5. QUBO and Hamiltonian derivation
Deferred to Part C. No Hamiltonian implementation or validation is claimed in this draft.

## 6. QAOA methodology
Deferred to Part D. Planned experiments use exact statevectors, standard X mixing, and depths 1 and 2. No quantum results are reported.

## 7. Classical baseline
The implementation enumerates all 2^6 assignments and filters on capacity. A separate test enumerates three-element subsets and recomputes scores directly from flight attributes. A graph argument independently bounds the cut by 18: each corridor triangle contributes at most 6 and the three team edges contribute at most 6 combined. A feasible schedule attains that bound.

## 8. Experimental results
There are 9 edges, 64 assignments, 20 feasible assignments, and six optimal labeled assignments. The lexicographically first optimum is 001110 in flight order: window 0 contains AQ101, AQ102, AQ106; window 1 contains AQ103, AQ104, AQ105. Cut weight is 18 and residual conflict is 6. Complementary optima describe the same partition with swapped window labels. All scores and figures are computed by the notebook; runtime for enumeration/selection is saved in results/classical_summary.json and depends on the machine and run. It excludes plotting and imports.

## 9. Limitations
The instance is tiny, synthetic, and deliberately interpretable. It omits real separation constraints, delays and time sequencing. Exact enumeration scales exponentially. Future simulation will not establish quantum speedup, and installing Qiskit does not constitute a quantum experiment.

## 10. Conclusion
The verified classical optimum supplies ground truth for subsequent QUBO and QAOA stages. Parts C–F and final submission checks remain.

## 11. References
[NordIQuEst, Solving Flight Scheduling Optimization using QAOA](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html). Consulted December 2, 2026. This reference concerns tail assignment and Exact Cover, whereas this project uses balanced weighted Max-Cut.
