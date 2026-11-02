.PHONY: thesis clean

thesis:
	cd thesis && latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error -outdir=build main.tex

clean:
	cd thesis && latexmk -C -outdir=build main.tex
