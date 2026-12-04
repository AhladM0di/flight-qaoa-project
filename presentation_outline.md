# Presentation outline and speaker notes (6 minutes)

Use six slides or the corresponding notebook sections. All results refer to the supplied noiseless experiments; this is an outline, not an additional hardware experiment.

## 1. Problem and model — 0:00–0:45

**Show:** `results/conflict_graph.png`.

**On the slide:** Six flights; two windows; three flights per window. Corridor conflict = 3; ground-team conflict = 2. Synthetic soft penalties.

**Say:** “I am assigning flights to two departure windows, not choosing exact departure times. Each flight is a vertex. An edge says that placing its two flights together has a cost. These weights are fictional teaching assumptions, not real airport separation rules. The goal is to separate as much conflict weight as possible while keeping three flights in each window.”

## 2. Classical objective and proof — 0:45–1:40

**Show:** `results/departure_allocation.png` and the cut equation.

**On the slide:** C(x) = sum w_ij(x_i + x_j − 2x_ix_j); sum x_i = 3. 64 assignments; 20 feasible; optimal cut 18; remaining conflict 6.

**Say:** “The expression in parentheses is one exactly when the bits differ. Each cut edge represents a conflict avoided. I enumerate all 64 strings and keep the 20 balanced ones. There is also an independent proof: each corridor triangle cuts at most two edges, so the two triangles contribute at most 12. The three team edges add at most 6. A balanced assignment achieves 18, so it is optimal.”

## 3. Encode the problem as energy — 1:40–2:40

**On the slide:** E(x) = −C(x) + λ(sum x_i − 3)²; x_i ↔ (I−Z_i)/2; H_C|x⟩ = E(x)|x⟩. λ = 25; offset = 25.5.

**Say:** “We minimize negative cut plus a penalty for wrong capacity. Since total edge weight is 24, choosing a penalty above 24 guarantees every feasible assignment has lower energy than every infeasible one. That is sufficient, not minimal. The operator (I−Z)/2 has eigenvalues zero and one, matching a classical bit. Substitution gives a Hamiltonian with pairwise ZZ terms. I verified all 64 energies against the classical objective, including its constant offset.”

**If asked about the symmetric instance:** “Its unconstrained optimum happens to be balanced already. I disclose this and test a star graph where a positive penalty is needed.”

## 4. QAOA circuit and reproducibility — 2:40–3:45

**Show:** the notebook's circuit or this sequence: H on every qubit → cost RZZ gates → RX mixer → repeat → measure.

**On the slide:** p = 1 and 2; four COBYLA starts; 500 evaluations/start; 4,096 final shots; fixed seeds; exact statevectors.

**Say:** “Hadamards prepare equal amplitudes over schedules. Cost gates imprint phases from the energy, and the mixer makes those phases affect probabilities. COBYLA adjusts the angles to lower expected energy. Training uses exact statevector expectations. Only the final measurement uses finite shots, so sampling variation remains even without noise. The X mixer does not preserve capacity, which is why we report feasibility rates. Circuit states were checked against independent matrix evolution.”

## 5. Results and interpretation — 3:45–5:05

**Show:** `results/classical_qaoa_comparison.png`; optionally `results/qaoa_convergence.png`.

| Metric | p=1 | p=2 |
|---|---:|---:|
| Expected energy | −3.4297 | −12.8674 |
| Best sampled feasible cut | 18 | 18 |
| Exact feasible probability | 67.98% | 95.20% |
| Exact optimal probability | 13.00% | 34.10% |
| Observed optimal fraction | 13.21% | 32.32% |

**Say:** “Both depths sampled an optimum, but they did not produce the same distribution. Depth two was more likely to generate feasible and optimal schedules in these runs. Expected energy is an average, not the best sample: neither average reached the ground energy of minus 18. At depth one the most probable schedules have cut only 6, even though some samples have cut 18. Exact probabilities and observed frequencies differ because the sample size is finite.”

## 6. Limitations and conclusion — 5:05–6:00

**On the slide:** Tiny synthetic instance; limited local optimization; no hardware/noise; no speedup claim; AI assistance disclosed.

**Say:** “With 4,096 samples, even uniform random search is almost certain to find an optimum among these 64 strings. Best-sample success alone is therefore weak evidence. Per-shot probabilities are informative, but they do not include training cost or prove computational advantage. The contribution is a reproducible, mathematically checked encoding and a clear demonstration of noiseless QAOA. Codex assisted with the code, derivations, testing, figures and writing, as disclosed in the report.”

## Questions to rehearse

1. **Why Max-Cut?** Separating conflicting pairs avoids their edge penalties; remaining conflict is 24 minus the cut.
2. **Why three ones?** Each one is a flight in window 1; six flights then leave three in window 0.
3. **Why square the violation?** It is nonnegative, zero at the target, and quadratic because binary variables satisfy x² = x.
4. **Why λ = 25?** It exceeds total weight 24 and gives a conservative energy-ordering guarantee. It is not claimed optimal for training.
5. **Why no single-Z terms?** For n = 6 and capacity 3, the constant in the capacity deviation cancels. Other target capacities generally produce linear Z terms.
6. **Why can the identity term be omitted from the circuit?** It adds a global phase, but its 25.5 offset must be restored in reported energies.
7. **What does depth mean?** The number of cost-and-mixer repetitions: two parameters at p=1, four at p=2.
8. **Why can invalid schedules be measured?** Standard X mixing does not conserve the number of ones, and finite-depth states need not be ground states.
9. **Why is the mode different from the best sample?** A mode maximizes probability; the best feasible sample maximizes cut among observed valid strings. Neither is the average energy.
10. **What is the bit-ordering pitfall?** Our strings read x0 to x5; Qiskit displays q5 to q0. We reverse displayed strings and test an asymmetric graph to catch mistakes.
11. **Does successful COBYLA termination prove optimal angles?** No. It is a local stopping condition; some other starts reach the evaluation budget.
12. **What is actually guaranteed?** The encoding identity, the classical optimum and the sufficient penalty bound. QAOA's success probabilities are measured properties of these runs.

## Rehearsal task

Without code, calculate C(000111) = 6 and C(001110) = 18. Then explain why optimal probability 34.10% is compatible with observing at least one optimum among 4,096 shots. Rehearse once with a timer; keep the proof and the distinction between expectation, mode and best sample.
