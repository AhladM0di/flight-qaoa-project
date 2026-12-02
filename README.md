# Flight departure scheduling with QAOA

**Current milestone: Parts A and B complete.** QUBO and quantum experiments are intentionally deferred until the classical results are reviewed.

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
- `tests/test_classical.py`: six tests, including exhaustive scoring checks and independently calculated optimum.
- `results/`: all 64 assignments, dataset, edge reasons, computed summary, figures, and validation log.
- `environment.yml`, `requirements.txt`, `requirements-lock.txt`: environment setup.
- `report.md`, `presentation_outline.md`: clearly marked stage-1 drafts.

## Limits and reference

Corridor/team weights are fictional teaching preferences, not real airport separation regulations. This model omits within-window timing, delays and operational constraints. No quantum experiment or quantum advantage is claimed.

[NordIQuEst tutorial](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html) provides learning context for tail assignment via Exact Cover; our model is balanced weighted Max-Cut.

## AI assistance

OpenAI Codex assisted with code generation, testing, mathematical explanations, and draft documentation. The student should review and understand these materials before submission.
