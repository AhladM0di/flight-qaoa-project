# Stage-1 validation

Executed in the new Conda environment aeroq-flight-qaoa (Python 3.11.18, Qiskit 2.6.2).

Commands executed:

- `conda create -n aeroq-flight-qaoa python=3.11 pip -y`
- Environment Python: `python -m pip install -r requirements.txt`
- `python -m pip freeze > requirements-lock.txt`
- `python -m pip check`: no broken requirements.
- `python -m ipykernel install --user --name aeroq-flight-qaoa --display-name 'Python (aeroq-flight-qaoa)'`
- `python -m unittest discover -s tests -v`: all six tests passed.
- `python build_notebook.py`
- `python -m nbconvert --execute --to notebook --inplace flight_scheduling_qaoa.ipynb`: succeeded; all seven code cells executed without errors.
- `nbformat.validate`: passed; checked every code cell has an execution count and no error outputs.

The initial notebook execution exposed a string-escaping bug in the notebook generator. It was corrected and the entire notebook regenerated and executed successfully. Calling nbconvert directly as a Python module also avoids accidentally launching the base environment's Jupyter subcommand.

Both saved PNGs were visually inspected: flight labels, all edge weights, and three-flight window allocations are readable. Notebook structure and saved outputs were checked programmatically; the complete notebook has not been visually reviewed in a notebook UI.

Independent checks: all 64 scores match an unequal-bit calculation; separate balanced-subset enumeration from flight attributes yields optimum 18 and six optima; triangle upper-bound proof also gives 18. Total weight 24; remaining conflict 6.

All stage-1 execution occurred in the newly created environment. A second clean-environment recreation has not been run. No QUBO, Ising or QAOA validation is claimed yet.


# Part C validation — December 3, 2026

Commands (in the existing aeroq-flight-qaoa environment):

- `python -m unittest discover -s tests -v`: 14 tests pass.
- `python -m src.qubo`: exports exhaustive energies, QUBO matrix, penalty sweep and Hamiltonian coefficients.
- `python build_notebook.py`
- `python -m nbconvert --execute --to notebook --inplace flight_scheduling_qaoa.ipynb`: successful top-to-bottom execution.
- `nbformat.validate`: passed; all 10 code cells have execution counts and no error outputs.

At lambda 25, all 64 comparisons agree exactly (observed error 0, tolerance 1e-10); QUBO constant 225; Ising offset 25.5; full ground energy -18 with six feasible ground states. A complete matrix comparison and asymmetric instance check independently verify diagonal energies and qubit ordering. Boundary capacities, empty graphs, and invalid input checks pass.

An initial test expectation for strict feasible/infeasible ordering at lambda 3 was wrong. Exhaustive values showed the threshold is 10, because the closest invalid schedules have two or four ones (deviation one). The corrected test checks the tie at 10 and strict ordering at 11. No implementation mismatch was found in the Hamiltonian energies.

Notebook source before this update matched the prior committed source; only execution outputs differed. Existing teaching content was retained and Part C appended. No new figures were required for this derivation stage; the penalty table contains computed results. Complete notebook UI rendering has not been visually inspected; execution and output checks are programmatic. QAOA simulation remains unimplemented. No new dependencies were added.


# Part D validation — December 3, 2026

- `python -m unittest discover -s tests -v`: 20 tests pass.
- `python -m src.qaoa --depth 1`: executed after all circuit tests passed.
- `python -m src.qaoa --depth 2`: executed after p=1 completed successfully.
- `python build_notebook.py` and `python -m nbconvert --execute --to notebook --inplace flight_scheduling_qaoa.ipynb`: full notebook executes, including fresh runs at both depths.
- Notebook format validated; all 15 code cells executed with no error outputs.
- Exported probability CSVs were independently regenerated from saved circuit angles; all 64 probabilities match at each depth. Repeated fixed-seed sampling exactly reproduces the saved counts. Summary metrics recomputed from these distributions agree.
- The standalone experiments and notebook reruns reproduce the same expected energies (-3.4297238179356775 and -12.867428552023354) within 1e-9. Timing varies as expected.
- Circuit tests compare independent full-matrix cost/mixer evolution against Qiskit gate output up to global phase, test the identity extra layer, normalization/uniformity, seed reproducibility, no-feasible-sample handling, and angle validation.
- Probability figures and convergence figure inspected visually; histogram y limits adjusted to keep legends above the plotted outcomes. Full notebook UI rendering remains uninspected; saved outputs and execution are checked programmatically.
- Every optimizer restart is retained with termination status, including evaluation-budget limits. Both selected runs terminate successfully, which is not a proof of optimality.
- No additional dependencies, noise models, or hardware access. Comparison consolidation, final report pagination and clean-environment checks remain.


# Parts E and F validation — December 3, 2026

Commands executed in aeroq-flight-qaoa:

- `MPLBACKEND=Agg python -m src.comparison`: audited outcomes and generated CSV, JSON, Markdown comparison and figure.
- `python -m unittest discover -s tests -v`: all 22 tests passed, including stale-summary rejection and saved-record reconciliation.
- `python build_notebook.py`
- `python -m nbconvert --execute --to notebook --inplace flight_scheduling_qaoa.ipynb`: passed with fresh classical, QAOA and comparison results.
- Notebook format validation passed; all 19 code cells executed without error outputs.

Recomputed comparison rows exactly match the exported JSON. QAOA counts, probabilities, energies, score/feasibility labels and evaluation counts reconcile with their summaries. The comparison figure was visually inspected: zero-based axes, legible labels, the sample-size caveat, and random reference are present. All five requested figure types exist (two depth-specific histograms). Full notebook UI rendering is still not visually inspected.

Classical sample fractions and optimized expected energy are explicitly N/A. Its selected solution energy is -18. Timing scopes and overlapping optimizer component times are documented. Uniform sampling's near-certain best-of-4096 success is explained to prevent overinterpreting best-sample scores.

An initial unclosed-file ResourceWarning in the comparison reader was fixed with a context manager, then tests and notebook execution were repeated successfully. No dependencies added. Final report pagination and clean-environment submission checks remain.


# Final submission verification — December 4, 2026

## Clean-environment reproduction

Created a separate `aeroq-flight-qaoa-verify` Conda environment with Python 3.11 and installed `requirements-lock.txt`. `pip check` reported no broken requirements. A copied project directory without Git metadata or Python caches was used. All modules were regenerated in dependency order: classical, QUBO, QAOA p=1, QAOA p=2 and comparison. All 22 tests passed, then the notebook executed top to bottom using the verification environment's own kernel. No existing environment kernel was substituted.

All 64 probabilities at both depths match the development environment with maximum absolute difference zero; expected energies also match exactly. Fixed-seed counts are identical. `results/final_verification.json` records the environment, versions, numerical checks and platform. This verifies macOS Apple Silicon; cross-platform execution was not tested.

## Report and presentation

The report is finalized in `report.md` and `output/pdf/flight_scheduling_report.pdf`. It is exactly five pages, including references and AI-use disclosure. All five pages were rendered with Poppler and visually reviewed: equations, text, tables, figure captions and page footers are legible and not clipped. The PDF is regenerated by `scripts/build_report.py`, with optional pinned dependencies in `requirements-report.txt`. The first typesetting pass required normalizing math syntax for Matplotlib and shortening the last page; the final output passes the five-page check.

`presentation_outline.md` contains a six-minute sequence, speaker notes, actual results and twelve rehearsal questions. `SUBMISSION.md` maps the completed artifacts to the grading rubric.

## Final notebook and consistency

The final notebook executes all 19 code cells without errors and passes notebook format validation. An HTML export was rendered in a local headless browser and screenshots of the introduction and Parts A-F were reviewed, including mathematical expressions, the circuit, output tables and comparison chart. This supersedes the earlier historical notes that a rendered notebook had not been inspected.

`python scripts/verify_submission.py` checks the report's energies, percentages and angles against the saved experiments, all required figure files, PDF page count/captions/disclosure, executed notebook outputs, comparison export reconciliation and the clean-environment record. It passes. No experimental results were invented, and no hardware or speedup claim is made. Report formatting and reproduction checks previously marked pending are now complete.

Final actions remain with the student: read and understand the work, verify identifying details, and submit via the course's required channel. No course-system submission was performed.
