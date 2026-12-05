# Percolation and Robustness in Complex Networks

Theoretical and computational study of the Erdős-Rényi-Gilbert random-network model
$G(N,p)$.

## Research themes

- **Phase transition:** identifying the critical mean degree
  $\langle k \rangle_c=1$, emergence of the giant component, and critical exponents
  $\beta$ and $\gamma$.
- **Finite-size behavior:** comparing simulations of finite graph ensembles with
  theoretical predictions.
- **Inverse percolation:** estimating the critical fraction $f_c$ of randomly removed
  nodes and comparing it with $f_c=1-1/\langle k \rangle$.
- **Network robustness:** evaluating how mean connectivity affects resistance to
  random node removal.

## Repository organization

```text
ER-model/
├── README.md
├── requirements.txt
├── Makefile
├── report/
│   ├── report.tex            # Main English report
│   ├── report_long.tex       # Extended report version
│   ├── bibliography.bib
│   └── images/               # Figures referenced by the report
├── presentation/
│   ├── presentation.tex      # English Beamer presentation
│   └── images/               # Figures referenced by the presentation
├── simulation/
│   ├── source/               # Reusable definitions and implementations
│   ├── run_theory.py         # Generate theoretical curves
│   ├── run_phase_transition.py
│   ├── run_inverse_percolation.py
│   ├── run_inverse_percolation_union_find.py
│   ├── phase_transition.ipynb
│   ├── theoretical_graphs.ipynb
│   ├── inverse_percolation.ipynb
│   └── inverse_percolation_union_find.ipynb
└── .github/workflows/
```

The implementation is separated into reusable modules:

- `source/theory.py`: theoretical $S$ and susceptibility $\chi$ calculations.
- `source/phase_transition.py`: igraph ensemble simulation and phase-transition fits.
- `source/inverse_percolation.py`: direct random-node-removal simulation.
- `source/inverse_percolation_union_find.py`: Union-Find/Newman-Ziff implementation.
- `source/io_utils.py`: shared figure output and repository-relative paths.

Every runner saves generated images to both `report/images/` and
`presentation/images/`, so the report and presentation use the same up-to-date
figures.

## Reproducing the results

### 1. Create an environment

Python 3.10 or newer is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

### 2. Run the simulations

From the repository root:

```bash
make figures
```

This runs:

- theoretical curves,
- the phase-transition ensemble,
- direct inverse-percolation simulation,
- Union-Find inverse-percolation simulation.

Individual commands are also available:

```bash
python3 simulation/run_theory.py
python3 simulation/run_phase_transition.py
python3 simulation/run_inverse_percolation.py
python3 simulation/run_inverse_percolation_union_find.py
```

The four notebooks in `simulation/` provide the same entry points as thin
notebook interfaces.

### 3. Compile the documents

With a LuaLaTeX and Biber installation:

```bash
make report
make presentation
```

Or compile them manually:

```bash
cd report
latexmk -pdf -lualatex report.tex

cd ../presentation
latexmk -pdf -lualatex presentation.tex
```

The report is written to `report/report.pdf`; the presentation is written
to `presentation/presentation.pdf`.
