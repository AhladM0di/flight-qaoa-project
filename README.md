# Flight departure scheduling with noiseless QAOA

Completed CS4134 class project: six synthetic flights, two equally sized departure windows, weighted Max-Cut, a verified QUBO/Ising encoding, and noiseless QAOA at depths 1 and 2.

## Submission files

- **Main artifact:** [executed teaching notebook](flight_scheduling_qaoa.ipynb).
- **Report:** [five-page PDF](output/pdf/flight_scheduling_report.pdf); editable source: [report.md](report.md).
- **Presentation:** [six-minute outline, speaker notes and questions](presentation_outline.md).
- **Evidence:** [comparison](results/comparison.md), [validation record](results/validation.md), and [final verification](results/final_verification.json).
- **Submission guide:** [SUBMISSION.md](SUBMISSION.md).

The notebook contains the derivations, numerical examples, code, figures, results and professor-style questions. The report includes labelled figures, limitations, references and AI-use disclosure. Only noiseless local simulation was performed; no quantum speedup is claimed.

## Setup from a clean machine

Install Conda first. Clone the repository (GitHub access is required because it is private), then create the environment from the project root:

```bash
git clone https://github.com/AhladM0di/flight-qaoa-project.git
cd flight-qaoa-project
conda env create -f environment.yml
conda activate aeroq-flight-qaoa
python -m pip check
python -m ipykernel install --user --name aeroq-flight-qaoa \
  --display-name 'Python (aeroq-flight-qaoa)'
jupyter lab flight_scheduling_qaoa.ipynb
```

Select **Python (aeroq-flight-qaoa)** and **Restart Kernel and Run All Cells**. If the environment already exists, activate it instead of creating it again. For an alternative environment name, use `conda env create -n YOUR_ENV -f environment.yml` and register that environment's kernel.

`environment.yml` installs Python 3.11 and the exact packages in `requirements-lock.txt`. `requirements.txt` gives supported package ranges. The lock was verified on macOS Apple Silicon in a new environment named `aeroq-flight-qaoa-verify`; other platforms have not been tested. Report-generation packages are optional and separate from the experiment dependencies.

## Run from the terminal

From the project root with the environment active:

```bash
python -m unittest discover -s tests -v
python -m nbconvert --execute --to notebook --inplace \
  flight_scheduling_qaoa.ipynb
```

The full notebook regenerates experiments and figures. The shipped result records support the comparison integration tests even before rerunning. If results have been removed, first regenerate the module outputs in this order:

```bash
MPLBACKEND=Agg python -m src.classical
python -m src.qubo
python -m src.qaoa --depth 1
python -m src.qaoa --depth 2
MPLBACKEND=Agg python -m src.comparison
python -m unittest discover -s tests -v
```

Module commands regenerate tabular evidence and the classical/comparison figures; the full notebook also regenerates QAOA probability and convergence plots. `python build_notebook.py` rebuilds notebook source and clears its outputs; execute it afterward to restore results.

## Main results

Exact enumeration checks 64 assignments; 20 satisfy capacity. The optimum is 18 out of total conflict weight 24, leaving residual conflict 6. There are six optimal labeled assignments. A triangle argument independently proves the bound.

| Metric | Exact solver | QAOA p=1 | QAOA p=2 |
|---|---:|---:|---:|
| Best feasible cut | 18 | 18 | 18 |
| Best-solution ratio | 1 | 1 | 1 |
| Optimized expected energy | N/A | -3.429724 | -12.867429 |
| Exact feasible probability | N/A | 67.98% | 95.20% |
| Exact optimal probability | N/A | 13.00% | 34.10% |
| Sampled feasible fraction | N/A | 69.29% | 94.46% |
| Sampled optimal fraction | N/A | 13.21% | 32.32% |

Classical enumeration has no measurement distribution; its returned solution energy is -18. Both QAOA samples use 4,096 shots, four optimizer starts, fixed seeds and penalty 25. The p=1 modes have cut 6; the p=2 modes are the six optima. These are best-found local optimization results, not globally certified angles. Uniform random sampling would also almost certainly find an optimum in 4,096 draws on this instance; per-shot probabilities provide important context.

At penalty 25, all 64 direct QUBO, matrix and Qiskit Hamiltonian energies agree (observed maximum error zero). QUBO constant: 225; Ising identity offset: 25.5. The generic sufficient penalty bound is lambda > 24. This specific symmetric graph already has feasible ground states at zero penalty; ranking every feasible state below every infeasible one requires lambda > 10. The notebook explains why these statements differ.

## Implementation and outputs

- `src/classical.py`: dataset, explained edges, exact enumeration and figures.
- `src/qubo.py`: direct energy, upper-triangular QUBO matrix, Ising operator and exhaustive checks.
- `src/qaoa.py`: Hadamard/RZZ/RX circuits, COBYLA, exact expectations and finite-shot sampling.
- `src/qaoa_plots.py`, `src/comparison.py`: plots and audited comparison exports.
- `tests/`: 22 tests, including independent matrix evolution, bit ordering, sampling reproducibility and stale-result detection.
- `results/`: all assignments, edge reasons, energies, probabilities/counts, angles, restart status, convergence histories, timings and six PNGs covering all five required figure types.
- `build_notebook.py`, `notebook_part_*.py`: reproducible notebook source.
- `scripts/build_report.py`: renders `report.md` to the five-page PDF.

All bitstrings in the report are in flight order x0,...,x5; Qiskit display strings are reversed. Times are measured per run and vary. Optimizer wall time includes its simulation sub-times; do not add overlapping components again. Fixed-seed numerical results reproduce in the tested environment, but optimizer paths can vary across platforms or dependency versions.

## Rebuild the PDF (optional)

The ready-made PDF requires no extra installation to read. To regenerate it:

```bash
python -m pip install -r requirements-report.txt
python scripts/build_report.py
```

This builds from `report.md` and the current figure files, with equations rendered by Matplotlib. It enforces a five-page output. Changing narrative results requires updating the report source to match the regenerated experiments; use `python scripts/verify_submission.py` to check the recorded numerical claims. Temporary equation images and page previews go in ignored `tmp/`.

## Limits and AI assistance

Conflict weights are fictional teaching preferences, not real airport separation regulations. The model omits exact times, delays and within-window sequencing. No noise model, hardware run or quantum advantage is claimed. The [NordIQuEst tutorial](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html) provides learning context for tail assignment via Exact Cover; this project instead uses balanced weighted Max-Cut.

OpenAI Codex assisted with code, mathematical explanations, testing, experiment execution, figures and report/presentation writing. The student should read and understand the submitted work and retain an accurate disclosure.
