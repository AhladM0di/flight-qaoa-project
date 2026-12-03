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
