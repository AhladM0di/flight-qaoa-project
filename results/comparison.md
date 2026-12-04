# Classical versus noiseless QAOA

| Metric | Exact enumeration | QAOA p=1 | QAOA p=2 |
|---|---:|---:|---:|
| Best feasible cut | 18 | 18 | 18 |
| Best-solution approximation ratio | 1 | 1 | 1 |
| Measurement shots | N/A | 4096 | 4096 |
| Sampled feasible fraction | N/A | 0.692871 | 0.94458 |
| Exact feasible probability | N/A | 0.679807 | 0.95202 |
| Exact optimal probability | N/A | 0.129984 | 0.341048 |
| Sampled optimal fraction | N/A | 0.13208 | 0.323242 |
| Optimized expected energy | N/A | -3.42972 | -12.8674 |
| Returned solution energy (classical) | -18 | N/A | N/A |
| Execution time (seconds; scopes differ) | 8.7083e-05 | 0.945281 | 1.7804 |
| Objective evaluations / enumerated assignments | 64 | 1136 | 1572 |

N/A means not applicable: enumeration does not draw measurement samples or optimize a state distribution. It deterministically returns an optimum with energy -18; this is not an optimized expected energy. The 20/64 feasible enumeration candidates are not a sampled success fraction. QAOA best-cut values depend on the stated shot count; ratio 1 does not mean every shot is optimal.

Execution scopes: classical time covers enumeration and selection. QAOA total time includes setup, four optimizer starts, final state preparation, sampling and result summarization; both exclude imports, plotting and file export. Optimizer wall time already includes circuit construction, statevector simulation, expectation evaluation and bookkeeping. Component times must not be added again to that total. These single-run local simulation times are descriptive, not evidence of quantum speedup. Objective evaluations at different depths have different computational cost.

Uniform random sampling has exact feasible probability 20/64 and optimal probability 6/64. It is a mathematical reference, not an additional measured experiment. At 4,096 draws even uniform sampling has probability 1-(58/64)^4096 of observing at least one optimum (effectively one). Thus best-of-many cut score alone is a weak performance measure on this tiny problem; per-shot probabilities provide important context.
