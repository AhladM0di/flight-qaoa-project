"""Figures generated only from the measured QAOA experiment records."""
import numpy as np
import matplotlib.pyplot as plt


def probability_figure(rows, p):
    # Show every assignment; retain Qiskit integer order, label ticks in flight order.
    indices=np.arange(64)
    fig,ax=plt.subplots(figsize=(12,4.5))
    ax.bar(indices,[r['probability'] for r in rows],color='#3476A8',label='Exact statevector probability')
    ax.plot(indices,[r['sampled_frequency'] for r in rows],'.',color='#B44323',markersize=4,
            label='Frequency in 4,096 measurement shots')
    ticks=indices[::4]
    ax.set_xticks(ticks,[rows[i]['bits'] for i in ticks],rotation=60,ha='right')
    ax.set(xlabel='Assignment in flight order (every fourth label shown)',ylabel='Probability / frequency',
           title=f'Noiseless QAOA p={p}: all 64 outcomes',
           ylim=(0,max(.1,1.4*max(max(r['probability'],r['sampled_frequency']) for r in rows))))
    ax.legend(fontsize=9)
    fig.tight_layout()
    return fig


def convergence_figure(experiments):
    fig,axes=plt.subplots(1,2,figsize=(11,4),sharey=True)
    for ax,(summary,rows,history) in zip(axes,experiments):
        for restart in range(summary['restarts']):
            values=[r['expected_energy'] for r in history if r['restart']==restart]
            ax.plot(np.arange(1,len(values)+1),np.minimum.accumulate(values),
                    label=f'Start {restart+1}',linewidth=1.4)
        ax.axhline(-18,color='black',linestyle='--',label='Exact ground energy')
        ax.set(title=f"p={summary['p']}: four optimizer starts",xlabel='Objective evaluation within start')
        ax.legend(fontsize=8)
        ax.grid(alpha=.15)
    axes[0].set_ylabel('Best expected energy seen so far')
    fig.tight_layout()
    return fig
