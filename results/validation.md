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
