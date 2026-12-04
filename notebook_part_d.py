"""Part D teaching cells; experiments are rerun when executing the notebook."""
import nbformat as nbf
md,code=nbf.v4.new_markdown_cell,nbf.v4.new_code_cell


def cells():
    return [
md(r'''## Part D: noiseless QAOA
### 1. Circuit and objective
**Intuition:** prepare all schedules with equal amplitudes, imprint energy-dependent phases, then mix amplitudes. Classical optimization selects angles that lower the average penalized energy.
$$|\psi(\boldsymbol\gamma,\boldsymbol\beta)\rangle=U_M(\beta_p)U_C(\gamma_p)\cdots U_M(\beta_1)U_C(\gamma_1)|+\rangle^{\otimes6},$$
$$U_C(\gamma)=e^{-i\gamma H'},\quad U_M(\beta)=e^{-i\beta\sum_iX_i},\quad H'=H_C-25.5I.$$
The identity term is omitted only from the circuit (a global phase). The reported objective includes it:
$$F=\langle\psi|H_C|\psi\rangle=\sum_xP(x)E(x).$$
With $H'=\sum J_{ij}Z_iZ_j$, each cost layer uses `rzz(2*gamma*J, i, j)` because $R_{ZZ}(\theta)=e^{-i\theta ZZ/2}$. Each mixer uses `rx(2*beta, i)` because $R_X(\theta)=e^{-i\theta X/2}$. All cost terms commute, so their product implements this cost unitary exactly; no Trotter approximation is needed.

**Example:** for a corridor pair, $J=14$. With $\gamma=0.01$, the RZZ angle is $2(0.01)(14)=0.28$ radians. With $\beta=0.2$, each RX angle is 0.4 radians.

**Professor question:** Does the cost layer immediately favor low-energy measurements? **Answer:** No: by itself it only changes phases. Mixing allows relative phases to affect measurement probabilities. The standard X mixer does not preserve capacity.

**Code:** `build_circuit` applies six Hadamards followed by cost and mixer layers. Unit tests compare the circuit state against direct dense matrix evolution at p=1 and p=2, up to global phase.'''),
code(r'''from src.qaoa import build_circuit, run_depth, save_depth, SEED
from src.qaoa_plots import probability_figure, convergence_figure
print(build_circuit([0.01],[0.2]).draw(output='text',fold=100))'''),
md(r'''### 2. Reproducible experimental protocol
Use Qiskit exact statevector simulation, with **no noise and no hardware**. COBYLA receives exact expected energy, not a shot estimate. Measurements are sampled only after optimization.

- Penalty: 25, unchanged from Part C.
- Four random starts per depth, up to 500 objective evaluations per start, trust-region tolerance $10^{-6}$ and initial radius 0.4.
- For numerical scaling optimize $u_\ell=14\gamma_\ell$ and $\beta_\ell$, with initial values independently uniform on $[0,\pi]$. These are initial ranges, not optimization bounds. Reported gamma values are physical angles $u/14$.
- Initial seeds: 4135 (p=1), 4136 (p=2); measurement seeds: 14135 and 14136.
- 4,096 measurement shots per depth. These are simulated draws from the final statevector; no finite-shot noise enters training.
- Select the restart with the lowest final expected energy, including any budget-limited run. Record every start's status, objective and evaluation count. “Success” is an optimizer termination condition, not proof of global optimality.

**Numerical example:** a distribution with probability 0.6 on energy -18 and 0.4 on energy -10 has expected energy -14.8, even though its best possible outcome has energy -18.

**Professor question:** Why use multiple starts? **Answer:** The objective is nonconvex; one local search can terminate at a poor solution. Four starts are a small fixed search budget, not a global-optimum guarantee.'''),
code(r'''experiments = []
for depth in (1,2):
    experiment = run_depth(depth,seed=SEED+depth)
    save_depth(Path('results'), *experiment)
    experiments.append(experiment)
    result, probability_rows, history = experiment
    print(f"p={depth}: gamma={result['gamma']}, beta={result['beta']}")
    print('Expected energy:', result['expected_energy'])
    print('Most probable bitstring(s):',result['equally_most_probable_bitstrings'])
    print('Representative most-probable cut:',result['most_probable_cut'])
    print('Best feasible sampled:',result['best_feasible_sampled_bitstring'],
          'cut:',result['best_feasible_sampled_cut'])
    print('Allocation:',result.get('best_sampled_allocation'))
    print('Selected optimizer message:',result['optimizer_message'])
    for run in result['optimizer_runs']:
        print(f"  start {run['restart']+1}: F={run['expected_energy']:.6f}, "
              f"nfev={run['nfev']}, success={run['success']}; {run['message']}")
    print()'''),
md('''### 3. Exact probabilities versus measured frequencies
The table below separates expected energy, most-probable score, and best feasible sampled score. Exact probabilities sum over all feasible or all six optimal assignments. Sample fractions use only the 4,096 observed outcomes. Bitstrings are always reported in flight order.

A best-sample ratio of 1 means an optimum was observed; it does not mean every measurement was optimal. The uniform initial state has feasible probability 20/64 = 31.25% and optimal probability 6/64 = 9.375%.'''),
code(r'''metrics = [
    ('Expected energy','expected_energy'),
    ('Most probable cut (representative)','most_probable_cut'),
    ('Best feasible sampled cut','best_feasible_sampled_cut'),
    ('Best-sample approximation ratio','sampled_approximation_ratio'),
    ('Exact feasible probability','exact_feasible_probability'),
    ('Sampled feasible fraction','sampled_feasible_fraction'),
    ('Exact optimal probability','exact_optimal_probability'),
    ('Sampled optimal fraction','sampled_optimal_fraction')]
header='| Quantity | p=1 | p=2 |\n|---|---|---|\n'
def formatted(value):
    return 'None' if value is None else f'{value:.6f}'
display(Markdown(header+'\n'.join(
    f'| {label} | {formatted(experiments[0][0][key])} | {formatted(experiments[1][0][key])} |'
    for label,key in metrics)))
for result, probability_rows, history in experiments:
    fig=probability_figure(probability_rows,result['p'])
    fig.savefig(Path('results')/f"qaoa_p{result['p']}_probabilities.png",dpi=160)
    plt.show()'''),
md('''### 4. Interpreting the observed distributions
For the documented seeds, p=1 attains expected energy approximately -3.429724, while p=2 attains approximately -12.867429. Both are above the exact ground energy -18. The p=1 most-probable schedules are `000111` and `111000`, which cut only 6; the p=2 modes are the six cut-18 optima. Both finite samples contain optimal feasible schedules.

This is not contradictory: optimizing average penalized energy does not directly maximize the probability or cut score of the single most probable outcome. At penalty 25, incorrect capacity is expensive. The p=2 feasible probability is approximately 95.20%, versus 67.98% for p=1; optimal probability is approximately 34.10%, versus 13.00%.

Remaining differences from the theoretical minimum arise from finite-depth expressivity and limited local optimization, not hardware noise. This experiment does not isolate the contributions of depth versus optimizer behavior. p=2 can reproduce p=1 by using an identity extra layer, but a particular optimizer run need not find the best available circuit. These are best-found angles, not certified global optima.

**Professor question:** Why do sampled percentages differ from exact probabilities in a noiseless simulator? **Answer:** Measurement outcomes are still random. Finite-shot frequencies fluctuate even with a perfectly simulated state.'''),
code(r'''fig=convergence_figure(experiments)
fig.savefig(Path('results')/'qaoa_convergence.png',dpi=160)
plt.show()
timing_keys=['optimizer_wall_seconds','objective_circuit_build_seconds',
             'objective_statevector_seconds','objective_expectation_seconds',
             'optimizer_overhead_seconds','final_state_build_and_simulation_seconds',
             'sampling_seconds','total_experiment_seconds']
display(Markdown('| Timing (seconds) | p=1 | p=2 |\n|---|---|---|\n'+'\n'.join(
    f"| {key} | {experiments[0][0][key]:.6f} | {experiments[1][0][key]:.6f} |" for key in timing_keys)))'''),
md('''Optimizer wall time includes circuit construction, statevector simulation, expectation evaluation and optimizer overhead; the sub-times must not be added to the wall time again. Final-state simulation and measurement sampling are separate. Timings vary by run and exclude imports, plotting and file export. “Optimizer overhead” is a measured remainder and includes bookkeeping. No timing here establishes quantum speedup.

### 5. Verification and remaining work
The tests check normalization, uniform probabilities before mixing, dense-matrix agreement, the identity extra layer, fixed-seed sampling, and handling of samples with no feasible outcome. The earlier 64-state energy checks remain in the suite.

Continue to Parts E and F below for the consolidated classical comparison and figure inventory. The completed report and verification record are linked in the README. AI assistance must be disclosed.

References: [IBM QuantumCircuit](https://quantum.cloud.ibm.com/docs/en/api/qiskit/2.3/qiskit.circuit.QuantumCircuit), [IBM Statevector](https://quantum.cloud.ibm.com/docs/en/api/qiskit/2.3/qiskit.quantum_info.Statevector), [SciPy COBYLA](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-cobyla.html).'''),
code(r'''suite=unittest.defaultTestLoader.discover('tests')
checks=unittest.TextTestRunner(verbosity=2).run(suite)
assert checks.wasSuccessful()
assert all(abs(sum(r['probability'] for r in rows)-1)<1e-10 for _,rows,_ in experiments)
assert all(sum(r['count'] for r in rows)==4096 for _,rows,_ in experiments)''')]
