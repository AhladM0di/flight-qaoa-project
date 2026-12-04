"""Compare audited classical and QAOA results without conflating samples and optima."""
from pathlib import Path
import csv
import json
import numpy as np
from src.classical import cut_score, solve
from src.qubo import qubo_energy
from src.qaoa import summarize_distribution


def load_comparison(output):
    """Recompute metrics from every saved outcome and reject stale summary values."""
    output=Path(output)
    _,exact=solve()
    recorded=json.loads((output/'classical_summary.json').read_text())
    for key in ('optimal_cut','total_assignments','feasible_assignments','optimal_assignments'):
        if recorded[key] != exact[key]:
            raise ValueError(f'classical summary disagrees with enumeration: {key}')
    rows=[dict(method='Exact enumeration',best_feasible_cut=exact['optimal_cut'],
               approximation_ratio=1.,shots=None,sampled_feasible_fraction=None,
               exact_feasible_probability=None,exact_optimal_probability=None,
               sampled_optimal_fraction=None,optimized_expected_energy=None,
               returned_solution_energy=-exact['optimal_cut'],
               execution_seconds=recorded['enumeration_seconds'],
               optimizer_wall_seconds=None,circuit_build_seconds=None,statevector_seconds=None,
               expectation_seconds=None,optimizer_overhead_seconds=None,
               final_state_seconds=None,sampling_seconds=None,objective_evaluations=64)]
    for depth in (1,2):
        summary=json.loads((output/f'qaoa_p{depth}_summary.json').read_text())
        with (output/f'qaoa_p{depth}_probabilities.csv').open() as f:
            outcomes=list(csv.DictReader(f))
        if len(outcomes)!=64 or len({r['qiskit_label'] for r in outcomes})!=64:
            raise ValueError('probability export must contain all 64 outcomes exactly once')
        outcomes.sort(key=lambda r:int(r['qiskit_label'],2))
        for i,row in enumerate(outcomes):
            expected_label=format(i,'06b')
            if row['qiskit_label'] != expected_label or row['bits'] != expected_label[::-1]:
                raise ValueError('inconsistent bit ordering in outcome export')
            bits=tuple(map(int,row['bits']))
            if int(row['cut']) != cut_score(bits) or (row['feasible']=='True') != (sum(bits)==3):
                raise ValueError('incorrect cut or feasibility in outcome export')
            np.testing.assert_allclose(float(row['energy']),qubo_energy(bits,summary['penalty']),atol=1e-10,rtol=0)
        probabilities=np.array([float(r['probability']) for r in outcomes])
        counts=np.array([int(r['count']) for r in outcomes])
        recomputed,_=summarize_distribution(probabilities,counts,summary['penalty'])
        if counts.sum()!=summary['shots']:
            raise ValueError('shot total differs from summary')
        np.testing.assert_allclose([float(r['sampled_frequency']) for r in outcomes],counts/counts.sum(),atol=1e-12,rtol=0)
        for key in ('expected_energy','best_feasible_sampled_cut','sampled_approximation_ratio',
                    'exact_feasible_probability','exact_optimal_probability',
                    'sampled_feasible_fraction','sampled_optimal_fraction'):
            if recomputed[key] is None or summary[key] is None:
                if recomputed[key] != summary[key]:
                    raise ValueError(f'stale QAOA summary: {key}')
            else:
                np.testing.assert_allclose(recomputed[key],summary[key],rtol=0,atol=1e-10,
                                           err_msg=f'stale QAOA summary: {key}')
        with (output/f'qaoa_p{depth}_convergence.csv').open() as f:
            history=list(csv.DictReader(f))
        if len(history)!=summary['total_objective_evaluations']:
            raise ValueError('convergence export does not match evaluation count')
        rows.append(dict(method=f'QAOA p={depth}',best_feasible_cut=recomputed['best_feasible_sampled_cut'],
                         approximation_ratio=recomputed['sampled_approximation_ratio'],shots=recomputed['shots'],
                         sampled_feasible_fraction=recomputed['sampled_feasible_fraction'],
                         exact_feasible_probability=recomputed['exact_feasible_probability'],
                         exact_optimal_probability=recomputed['exact_optimal_probability'],
                         sampled_optimal_fraction=recomputed['sampled_optimal_fraction'],
                         optimized_expected_energy=recomputed['expected_energy'],returned_solution_energy=None,
                         execution_seconds=summary['total_experiment_seconds'],
                         optimizer_wall_seconds=summary['optimizer_wall_seconds'],
                         circuit_build_seconds=summary['objective_circuit_build_seconds'],
                         statevector_seconds=summary['objective_statevector_seconds'],
                         expectation_seconds=summary['objective_expectation_seconds'],
                         optimizer_overhead_seconds=summary['optimizer_overhead_seconds'],
                         final_state_seconds=summary['final_state_build_and_simulation_seconds'],
                         sampling_seconds=summary['sampling_seconds'],
                         objective_evaluations=summary['total_objective_evaluations']))
    return rows


def comparison_figure(rows):
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11,4.7))
    names=[row['method'] for row in rows]
    values=[row['best_feasible_cut'] for row in rows]
    axes[0].bar(names,values,color=['#555555','#3476A8','#D27A24'],width=.6)
    for i,value in enumerate(values):
        if value is not None:
            axes[0].text(i,value+.3,f'{value:g}',ha='center')
    axes[0].set(ylim=(0,21),ylabel='Cut weight',title='Best feasible solution found')
    axes[0].text(.5,-.17,'QAOA: best of 4,096 shots per depth',ha='center',transform=axes[0].transAxes,fontsize=9)
    x=np.arange(2);width=.32
    for shift,key,label,color in [(-width/2,'exact_optimal_probability','Exact probability','#3476A8'),
                                 (width/2,'sampled_optimal_fraction','Observed fraction','#D27A24')]:
        heights=[100*r[key] for r in rows[1:]]
        axes[1].bar(x+shift,heights,width,label=label,color=color)
        for i,h in enumerate(heights):
            axes[1].text(i+shift,h+.6,f'{h:.1f}%',ha='center',fontsize=9)
    axes[1].axhline(100*6/64,color='#555555',linestyle='--',label='Uniform random: 9.375%')
    axes[1].set(xticks=x,xticklabels=names[1:],ylim=(0,55),ylabel='Optimal-solution probability / fraction (%)',
                title='How often an optimal solution occurs')
    axes[1].legend(fontsize=8,loc='upper left')
    fig.tight_layout()
    return fig


def markdown_table(rows):
    metrics=[('Best feasible cut','best_feasible_cut'),('Best-solution approximation ratio','approximation_ratio'),
             ('Measurement shots','shots'),('Sampled feasible fraction','sampled_feasible_fraction'),
             ('Exact feasible probability','exact_feasible_probability'),
             ('Exact optimal probability','exact_optimal_probability'),
             ('Sampled optimal fraction','sampled_optimal_fraction'),
             ('Optimized expected energy','optimized_expected_energy'),
             ('Returned solution energy (classical)','returned_solution_energy'),
             ('Execution time (seconds; scopes differ)','execution_seconds'),
             ('Objective evaluations / enumerated assignments','objective_evaluations')]
    def fmt(value):
        if value is None:
            return 'N/A'
        if isinstance(value,int):
            return str(value)
        return f'{value:.6g}'
    return '| Metric | Exact enumeration | QAOA p=1 | QAOA p=2 |\n|---|---:|---:|---:|\n'+'\n'.join(
        '| '+label+' | '+' | '.join(fmt(row[key]) for row in rows)+' |' for label,key in metrics)


def export_comparison(output):
    output=Path(output)
    rows=load_comparison(output)
    with (output/'classical_qaoa_comparison.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    (output/'classical_qaoa_comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
    note='''

N/A means not applicable: enumeration does not draw measurement samples or optimize a state distribution. It deterministically returns an optimum with energy -18; this is not an optimized expected energy. The 20/64 feasible enumeration candidates are not a sampled success fraction. QAOA best-cut values depend on the stated shot count; ratio 1 does not mean every shot is optimal.

Execution scopes: classical time covers enumeration and selection. QAOA total time includes setup, four optimizer starts, final state preparation, sampling and result summarization; both exclude imports, plotting and file export. Optimizer wall time already includes circuit construction, statevector simulation, expectation evaluation and bookkeeping. Component times must not be added again to that total. These single-run local simulation times are descriptive, not evidence of quantum speedup. Objective evaluations at different depths have different computational cost.

Uniform random sampling has exact feasible probability 20/64 and optimal probability 6/64. It is a mathematical reference, not an additional measured experiment. At 4,096 draws even uniform sampling has probability 1-(58/64)^4096 of observing at least one optimum (effectively one). Thus best-of-many cut score alone is a weak performance measure on this tiny problem; per-shot probabilities provide important context.
'''
    (output/'comparison.md').write_text('# Classical versus noiseless QAOA\n\n'+markdown_table(rows)+note)
    fig=comparison_figure(rows)
    fig.savefig(output/'classical_qaoa_comparison.png',dpi=160)
    return rows,fig


if __name__=='__main__':
    rows,_=export_comparison(Path(__file__).resolve().parents[1]/'results')
    print(markdown_table(rows))
