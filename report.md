# Flight Departure Scheduling Using QAOA
Ahlad Modi | CS4134: Quantum Computation and Information Processing | December 4, 2026

## 1. Abstract
This project models six synthetic flights as a balanced weighted Max-Cut problem and tests a quantum approximate optimization algorithm (QAOA) using noiseless simulation. Exhaustive enumeration proves an optimal cut of 18 out of total weight 24. A QUBO penalty encodes capacity, and its Ising Hamiltonian reproduces all 64 classical energies exactly in the tested arithmetic. Depths 1 and 2 both sample optimal schedules, with exact optimal-solution probabilities of 13.00% and 34.10%. The experiment demonstrates a verified encoding and probabilistic optimization, without claiming quantum speedup.

## 2. Introduction and problem statement
The task is to assign each flight to one of two departure windows, with exactly three flights in each. A vertex represents a flight; a weighted edge represents a preference to separate a pair. Flights AQ101–AQ103 use fictional corridor North; AQ104–AQ106 use South. Ground teams A, B and C are shared by pairs (AQ101, AQ104), (AQ102, AQ105) and (AQ103, AQ106), respectively. A shared corridor gives weight 3 and a shared team weight 2. These arbitrary soft penalties are not airport safety regulations. Exact clock times and sequencing within a window are outside the model.

![Synthetic conflict graph](results/conflict_graph.png)
*Figure 1. Six synthetic flights and nine conflict edges. Edge labels are penalty weights. Separating an edge's endpoints avoids its penalty.*

## 3. Weighted Max-Cut and classical baseline
Let $x_i\in\{0,1\}$ label flight $i$'s window. The indicator $x_i+x_j-2x_ix_j$ is one exactly when the bits differ. Count each unordered edge once:

$$C(x)=\sum_{(i,j)\in E}w_{ij}(x_i+x_j-2x_ix_j),\qquad \sum_{i=0}^{5}x_i=3.$$

Total weight is $W=24$, so remaining conflict is $24-C(x)$. Enumeration checks $2^6=64$ assignments; $\binom{6}{3}=20$ are feasible. Each corridor triangle cuts at most two weight-3 edges, contributing at most 6; three team edges contribute at most 6 together. Therefore $C\le18$. The feasible assignment `001110` attains 18: window 0 contains AQ101, AQ102, AQ106; window 1 contains AQ103, AQ104, AQ105. This proves optimality independently of the code. Six labeled optima represent three partitions up to swapping windows.

<!-- PAGEBREAK -->

## 4. QUBO formulation and penalty choice
Minimize negative cut plus a squared capacity penalty:

$$E(x)=-C(x)+\lambda\left(\sum_i x_i-3\right)^2.$$

Valid schedules incur zero penalty. A deviation of one flight incurs $\lambda$. Since $x_i^2=x_i$, expanding the penalty gives

$$\left(\sum_i x_i-3\right)^2=-5\sum_i x_i+2\sum_{i<j}x_ix_j+9.$$

Let $d_i=\sum_jw_{ij}$, with absent edges assigned weight zero. In an upper-triangular matrix convention, $E=x^TQx+c_Q$, where

$$Q_{ii}=-d_i-5\lambda,\qquad Q_{ij}=2w_{ij}+2\lambda\ (i<j),\qquad c_Q=9\lambda.$$

Lower-triangular entries are zero; this avoids double-counting pair terms. Here $d_i=8$. At the chosen $\lambda=25$, diagonal entries are -133, upper pair entries are 56, 54 or 50, and $c_Q=225$.

For any nonnegative weighted graph, $0\le C\le W$. An infeasible assignment has energy at least $-W+\lambda$, while every feasible assignment has energy at most zero. Thus $\lambda>W=24$ is sufficient to rank every feasible schedule below every infeasible one. It is conservative: this graph already has feasible ground states at zero penalty. Exhaustive testing finds that the stronger complete ordering requires $\lambda>10$ here, with a tie at 10. We retain 25 for a transparent guarantee, not as an optimized QAOA hyperparameter.

## 5. Ising Hamiltonian and theoretical prediction
In computational-basis notation, $Z|0\rangle=|0\rangle$ and $Z|1\rangle=-|1\rangle$. Therefore $\hat{x}_i=(I-Z_i)/2$ has the classical bit value as its eigenvalue. Substitution yields

$$\hat{x}_i+\hat{x}_j-2\hat{x}_i\hat{x}_j=\frac{I-Z_iZ_j}{2}.$$

For six qubits and capacity three, $\sum_i\hat{x}_i-3I=-\frac12\sum_iZ_i$. Using $Z_i^2=I$,

$$\lambda\left(\sum_i\hat{x}_i-3I\right)^2=\frac{\lambda}{4}\left(6I+2\sum_{i<j}Z_iZ_j\right).$$

Combining the negative cut and penalty gives

$$H_C=\left(-\frac{W}{2}+\frac{3\lambda}{2}\right)I+\frac12\sum_{(i,j)\in E}w_{ij}Z_iZ_j+\frac{\lambda}{2}\sum_{i<j}Z_iZ_j.$$

The central prediction is $H_C|x\rangle=E(x)|x\rangle$. At $\lambda=25$, the identity offset is 25.5, and pair coefficients are 14 (corridor), 13.5 (team), or 12.5 (absent edge). Capacity introduces interactions on all pairs. The code stores $H'=H_C-25.5I$ and the offset separately. Omitting the identity changes cost evolution only by a global phase; it must be restored in energy comparisons. Ground energy is -43.5 for $H'$ and -18 for $H_C$.

<!-- PAGEBREAK -->

## 6. QAOA methodology and implementation
Prepare $|+\rangle^{\otimes6}$ with six Hadamard gates, then apply $p$ cost/mixer layers, with rightmost operators acting first:

$$|\psi\rangle=U_M(\beta_p)U_C(\gamma_p)\cdots U_M(\beta_1)U_C(\gamma_1)|+\rangle^{\otimes6},$$

$$U_C(\gamma)=e^{-i\gamma H'},\qquad U_M(\beta)=e^{-i\beta\sum_iX_i}.$$

A pair term $J_{ij}Z_iZ_j$ is implemented by `rzz(2*gamma*J_ij, i, j)` and each mixer term by `rx(2*beta, i)`. These factors of two follow from $R_{ZZ}(\theta)=e^{-i\theta ZZ/2}$ and $R_X(\theta)=e^{-i\theta X/2}$. Cost terms commute, so no Trotter approximation is needed. Cost phases alone do not alter measurement probabilities; mixing enables interference. The X mixer does not preserve capacity.

Qiskit `Statevector.from_instruction` performs noiseless simulation. SciPy COBYLA minimizes the full expected energy, including the identity offset:

$$F(\boldsymbol{\gamma},\boldsymbol{\beta})=\langle\psi|H_C|\psi\rangle=\sum_xP(x)E(x).$$

| Setting | Value |
|---|---|
| Qubits; depths; capacity penalty | 6; $p=1,2$; $\lambda=25$ |
| Optimizer budget | Four starts per depth; 500 evaluations per start |
| COBYLA settings | Initial radius 0.4; tolerance $10^{-6}$ |
| Initial variables | $u=14\gamma$ and $\beta$, independently uniform on $[0,\pi]$ |
| Initialization seeds | 4135 for $p=1$; 4136 for $p=2$ |
| Measurement seeds; shots | 14135 and 14136; 4,096 per depth |
| Recorded versions | Python 3.11; Qiskit 2.6.2; NumPy 2.4.6; SciPy 1.17.1 |

The gamma scaling is a numerical parameterization, not a change to the physical Hamiltonian; reported gamma values are $u/14$. Initial ranges are not optimization bounds. Selection uses the lowest final objective among starts. Every start's termination status is saved, including budget-limited runs. The selected runs terminate successfully, which does not certify globally optimal angles. Training uses exact expectations; measurements are sampled only afterward.

### Reproducibility and correctness checks
The main artifact is `flight_scheduling_qaoa.ipynb`; `src/` contains reusable classical, QUBO, QAOA and comparison code. Install the locked dependencies in Python 3.11 using the README's Conda instructions. From the project directory, run:

```text
python -m unittest discover -s tests -v
python -m nbconvert --execute --to notebook --inplace \
  flight_scheduling_qaoa.ipynb
```

All 22 tests pass. All 64 direct QUBO, matrix QUBO and Hamiltonian energies agree with observed error zero (tolerance $10^{-10}$). Circuit states match independent dense matrix evolution up to global phase at both depths. An asymmetric instance tests bit ordering: project strings are $x_0\ldots x_5$, while Qiskit labels display $q_5\ldots q_0$. Sampling is reproducible with the fixed seeds. Comparison tables reject stale metrics by recomputing from outcome records.

<!-- PAGEBREAK -->

## 7. Experimental results
Exact enumeration returns cut 18 and energy -18. Both QAOA samples contain a feasible cut-18 schedule, so both best-sample approximation ratios $C_{\rm best}/18$ equal one. Expected energy, the mode and the best sampled schedule are different statistics:

| Quantity | Exact enumeration | QAOA $p=1$ | QAOA $p=2$ |
|---|---:|---:|---:|
| Best feasible cut / ratio | 18 / 1 | 18 / 1 | 18 / 1 |
| Optimized expected energy | N/A | -3.429724 | -12.867429 |
| Exact feasible probability | N/A | 67.98% | 95.20% |
| Sampled feasible fraction | N/A | 69.29% | 94.46% |
| Exact optimal probability | N/A | 13.00% | 34.10% |
| Sampled optimal fraction | N/A | 13.21% | 32.32% |
| Mode's cut score | N/A | 6 | 18 |

N/A indicates no measurement distribution or variational objective for the exact solver. Its selected solution energy is -18, not an optimized expected energy. The six optimal strings are `001110`, `010101`, `011100`, `100011`, `101010` and `110001` in flight order. All contribute to optimal probability. The $p=1$ modes are `000111` and `111000`; the $p=2$ modes are the six optima. Both samples include the optimal allocation `011100`: window 0 has AQ101, AQ105, AQ106; window 1 has AQ102, AQ103, AQ104.

| Depth | Best-found gamma (radians) | Best-found beta (radians) |
|---|---|---|
| 1 | 0.104508255 | 1.313080728 |
| 2 | 0.149172243, 0.144488652 | 1.014688188, 0.714870393 |

![Classical and QAOA comparison](results/classical_qaoa_comparison.png)
*Figure 2. Left: best feasible cut, with QAOA using 4,096 shots per depth. Right: exact optimal probabilities and observed fractions. The dashed line is the theoretical uniform-random probability $6/64=9.375\%$, not another measured experiment.*

Neither expected energy reaches -18. Finite depth and limited local optimization can leave such a gap; this experiment does not isolate their individual effects. Finite-shot randomness explains differences between exact probabilities and sampled fractions even without hardware noise. Depth two performed better in these seeded runs, but this is not a guarantee for other initializations or instances.

<!-- PAGEBREAK -->

## 8. Interpretation, timing and limitations
Uniform independent draws find at least one optimum in $S$ shots with probability $1-(58/64)^S$, effectively one at $S=4096$. Therefore merely sampling an optimum is weak evidence on this tiny instance. Higher per-shot optimal probabilities provide useful context, but exclude training cost and do not establish computational advantage.

![QAOA convergence](results/qaoa_convergence.png)
*Figure 3. Best-so-far expected energy within each of four starts. Dashed lines mark the exact ground energy -18. Runs are shown separately rather than concatenated into a misleading single trajectory.*

Single-run local timings are descriptive: enumeration takes about 0.1 ms; QAOA takes approximately 1–2 seconds overall. Exact values and component times are in `results/classical_qaoa_comparison.csv`. QAOA totals include setup, four starts, final-state preparation, sampling and summarization. Both methods exclude imports, plots and export. Optimizer wall time already includes circuit construction, simulation, expectation calculation and bookkeeping; these must not be added again. The timing scopes differ, and no quantum speedup is claimed.

The graph is small, symmetric and synthetic. It ignores actual separation requirements, exact times, delays and within-window sequencing. Its unconstrained optimum already meets capacity, so it is not a difficult test of constraint enforcement; a separate star-graph test checks the need for penalties on other instances. The conservative penalty may hinder optimization, but no QAOA penalty-tuning study was conducted. There is no hardware noise model, multi-instance study or global-angle optimality certificate. The notebook contains the full measurement histograms and allocation figure in addition to the report's selected figures.

## 9. Conclusion
The project verifies a balanced scheduling-to-QUBO-to-Ising mapping, proves the exact optimum independently, and implements noiseless QAOA with reproducible parameters and samples. Both depths sample optimal schedules; depth two gives higher feasible and optimal probabilities in the reported experiments. The evidence supports correctness and an educational demonstration, rather than scalability or quantum advantage.

## 10. References
[1] NordIQuEst. [Solving Flight Scheduling Optimization using QAOA](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html). Learning reference for tail assignment via Exact Cover; this project's formulation is different. Accessed December 2, 2026.

[2] IBM Quantum. [SparsePauliOp](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.SparsePauliOp), [QuantumCircuit](https://quantum.cloud.ibm.com/docs/en/api/qiskit/2.3/qiskit.circuit.QuantumCircuit), and [Statevector](https://quantum.cloud.ibm.com/docs/en/api/qiskit/2.3/qiskit.quantum_info.Statevector) API documentation. Accessed December 3, 2026.

[3] SciPy. [minimize(method='COBYLA')](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-cobyla.html). Optimizer settings and termination semantics. Accessed December 3, 2026.

## AI-use disclosure
OpenAI Codex assisted with project code, mathematical derivations, automated testing, experiment execution, figures, and report/presentation drafting. The numerical results come from the supplied code and recorded noiseless simulations. 
