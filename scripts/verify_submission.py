"""Check the saved submission, numerical claims, PDF page count and result provenance."""
from pathlib import Path
import json
import sys
import nbformat
import numpy as np
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.comparison import load_comparison


def main():
    rows=load_comparison(ROOT/'results')
    exported=json.loads((ROOT/'results/classical_qaoa_comparison.json').read_text())
    assert rows==exported,'comparison export is stale'
    notebook=nbformat.read(ROOT/'flight_scheduling_qaoa.ipynb',as_version=4)
    nbformat.validate(notebook)
    cells=[c for c in notebook.cells if c.cell_type=='code']
    assert all(c.execution_count is not None for c in cells),'notebook has unexecuted cells'
    assert not any(o.output_type=='error' for c in cells for o in c.outputs),'notebook has errors'
    report=(ROOT/'report.md').read_text()
    for row in rows[1:]:
        assert f"{row['optimized_expected_energy']:.6f}" in report,'report energy does not match results'
        for key in ('exact_feasible_probability','exact_optimal_probability','sampled_feasible_fraction','sampled_optimal_fraction'):
            assert f"{100*row[key]:.2f}%" in report,f'report probability missing or stale: {key}'
    assert rows[0]['best_feasible_cut']==18
    assert all(row['best_feasible_cut']==18 for row in rows)
    for p in (1,2):
        summary=json.loads((ROOT/f'results/qaoa_p{p}_summary.json').read_text())
        for angle in summary['gamma']+summary['beta']:
            assert f'{angle:.9f}' in report,'reported angle is stale'
    pdf=PdfReader(ROOT/'output/pdf/flight_scheduling_report.pdf')
    assert len(pdf.pages)==5,'report must be five pages'
    text='\n'.join(page.extract_text() for page in pdf.pages)
    for label in ('Figure 1.','Figure 2.','Figure 3.','AI-use disclosure'):
        assert label in text,f'PDF missing {label}'
    for value in ('-3.429724','-12.867429','34.10%','13.00%'):
        assert value in text,f'PDF missing numerical result {value}'
    for name in ('conflict_graph','departure_allocation','qaoa_p1_probabilities','qaoa_p2_probabilities','classical_qaoa_comparison','qaoa_convergence'):
        assert (ROOT/f'results/{name}.png').is_file(),f'missing figure {name}'
    record=json.loads((ROOT/'results/final_verification.json').read_text())
    assert record['clean_environment']['passed'] and record['tests_passed']==22
    assert record['clean_environment']['max_probability_difference']<1e-10
    print(f'Submission verified: {len(cells)} executed code cells; 5 PDF pages; reported numbers and angles match; clean-environment checks recorded.')


if __name__=='__main__':
    main()
