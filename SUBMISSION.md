# Submission guide

## What to submit

1. `output/pdf/flight_scheduling_report.pdf`: the final **five-page report**, including references and AI-use disclosure.
2. `flight_scheduling_qaoa.ipynb`: executed main artifact with explanations, code, figures and results.
3. The project folder or GitHub link if source is requested: include `src/`, `tests/`, `results/`, `README.md`, `environment.yml` and dependency files. The notebook imports `src/`, so the notebook alone is not a standalone executable submission.
4. `presentation_outline.md` is ready if a presentation is requested; the supplied grading rubric does not explicitly require one.

The repository is private. If a grader needs GitHub access, grant access or submit the files through the course system; a private URL alone does not give access. No submission to the course system or messages to teaching staff have been made.

## Rubric mapping

| Category | Evidence |
|---|---|
| Theory (2) | Report pp. 1–2: classical optimum proof, QUBO expansion, penalty guarantee, Ising mapping and H_C|x> = E(x)|x>. |
| Implementation (3) | Report p. 3; README setup; executed notebook; source modules; 22 tests and clean-environment record. |
| Results (2) | Report pp. 4–5: noiseless p=1/p=2 results, exact baseline, modes versus samples versus expectation, differences explained. |
| Report (1) | Five-page PDF, three numbered figures, references and AI-use disclosure. |

## Completed checks

- Exact optimum independently proved and enumerated.
- All 64 Hamiltonian energies checked against the classical QUBO.
- Cost/mixer circuit checked against independent matrix evolution.
- All comparison tables and charts use computed results.
- Full notebook and 22 tests run in a separate clean Python 3.11 Conda environment.
- Fixed-seed results reconciled across the original and clean environments.
- Report equations and all five rendered PDF pages reviewed.
- All five requested visualization types are included in the notebook and results folder.

## Before submitting

Review the report and practice the six-minute explanation. Ensure the author name and course identifier are correct, follow any instructor-specific submission format, and retain the AI-use disclosure. The project does not require noise simulation or hardware execution. Course notation was aligned with the supplied topic list and standard bra-ket notation; the password-protected notes were not accessible, so exact instructor-specific notation was not verified.
