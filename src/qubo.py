"""Binary objective and its exact diagonal Ising encoding (no QAOA yet)."""
from itertools import combinations, product
from pathlib import Path
import csv
import json
import numpy as np
from qiskit.quantum_info import SparsePauliOp, Statevector
from src.classical import EDGES, cut_score

DEFAULT_PENALTY = 25.0


def validate_model(n, capacity, penalty, edges):
    if not isinstance(n, int) or n < 1:
        raise ValueError('n must be a positive integer')
    if not isinstance(capacity, int) or not 0 <= capacity <= n:
        raise ValueError('capacity must be an integer between 0 and n')
    if not np.isfinite(penalty) or penalty < 0:
        raise ValueError('penalty must be finite and nonnegative')
    seen = set()
    for i, j, w, _ in edges:
        if not (0 <= i < j < n) or (i, j) in seen:
            raise ValueError('edges must be unique ordered pairs 0 <= i < j < n')
        if not np.isfinite(w) or w < 0:
            raise ValueError('weights must be finite and nonnegative')
        seen.add((i, j))


def qubo_energy(x, penalty=DEFAULT_PENALTY, capacity=3, edges=EDGES):
    """Direct objective, with x indexed in flight order."""
    validate_model(len(x), capacity, penalty, edges)
    if any(bit not in (0, 1) for bit in x):
        raise ValueError('assignment must contain binary values')
    return float(-cut_score(x, edges) + penalty * (sum(x)-capacity)**2)


def qubo_matrix(penalty=DEFAULT_PENALTY, n=6, capacity=3, edges=EDGES):
    """Upper-triangular Q: E(x) = x.T @ Q @ x + constant.

    Off-diagonal coefficients occur once, NOT twice as in symmetric-Q notation.
    """
    validate_model(n, capacity, penalty, edges)
    Q = np.zeros((n, n))
    np.fill_diagonal(Q, penalty*(1-2*capacity))
    for i, j in combinations(range(n), 2):
        Q[i, j] = 2*penalty
    for i, j, w, _ in edges:
        Q[i, i] -= w
        Q[j, j] -= w
        Q[i, j] += 2*w
    return Q, float(penalty*capacity**2)


def ising_hamiltonian(penalty=DEFAULT_PENALTY, n=6, capacity=3, edges=EDGES):
    """Return (nonconstant SparsePauliOp, offset), with flight i on qubit i.

    Full H = operator + offset*I. For a balanced problem the single-Z terms vanish.
    """
    validate_model(n, capacity, penalty, edges)
    weights = {(i, j): w for i, j, w, _ in edges}
    delta = n/2-capacity
    offset = -sum(weights.values())/2 + penalty*(delta**2+n/4)
    terms = [('Z', [i], -penalty*delta) for i in range(n)]
    terms += [('ZZ', [i, j], (weights.get((i,j), 0)+penalty)/2)
              for i, j in combinations(range(n), 2)]
    operator = SparsePauliOp.from_sparse_list(terms, num_qubits=n).simplify()
    return operator, float(offset)


def qiskit_label(x):
    """Convert flight-order bits x0,...,x(n-1) to Qiskit's displayed order."""
    return ''.join(str(int(bit)) for bit in reversed(x))


def validate_energies(penalty=DEFAULT_PENALTY, n=6, capacity=3, edges=EDGES):
    Q, constant = qubo_matrix(penalty, n, capacity, edges)
    operator, offset = ising_hamiltonian(penalty, n, capacity, edges)
    rows = []
    for x in product((0, 1), repeat=n):
        direct = qubo_energy(x, penalty, capacity, edges)
        matrix_energy = float(np.array(x) @ Q @ np.array(x)+constant)
        state = Statevector.from_label(qiskit_label(x))
        expectation = state.expectation_value(operator)
        assert abs(expectation.imag) < 1e-10
        h_energy = float(expectation.real+offset)
        np.testing.assert_allclose([matrix_energy, h_energy], direct, atol=1e-10, rtol=0)
        rows.append(dict(bits=''.join(map(str,x)), qiskit_label=qiskit_label(x),
                         feasible=sum(x)==capacity, cut=cut_score(x,edges),
                         direct_energy=direct, matrix_energy=matrix_energy,
                         hamiltonian_energy=h_energy, absolute_error=abs(h_energy-direct)))
    return rows


def penalty_sweep(penalties=(0, 0.5, 1, 3, 5, 10, 11, 24, 25)):
    rows = []
    for penalty in penalties:
        checked = validate_energies(penalty)
        feasible = [r['direct_energy'] for r in checked if r['feasible']]
        infeasible = [r['direct_energy'] for r in checked if not r['feasible']]
        ground = min(r['direct_energy'] for r in checked)
        minima = [r for r in checked if np.isclose(r['direct_energy'], ground, atol=1e-10, rtol=0)]
        rows.append(dict(penalty=penalty, ground_energy=ground,
                         ground_states=len(minima), all_ground_states_feasible=all(r['feasible'] for r in minima),
                         best_infeasible_energy=min(infeasible), worst_feasible_energy=max(feasible),
                         all_feasible_below_all_infeasible=max(feasible)<min(infeasible)))
    return rows


def export_results(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    rows = validate_energies()
    sweep = penalty_sweep()
    Q, constant = qubo_matrix()
    operator, offset = ising_hamiltonian()
    for filename, data in [('energy_validation.csv', rows), ('penalty_sweep.csv', sweep)]:
        with (output/filename).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
    np.savetxt(output/'qubo_matrix.csv', Q, delimiter=',', fmt='%.8g')
    summary = dict(penalty=DEFAULT_PENALTY, qubo_constant=constant, ising_offset=offset,
                   assignments_checked=len(rows), max_absolute_error=max(r['absolute_error'] for r in rows),
                   ground_energy=min(r['direct_energy'] for r in rows),
                   ground_states=[r['bits'] for r in rows if r['direct_energy']==min(s['direct_energy'] for s in rows)],
                   pauli_terms=[dict(label=label, coefficient=float(coef.real)) for label, coef in operator.to_list()])
    (output/'qubo_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary, sweep


if __name__ == '__main__':
    summary, sweep = export_results(Path(__file__).resolve().parents[1]/'results')
    print(json.dumps(summary, indent=2))
    print(json.dumps(sweep, indent=2))
