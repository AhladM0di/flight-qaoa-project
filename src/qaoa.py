"""Small noiseless QAOA experiment with exact objectives and finite-shot readout."""
from pathlib import Path
from time import perf_counter
import csv
import json
from importlib.metadata import version
import numpy as np
from scipy.optimize import minimize
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from src.classical import FLIGHTS, cut_score, solve
from src.qubo import DEFAULT_PENALTY, ising_hamiltonian, qubo_energy

N = 6
SEED = 4134
SHOTS = 4096
RESTARTS = 4
MAX_EVALUATIONS = 500


def assignments():
    """Rows in statevector integer-index order; columns in flight order."""
    return np.array([[(index >> i)&1 for i in range(N)] for index in range(2**N)])


def build_circuit(gammas, betas, penalty=DEFAULT_PENALTY):
    """Prepare H^6, then cost and mixer for each layer; omit global phase only."""
    if len(gammas) != len(betas) or not len(gammas):
        raise ValueError('equal nonempty gamma and beta arrays required')
    if not np.all(np.isfinite([*gammas, *betas])):
        raise ValueError('angles must be finite')
    operator, _ = ising_hamiltonian(penalty)
    circuit = QuantumCircuit(N)
    circuit.h(range(N))
    for gamma, beta in zip(gammas, betas):
        for label, coefficient in operator.to_list():
            qubits = [i for i, symbol in enumerate(reversed(label)) if symbol == 'Z']
            if len(qubits) == 2:
                circuit.rzz(2*float(gamma)*float(coefficient.real), *qubits)
            elif len(qubits) == 1:
                circuit.rz(2*float(gamma)*float(coefficient.real), qubits[0])
        circuit.rx(2*float(beta), range(N))
    return circuit


def summarize_distribution(probabilities, counts, penalty=DEFAULT_PENALTY):
    x = assignments()
    probabilities = np.asarray(probabilities, dtype=float)
    counts = np.asarray(counts)
    if probabilities.shape != (64,) or counts.shape != (64,):
        raise ValueError('64 probabilities and counts required')
    if np.any(probabilities < 0) or not np.isclose(probabilities.sum(),1):
        raise ValueError('probabilities must be normalized and nonnegative')
    if np.any(counts < 0) or np.any(counts != np.floor(counts)) or counts.sum() == 0:
        raise ValueError('nonnegative integer counts and positive total shots required')
    scores = np.array([cut_score(bits) for bits in x])
    energies = np.array([qubo_energy(bits, penalty) for bits in x])
    feasible = x.sum(axis=1)==3
    optimum = solve()[1]['optimal_cut']
    optimal = feasible & (scores==optimum)
    best_candidates = np.flatnonzero(feasible & (counts>0))
    best_index = None if len(best_candidates)==0 else int(max(best_candidates, key=lambda i: scores[i]))
    most = int(np.argmax(probabilities))
    mode_indices = np.flatnonzero(np.isclose(probabilities, probabilities[most], atol=1e-12, rtol=1e-9))
    bits = lambda i: ''.join(map(str,x[i]))
    summary = dict(expected_energy=float(probabilities@energies),
                   most_probable_bitstring=bits(most), most_probable_probability=float(probabilities[most]),
                   equally_most_probable_bitstrings=[bits(i) for i in mode_indices],
                   most_probable_feasible=bool(feasible[most]), most_probable_cut=int(scores[most]),
                   best_feasible_sampled_bitstring=None if best_index is None else bits(best_index),
                   best_feasible_sampled_cut=None if best_index is None else int(scores[best_index]),
                   sampled_approximation_ratio=None if best_index is None else float(scores[best_index]/optimum),
                   exact_feasible_probability=float(probabilities[feasible].sum()),
                   sampled_feasible_fraction=float(counts[feasible].sum()/counts.sum()),
                   exact_optimal_probability=float(probabilities[optimal].sum()),
                   sampled_optimal_fraction=float(counts[optimal].sum()/counts.sum()),
                   sampled_mean_energy=float(counts@energies/counts.sum()), shots=int(counts.sum()))
    if best_index is not None:
        summary['best_sampled_allocation'] = {
            f'window_{window}':[f['flight'] for f,b in zip(FLIGHTS,x[best_index]) if b==window]
            for window in (0,1)}
    rows = [dict(bits=bits(i), qiskit_label=format(i,'06b'), probability=float(probabilities[i]),
                 count=int(counts[i]), sampled_frequency=float(counts[i]/counts.sum()),
                 feasible=bool(feasible[i]), cut=int(scores[i]), energy=float(energies[i])) for i in range(64)]
    return summary, rows


def run_depth(p, seed=SEED, shots=SHOTS, restarts=RESTARTS,
              max_evaluations=MAX_EVALUATIONS, penalty=DEFAULT_PENALTY):
    if not isinstance(p,int) or p < 1 or shots < 1 or restarts < 1 or max_evaluations < 2*p+2:
        raise ValueError('positive depth, shots, restarts and sufficient evaluation budget required')
    total_start = perf_counter()
    rng = np.random.default_rng(seed)
    operator, offset = ising_hamiltonian(penalty)
    # Optimize u = scale*gamma so initial gamma steps do not rotate ZZ terms excessively.
    scale = max(1.,float(np.max(np.abs(operator.coeffs))))
    energies = np.array([qubo_energy(bits, penalty) for bits in assignments()])
    history, runs = [], []
    circuit_seconds = simulation_seconds = expectation_seconds = 0.
    optimizer_start = perf_counter()
    for restart in range(restarts):
        initial = np.concatenate([rng.uniform(0,np.pi,p), rng.uniform(0,np.pi,p)])
        def objective(parameters):
            nonlocal circuit_seconds, simulation_seconds, expectation_seconds
            start = perf_counter()
            circuit = build_circuit(parameters[:p]/scale, parameters[p:], penalty)
            circuit_seconds += perf_counter()-start
            start = perf_counter()
            state = Statevector.from_instruction(circuit)
            simulation_seconds += perf_counter()-start
            start = perf_counter()
            energy = float(state.probabilities()@energies)
            expectation_seconds += perf_counter()-start
            history.append(dict(restart=restart, evaluation=sum(h['restart']==restart for h in history)+1,
                                expected_energy=energy))
            return energy
        result = minimize(objective, initial, method='COBYLA',
                          options=dict(maxiter=max_evaluations, rhobeg=.4, tol=1e-6))
        runs.append(dict(restart=restart, initial_scaled_parameters=initial.tolist(),
                         scaled_parameters=result.x.tolist(), expected_energy=float(result.fun),
                         success=bool(result.success), message=str(result.message), nfev=int(result.nfev)))
    optimizer_wall = perf_counter()-optimizer_start
    winner = min(runs, key=lambda run:run['expected_energy'])
    parameters = np.array(winner['scaled_parameters'])
    gammas, betas = parameters[:p]/scale, parameters[p:]
    start = perf_counter()
    state = Statevector.from_instruction(build_circuit(gammas,betas,penalty))
    probabilities = state.probabilities()
    final_state_seconds = perf_counter()-start
    # Cross-check the diagonal objective against Qiskit's Pauli expectation.
    np.testing.assert_allclose(state.expectation_value(operator).real+offset,
                               probabilities@energies, rtol=0, atol=1e-9)
    sample_seed = seed+10000
    state.seed(sample_seed)
    start = perf_counter()
    raw_counts = state.sample_counts(shots)
    sampling_seconds = perf_counter()-start
    counts = np.array([raw_counts.get(format(i,'06b'),0) for i in range(64)],dtype=int)
    summary, rows = summarize_distribution(probabilities,counts,penalty)
    summary.update(p=p, penalty=penalty, initialization_seed=seed, sampling_seed=sample_seed,
                   restarts=restarts, max_evaluations_per_restart=max_evaluations,
                   gamma_scale=scale, gamma=gammas.tolist(), beta=betas.tolist(),
                   selected_restart=winner['restart'], optimizer_success=winner['success'],
                   optimizer_message=winner['message'], optimizer_runs=runs,
                   total_objective_evaluations=len(history), optimizer_wall_seconds=optimizer_wall,
                   objective_circuit_build_seconds=circuit_seconds,
                   objective_statevector_seconds=simulation_seconds,
                   objective_expectation_seconds=expectation_seconds,
                   optimizer_overhead_seconds=max(0.,optimizer_wall-circuit_seconds-simulation_seconds-expectation_seconds),
                   final_state_build_and_simulation_seconds=final_state_seconds,
                   sampling_seconds=sampling_seconds, total_experiment_seconds=perf_counter()-total_start,
                   versions={package:version(package) for package in ('qiskit','numpy','scipy')})
    return summary, rows, history


def save_depth(output, summary, rows, history):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    p=summary['p']
    (output/f'qaoa_p{p}_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    for suffix,data in [('probabilities',rows),('convergence',history)]:
        with (output/f'qaoa_p{p}_{suffix}.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
    circuit=build_circuit(summary['gamma'],summary['beta'],summary['penalty'])
    (output/f'qaoa_p{p}_circuit.txt').write_text(str(circuit.draw(output='text',fold=110))+'\n')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--depth', type=int, choices=(1,2), required=True)
    args=parser.parse_args()
    summary,rows,history=run_depth(args.depth,seed=SEED+args.depth)
    save_depth(Path(__file__).resolve().parents[1]/'results',summary,rows,history)
    print(json.dumps({k:v for k,v in summary.items() if k!='optimizer_runs'},indent=2))
