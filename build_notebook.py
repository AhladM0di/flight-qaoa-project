"""Recreate the teaching notebook; execution is a separate documented command."""
from pathlib import Path
import nbformat as nbf
nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
nb.cells = [
md(r'''# Flight departure scheduling using weighted Max-Cut
## Stage 1: dataset and exact classical baseline (Parts A and B)
Six synthetic flights are assigned to two windows with exactly three flights each.
The exact optimum is **18 conflict-weight units separated**, out of total weight **24**;
**6 units remain within windows**. There are 20 feasible labeled assignments and six optima.
These claims are recomputed below. No QAOA experiment has been performed yet.

## Goal and assumptions
A vertex is a flight; an edge is a modeled preference to separate two flights.
These are arbitrary, nonnegative teaching penalties, **not airport separation regulations**.
Windows have no actual clock times, and the model does not schedule flights within a window.
Weights describe soft conflicts: some can remain in a feasible schedule.

Learning reference: [NordIQuEst tutorial](https://nordiquest.net/application-library/training-material/qas2024/notebooks/flight_scheduling_optimization_qaoa.html).
That tutorial treats tail assignment via Exact Cover. Here the decision is a departure window, using balanced weighted Max-Cut.'''),
md('''## Setup
Select the **Python (aeroq-flight-qaoa)** kernel. Run all cells from the project directory.
The dataset and layout are fixed, so no random seed is needed in this stage.
Future stochastic experiments will use fixed seeds.'''),
code(r'''from pathlib import Path
import sys
import json
import platform
from importlib.metadata import version
import matplotlib.pyplot as plt
from IPython.display import display, Markdown
from src.classical import FLIGHTS, EDGES, cut_score, solve, graph_figure, allocation_figure, export_results
plt.rcParams.update({'font.size': 11, 'figure.dpi': 110})
print('Python:', platform.python_version())
print('Interpreter:', sys.executable)
for package in ['numpy', 'scipy', 'matplotlib', 'networkx', 'qiskit']:
    print(package, version(package))'''),
md(r'''## Part A: dataset and graph
**Intuition:** flights sharing a fictional corridor or ground team are preferable in different windows.
**Mathematics:** for every distinct pair $i<j$,
$$w_{ij}=3\mathbf{1}[\text{same corridor}]+2\mathbf{1}[\text{same team}].$$
Only positive-weight pairs form edges. We count each unordered pair once.
**Example:** AQ101 and AQ102 share North, so their edge weight is 3. AQ101 and AQ104 share team A, so their weight is 2. AQ101 and AQ105 share neither and have no edge.
**Code:** `build_edges` uses `combinations` to examine each pair and records both the weight and its reason.'''),
code(r'''display(Markdown('| Index | Flight | Corridor | Ground team |\n|---|---|---|---|\n' + '\n'.join(
    f"| {i} | {f['flight']} | {f['corridor']} | {f['team']} |" for i,f in enumerate(FLIGHTS))))
display(Markdown('| Pair | Weight | Reason |\n|---|---|---|\n' + '\n'.join(
    f"| {FLIGHTS[i]['flight']}–{FLIGHTS[j]['flight']} | {w} | {reason} |" for i,j,w,reason in EDGES)))
print('Total edge weight:', sum(w for _,_,w,_ in EDGES))'''),
code(r'''fig = graph_figure()
plt.show()'''),
md('''**Professor question:** Are these weights measured airport safety constraints?  
**Answer:** No. They are explicitly synthetic soft preferences for a small optimization experiment. Real operational scheduling needs validated rules and substantially more constraints.'''),
md(r'''## Part B: exact classical baseline
**Intuition:** try every assignment and keep the best one with three flights per window.
Let $x_i=0$ mean window 0 and $x_i=1$ mean window 1, with $\sum_i x_i=3$.
For binary inputs, $x_i+x_j-2x_ix_j$ is 1 precisely when they differ:

| $x_i$ | $x_j$ | Cut indicator |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

$$C(x)=\sum_{(i,j)\in E} w_{ij}(x_i+x_j-2x_ix_j).$$
The remaining conflict is $R(x)=W-C(x)$, where $W=\sum w_{ij}=24$.
Because $W$ is constant, maximizing $C$ minimizes $R$.

**Example:** `000111` separates the two corridors, cutting only three team edges: $C=3(2)=6$.
`001110` cuts four corridor edges and three team edges: $C=4(3)+3(2)=18$.
Strings here read **$x_0x_1\cdots x_5$ in flight order**. Later, Qiskit displayed bitstrings require reversal before using this convention.

**Code:** `product((0,1), repeat=6)` enumerates $2^6=64$ assignments. Filtering `sum(x)==3` leaves $\binom63=20$. `solve()` preserves every optimal assignment instead of hiding ties.'''),
code(r'''rows, summary = solve()
print(json.dumps(summary, indent=2))
display(Markdown('| Feasible assignment (flight order) | Cut score |\n|---|---|\n' + '\n'.join(
    f"| {r['bits']} | {r['cut']} |" for r in rows if r['feasible'])))
best = summary['optimal_assignments'][0]
for window in (0, 1):
    print(f'Window {window}:', ', '.join(f['flight'] for f,b in zip(FLIGHTS,best) if int(b)==window))'''),
code(r'''fig = allocation_figure(best)
plt.show()'''),
md(r'''### Why 18 is provably optimal
Each corridor forms a triangle. Any two-window cut can separate at most two of its three edges, contributing at most $2\times3=6$. Two triangles contribute at most 12.
The three team edges contribute at most $3\times2=6$. Hence **every assignment has $C\le18$**.
The feasible assignment `001110` attains 18, proving the constrained optimum independently of the search.
Swapping window labels leaves the cut unchanged. Six optimal labeled assignments therefore represent three distinct unlabeled partitions.

**Professor question:** Why use classical enumeration if the project is about QAOA?  
**Answer:** It supplies exact ground truth at six variables, allowing honest evaluation of approximate quantum results. Its cost grows as $O(2^n|E|)$, so this demonstration does not establish scalable scheduling or quantum advantage.'''),
md('''## Checks and saved results
The tests independently compare the polynomial to a direct unequal-bit calculation on all 64 assignments, enumerate balanced subsets using a separate resource-based score, check complement symmetry, and check known examples and capacities.
Timing covers only enumeration and selection; it excludes imports, plotting, and file writing and varies between runs.'''),
code(r'''import unittest
suite = unittest.defaultTestLoader.discover('tests')
result = unittest.TextTestRunner(verbosity=2).run(suite)
assert result.wasSuccessful()
assert summary['total_assignments'] == 64 and summary['feasible_assignments'] == 20
assert summary['optimal_cut'] == 18
saved = export_results(Path('results'))
plt.close('all')
print('Saved all assignments, dataset, edge reasons, summary, and both figures in results/.')'''),
md('''## What to understand before the next stage
1. A cut edge means its flights are in different windows, so its penalty is avoided.
2. Capacity is a hard filter here; the objective alone does not enforce it.
3. The optimum separates 18 of 24 weight units, not all conflicts.
4. Multiple bitstrings can be equally optimal, including complementary assignments.

**Remaining:** QUBO penalty selection, Ising derivation and all-bitstring energy verification, QAOA at depths 1 and 2, measured comparisons, and the final report and presentation. This notebook intentionally stops after Parts A and B.''')]
from notebook_part_c import cells as part_c_cells
nb.cells[-1].source = nb.cells[-1].source.split('**Remaining:**')[0] + 'Continue to Part C below for the energy encoding.'
nb.cells.extend(part_c_cells())
nb.cells[0].source = nb.cells[0].source.replace('## Stage 1: dataset and exact classical baseline (Parts A and B)', '## Parts A–C: classical baseline, QUBO, and Ising encoding')
from notebook_part_d import cells as part_d_cells
nb.cells.extend(part_d_cells())
nb.cells[0].source = nb.cells[0].source.replace('Parts A–C: classical baseline, QUBO, and Ising encoding', 'Parts A–D: classical baseline, energy encoding, and noiseless QAOA').replace('No QAOA experiment has been performed yet.', 'Part D runs noiseless QAOA at p=1 and p=2 with fixed seeds.')
from notebook_part_ef import cells as part_ef_cells
nb.cells.extend(part_ef_cells())
nb.cells[0].source = nb.cells[0].source.replace('Parts A–D: classical baseline, energy encoding, and noiseless QAOA', 'Parts A–F: verified model, noiseless QAOA, and classical comparison')
nb.cells.append(md('''## Final submission and AI-use disclosure
The completed five-page report is `output/pdf/flight_scheduling_report.pdf`; its editable source is `report.md`. `presentation_outline.md` contains a six-minute explanation and rehearsal questions. `README.md` gives locked Conda setup and execution commands; `SUBMISSION.md` maps the deliverables to the grading rubric.

The project was reproduced in a separate Python 3.11 Conda environment, including all experiments, 22 tests and top-to-bottom notebook execution. Timing varies between runs. Numerical results and fixed-seed counts were reconciled. `results/final_verification.json` records the clean-environment check.

OpenAI Codex assisted with code, derivations, automated testing, experiment execution, figures and report/presentation writing. The results come from the supplied code and recorded noiseless simulations. The student should understand the submitted material and retain this disclosure. No hardware run, noise experiment or quantum speedup is claimed.
'''))
nb.metadata = {'kernelspec': {'display_name': 'Python (aeroq-flight-qaoa)', 'language': 'python', 'name': 'aeroq-flight-qaoa'}, 'language_info': {'name': 'python', 'version': '3.11'}}
nbf.validate(nb)
nbf.write(nb, Path(__file__).parent/'flight_scheduling_qaoa.ipynb')
