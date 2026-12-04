"""Computed comparison and interpretation cells for Parts E and F."""
import nbformat as nbf
md,code=nbf.v4.new_markdown_cell,nbf.v4.new_code_cell


def cells():
    return [
md(r'''## Part E: exact classical versus noiseless QAOA
### 1. Define a fair comparison
**Intuition:** finding one excellent schedule is different from reliably producing excellent schedules. Compare both solution quality and frequency.
For the feasible best observed schedule, define
$$r=C_{\rm best}/C_{\rm opt},\qquad C_{\rm opt}=18.$$
For a QAOA output distribution,
$$P_{\rm feasible}=\sum_{x:\sum_i x_i=3}P(x),\qquad
P_{\rm optimal}=\sum_{x:\sum_i x_i=3,\ C(x)=18}P(x).$$
Finite-shot fractions instead divide the corresponding counts by 4,096. Expected energy remains $\sum_xP(x)E(x)$, including invalid schedules and the identity offset.

**Example:** a feasible cut of 14 has approximation ratio $14/18\approx0.778$. A best-sample ratio of 1 does not imply optimal probability 1.

**Code:** `load_comparison` reads every saved outcome, reconstructs scores and capacity flags, and recomputes the metrics from probabilities and counts. It rejects inconsistent summaries. The classical optimum is independently re-enumerated; the recorded timing is retained. Blank CSV fields / JSON null / table N/A mean not applicable, not zero.

Exact enumeration does not perform measurement sampling or optimize an expected energy. Its returned solution has energy -18. Its 20 feasible candidates out of 64 are not a sampled success rate.'''),
code(r'''from src.comparison import export_comparison, markdown_table
comparison_rows, comparison_fig = export_comparison(Path('results'))
display(Markdown(markdown_table(comparison_rows)))
plt.close(comparison_fig)'''),
md('''### 2. Explain timing scopes
Classical enumeration time covers scoring and selecting among 64 assignments. QAOA total experiment time covers setup, four optimizer starts, final-state preparation, sampling and result summarization; imports, plotting and exports are excluded.

Optimizer wall time already contains the circuit-building, simulation, expectation and overhead times shown below. Do not add them to wall time again. These are descriptive single-run local timings, not controlled performance benchmarks or evidence of quantum speedup. A p=2 objective evaluation has a larger circuit than p=1; evaluation counts alone are not equal computational work.'''),
code(r'''timing_fields=[('All-start optimizer wall time','optimizer_wall_seconds'),
               ('Circuit construction within optimization','circuit_build_seconds'),
               ('Statevector simulation within optimization','statevector_seconds'),
               ('Expectation calculation within optimization','expectation_seconds'),
               ('Optimizer and bookkeeping remainder','optimizer_overhead_seconds'),
               ('Final circuit construction + simulation','final_state_seconds'),
               ('Measurement sampling','sampling_seconds')]
display(Markdown('| Timing in seconds | QAOA p=1 | QAOA p=2 |\n|---|---:|---:|\n'+'\n'.join(
    f"| {label} | {comparison_rows[1][key]:.6f} | {comparison_rows[2][key]:.6f} |"
    for label,key in timing_fields)))'''),
md(r'''### 3. What the comparison does and does not show
Both QAOA samples contain a cut-18 schedule, matching exact enumeration. Their distributions differ: p=2 has approximately 34.10% optimal probability, compared with 13.00% for p=1. The measured fractions are 32.32% and 13.21%; finite-shot randomness explains their deviations from exact probabilities.

The uniform initial distribution has optimal probability $6/64=9.375\%$. Under independent uniform draws, the probability of seeing at least one optimum in $S$ shots is
$$1-(1-6/64)^S.$$
At $S=4096$ this is effectively one. Therefore “we sampled an optimum” alone is not persuasive evidence of an effective quantum optimizer on this instance. Per-shot probabilities and expected energies give a fuller picture. Uniform sampling is a theoretical reference here, not a separately measured experiment.

**Professor question:** Does p=2 always beat p=1? **Answer:** Its circuit family includes p=1, but finite local optimization need not find the best possible angles. We report the observed seeded experiments, not a universal performance guarantee.

**Professor question:** Why is classical success probability N/A? **Answer:** This exact solver deterministically returns an optimum. It has no measurement distribution to sample; assigning it a sampled rate would confuse two different procedures.'''),
md('''## Part F: comparison figure and figure inventory
The left panel compares the exact optimum with the best feasible schedule observed in each QAOA sample. The right panel shows how often optimal schedules occur, exposing the distinction hidden by the equal best scores. Axes start at zero; all plotted values come from the audited records.'''),
code(r'''from src.comparison import comparison_figure
fig=comparison_figure(comparison_rows)
plt.show()'''),
md('''All five requested visualization types are now available:

1. **Weighted graph:** `results/conflict_graph.png` (Part A).
2. **Departure allocation:** `results/departure_allocation.png` (Part B; one exact optimal allocation).
3. **Measurement histograms:** `results/qaoa_p1_probabilities.png` and `results/qaoa_p2_probabilities.png` (Part D; exact probabilities and observed frequencies).
4. **Classical/QAOA objective comparison:** `results/classical_qaoa_comparison.png` (Part F).
5. **Optimization convergence:** `results/qaoa_convergence.png` (Part D; four starts shown separately).

These are synthetic-instance results, not airport operational evidence. The final five-page report selects readable figures, labels them, and retains the caveats alongside the results. The code stages A–F, report and presentation outline are complete. A separate clean Conda environment reproduced the experiments, passed all 22 tests and executed the full notebook. See `results/final_verification.json` and `SUBMISSION.md` for the final record and handoff.'''),
code(r'''assert comparison_rows[0]['best_feasible_cut']==18
assert comparison_rows[0]['sampled_feasible_fraction'] is None
suite=unittest.defaultTestLoader.discover('tests')
verification=unittest.TextTestRunner(verbosity=2).run(suite)
assert verification.wasSuccessful()''')]
