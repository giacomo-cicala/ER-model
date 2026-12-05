.PHONY: figures theory phase inverse-percolation inverse-percolation-union-find report presentation clean

figures: theory phase inverse-percolation inverse-percolation-union-find

theory:
	python3 simulation/run_theory.py

phase:
	python3 simulation/run_phase_transition.py

inverse-percolation:
	python3 simulation/run_inverse_percolation.py

inverse-percolation-union-find:
	python3 simulation/run_inverse_percolation_union_find.py

report:
	cd report && latexmk -pdf -lualatex report.tex

presentation:
	cd presentation && latexmk -pdf -lualatex presentation.tex

clean:
	rm -f report/*.aux report/*.bbl report/*.bcf report/*.blg \
		report/*.fdb_latexmk report/*.fls report/*.log \
		report/*.out report/*.pdf report/*.run.xml \
		report/*.synctex.gz
	rm -f presentation/*.aux presentation/*.nav presentation/*.out \
		presentation/*.pdf presentation/*.snm presentation/*.toc \
		presentation/*.vrb
