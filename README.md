# Flight departure scheduling with QAOA

**Current milestone: Parts A–F complete.** The model, noiseless QAOA, consolidated comparison and all five requested figure types are implemented. Final report formatting and submission checks remain.

Main artifact: `flight_scheduling_qaoa.ipynb` (executed teaching notebook).

## Setup

A dedicated Conda environment `aeroq-flight-qaoa` was created with Python 3.11.

```bash
conda activate aeroq-flight-qaoa
cd flight-qaoa-project
jupyter lab flight_scheduling_qaoa.ipynb
```

Select **Python (aeroq-flight-qaoa)**. To recreate elsewhere, from this project directory:

```bash
conda env create -f environment.yml
conda activate aeroq-flight-qaoa
python -m pip install -r requirements-lock.txt
python -m ipykernel install --user --name aeroq-flight-qaoa --display-name 'Python (aeroq-flight-qaoa)'
```

`requirements.txt` states supported dependency ranges, including Qiskit 2.x for later stages. `requirements-lock.txt` records the actual installed versions. The dataset is fixed and uses no randomness. Runtime measurements are not deterministic.

## Run and verify

```bash
python -m unittest discover -s tests -v
MPLBACKEND=Agg python -m src.classical
python -m src.qubo
python -m src.qaoa --depth 1
python -m src.qaoa --depth 2
MPLBACKEND=Agg python -m src.comparison
python -m nbconvert --execute --to notebook --inplace flight_scheduling_qaoa.ipynb
```

To rebuild notebook source (overwrites saved outputs), run `python build_notebook.py`, then execute it again.

## Computed classical results

- 6 flights; 9 edges; total conflict weight 24.
- 64 assignments; 20 meet the 3/3 capacity constraint.
- Optimal cut 18; residual same-window conflict 6.
- Six optimal labeled assignments (three partitions up to window swapping).
- One optimum `001110`: window 0 = AQ101, AQ102, AQ106; window 1 = AQ103, AQ104, AQ105.
- Each of two weight-3 triangles contributes at most 6, and three weight-2 matching edges at most 6: an independent upper bound of 18 is attained.

All bitstrings use flight order x0,...,x5, not Qiskit's displayed high-to-low qubit order.

## Files

- `src/classical.py`: fixed data, explained edge construction, enumeration, figures and exports.
- `tests/test_classical.py`, `tests/test_qubo.py`, `tests/test_qaoa.py`, and `tests/test_comparison.py`: 22 tests covering classical scores, QUBO/Ising equivalence, bit ordering, offsets and penalty behavior.
- `src/qubo.py`: direct QUBO energy, upper-triangular matrix, Qiskit Hamiltonian and exhaustive validation.
- `notebook_part_c.py`: derivations and executable Part C teaching cells.
- `results/`: all 64 assignments, dataset, edge reasons, computed summary, figures, and validation log.
- `environment.yml`, `requirements.txt`, `requirements-lock.txt`: environment setup.
- `report.md`, `presentation_outline.md`: clearly marked work-in-progress drafts.

## Limits and reference

Corridor/team weights are fictional teaching preferences, not real airport separation regulations. This model omits within-window timing, delays and operational constraints. Experiments use noiseless local statevectors; no hardware run or quantum advantage is claimed.

[NordIQuEst tutorial](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html) provides learning context for tail assignment via Exact Cover; our model is balanced weighted Max-Cut.

## AI assistance

OpenAI Codex assisted with code generation, testing, mathematical explanations, and draft documentation. The student should review and understand these materials before submission.

## Part C results

At penalty 25, the QUBO constant is 225 and the Ising identity offset is 25.5. Direct QUBO, matrix QUBO and Qiskit Hamiltonian energies agree on all 64 assignments with maximum observed absolute error 0. The full ground energy is -18 with the same six feasible optimal assignments as the classical baseline.

`results/energy_validation.csv` records every comparison; `qubo_matrix.csv` stores upper-triangular Q; `qubo_summary.json` records offsets and Pauli coefficients; `penalty_sweep.csv` records the tested penalties.

This symmetric graph already has feasible ground states at zero penalty. The stronger property that every feasible assignment beats every infeasible one requires lambda > 10 for this instance. Lambda > 24 is a conservative graph-independent sufficient bound based on total weight. We retain 25 for the initial encoding; it is not claimed to be best for QAOA optimization. A separate star-graph test demonstrates an instance that needs a positive penalty.

## Part D: noiseless QAOA

`src/qaoa.py` builds Hadamard, RZZ cost, and RX mixer layers. COBYLA minimizes exact expected energy with penalty 25. Four starts and at most 500 evaluations per start are used at each depth; scaled gamma parameters improve numerical conditioning. Exact probabilities and 4,096-shot measurement frequencies are recorded separately. Seeds, angles, optimizer status for every start, package versions and separated timings are in `results/qaoa_p*_summary.json`. All 64 probabilities and counts are in the corresponding CSVs. The notebook reruns both experiments and generates figures through `src/qaoa_plots.py`.

| Metric | p=1 | p=2 |
|---|---:|---:|
| Expected energy | -3.429724 | -12.867429 |
| Best feasible sampled cut | 18 | 18 |
| Exact feasible probability | 67.98% | 95.20% |
| Exact optimal probability | 13.00% | 34.10% |
| Sampled feasible fraction | 69.29% | 94.46% |
| Sampled optimal fraction | 13.21% | 32.32% |

The most-probable p=1 assignments have cut 6, although optimal cut-18 schedules were also sampled. The p=2 modes are the six optimal assignments. Neither expected energy reaches the ground energy -18. These are best-found local optimization results, not certified optimal parameters. Fixed-seed results reproduce in the recorded environment; times and possibly optimizer paths can change across machines and library versions.

Remaining: format the 3–5 page report, finish the presentation material, and perform final clean-environment submission checks.

## Parts E and F: comparison and figure set

`src/comparison.py` audits all saved outcome rows against the model and recomputes the metrics before producing `results/classical_qaoa_comparison.csv`, `.json`, `.png` and `results/comparison.md`. Stale metrics cause validation failure. The notebook's final section runs this comparison after fresh QAOA experiments. Blank CSV fields / JSON null mean not applicable, not zero.

Classical enumeration has no measurement fraction or optimized expected energy: it deterministically returns an optimum with energy -18. All methods found cut 18, but the best-of-4,096 statistic alone is weak on this six-bit instance. Even uniform random sampling would almost certainly observe an optimum in that many shots. Exact per-shot optimal probabilities (13.00% and 34.10%, versus uniform 9.375%) provide additional context. No quantum speedup is claimed.

All five required visualization types are linked from the notebook: weighted graph, exact optimal allocation, measurement histograms, classical/QAOA comparison and convergence. QAOA timing components are recorded separately; optimizer wall time already includes the simulation sub-times. Runtime numbers are descriptive single-run local timings with different scopes, not hardware benchmarks.
