.PHONY: thesis clean figures

thesis: figures
	cd thesis && latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error -outdir=build main.tex

ICON_SVGS := $(wildcard thesis/figures/icons/*.svg)
ICON_PDFS := $(patsubst thesis/figures/icons/%.svg,thesis/build/figures/icons/%.pdf,$(ICON_SVGS))

figures: $(ICON_PDFS)

thesis/build/figures/icons/%.pdf: thesis/figures/icons/%.svg
	mkdir -p thesis/build/figures/icons
	rsvg-convert --format=pdf --output=$@.tmp $<
	mv $@.tmp $@

clean:
	cd thesis && latexmk -C -outdir=build main.tex
