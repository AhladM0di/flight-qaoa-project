"""Deterministic teaching instance and exhaustive balanced weighted Max-Cut."""
from itertools import combinations, product
from pathlib import Path
import csv
import json
import time

FLIGHTS = (
    {'flight': 'AQ101', 'corridor': 'North', 'team': 'A'},
    {'flight': 'AQ102', 'corridor': 'North', 'team': 'B'},
    {'flight': 'AQ103', 'corridor': 'North', 'team': 'C'},
    {'flight': 'AQ104', 'corridor': 'South', 'team': 'A'},
    {'flight': 'AQ105', 'corridor': 'South', 'team': 'B'},
    {'flight': 'AQ106', 'corridor': 'South', 'team': 'C'},
)


def build_edges(flights=FLIGHTS):
    """Toy weights: shared corridor = 3, shared ground team = 2; additive."""
    edges = []
    for i, j in combinations(range(len(flights)), 2):
        reasons, weight = [], 0
        for field, penalty in [('corridor', 3), ('team', 2)]:
            if flights[i][field] == flights[j][field]:
                weight += penalty
                reasons.append(f'shared {field}: {flights[i][field]} (+{penalty})')
        if weight:
            edges.append((i, j, weight, '; '.join(reasons)))
    return tuple(edges)


EDGES = build_edges()


def cut_score(x, edges=EDGES):
    """x is in flight order x_0,...,x_5 (NOT Qiskit display order)."""
    return sum(w * (x[i] + x[j] - 2*x[i]*x[j]) for i, j, w, _ in edges)


def enumerate_assignments(n=6, capacity=3, edges=EDGES):
    if not 0 <= capacity <= n:
        raise ValueError('capacity must be between zero and n')
    return [dict(bits=''.join(map(str, x)), feasible=sum(x) == capacity,
                 cut=cut_score(x, edges), window_1_count=sum(x))
            for x in product((0, 1), repeat=n)]


def solve():
    start = time.perf_counter()
    rows = enumerate_assignments()
    feasible = [r for r in rows if r['feasible']]
    optimum = max(r['cut'] for r in feasible)
    winners = [r['bits'] for r in feasible if r['cut'] == optimum]
    return rows, dict(total_assignments=len(rows), feasible_assignments=len(feasible),
                      total_edge_weight=sum(e[2] for e in EDGES), optimal_cut=optimum,
                      residual_conflict=sum(e[2] for e in EDGES)-optimum,
                      optimal_assignments=winners, enumeration_seconds=time.perf_counter()-start)


def graph_figure():
    import matplotlib.pyplot as plt
    import networkx as nx
    graph = nx.Graph()
    graph.add_nodes_from(range(6))
    graph.add_weighted_edges_from((i, j, w) for i, j, w, _ in EDGES)
    pos = {0: (-1, 1), 1: (-1.8, 0), 2: (-1, -1),
           3: (1, 1), 4: (1.8, 0), 5: (1, -1)}
    fig, ax = plt.subplots(figsize=(9, 6))
    nx.draw_networkx(graph, pos, ax=ax, labels={i: f['flight'] for i, f in enumerate(FLIGHTS)},
                     node_color='#D9EAF4', node_size=2300, font_size=11, width=2)
    nx.draw_networkx_edge_labels(graph, pos, ax=ax, edge_labels=nx.get_edge_attributes(graph, 'weight'))
    ax.set_title('Synthetic flight conflict graph\nWeight 3: shared corridor; weight 2: shared ground team')
    ax.margins(.2)
    ax.axis('off')
    fig.tight_layout()
    return fig


def allocation_figure(bits):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 4))
    for window, color in [(0, '#D9EAF4'), (1, '#FCE1B6')]:
        names = [f['flight'] for f, bit in zip(FLIGHTS, bits) if int(bit) == window]
        ax.text(window, .5, '\n'.join(names), ha='center', va='center', fontsize=18,
                bbox=dict(boxstyle='round,pad=1', facecolor=color))
        ax.text(window, 1.02, f'Window {window} ({len(names)} flights)', ha='center', fontsize=13)
    ax.set(xlim=(-.6, 1.6), ylim=(-.2, 1.3), title='One exact optimal departure allocation')
    ax.axis('off')
    fig.tight_layout()
    return fig


def export_results(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    rows, summary = solve()
    for filename, data in [('assignments.csv', rows), ('flights.csv', FLIGHTS),
                           ('edges.csv', [dict(i=i, j=j, weight=w, reason=r) for i,j,w,r in EDGES])]:
        with (output/filename).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    (output/'classical_summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    graph_figure().savefig(output/'conflict_graph.png', dpi=160)
    allocation_figure(summary['optimal_assignments'][0]).savefig(output/'departure_allocation.png', dpi=160)
    return summary


if __name__ == '__main__':
    print(json.dumps(export_results(Path(__file__).resolve().parents[1]/'results'), indent=2))
