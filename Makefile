.DEFAULT_GOAL := all
.DELETE_ON_ERROR:

UV ?= uv
NUMBA_THREADS ?= 4
DATA_DIR ?= data
FIGURES_DIR ?= figures

export OPENBLAS_NUM_THREADS := 1
export VECLIB_MAXIMUM_THREADS := 1
export OMP_NUM_THREADS := 1
export NUMBA_NUM_THREADS := $(NUMBA_THREADS)
export MPLBACKEND := Agg
export MPLCONFIGDIR := $(CURDIR)/.cache/matplotlib
export NUMBA_CACHE_DIR := $(CURDIR)/.cache/numba
export PAPER_DATA_DIR := $(DATA_DIR)
export PAPER_FIGURES_DIR := $(FIGURES_DIR)

SRC := src/patterned_edges
CALC := $(SRC)/calculations
PY := $(UV) run --locked --no-sync python
PAPER := $(UV) run --locked --no-sync textured-edges
ENV := .venv/.paper-ready
FIGURE_STEMS := clean_response freezeout resolved walls dirac_edges wall-axion-drag
FIG_TARGETS := $(addprefix fig-,$(subst _,-,$(FIGURE_STEMS))) fig-setup
DATA_TARGETS := $(addprefix data-,$(subst _,-,$(FIGURE_STEMS)))
ARRAYS := $(addprefix $(DATA_DIR)/figures/,$(addsuffix .npz,$(FIGURE_STEMS)))
PDFS := $(addprefix $(FIGURES_DIR)/,$(addsuffix .pdf,setup $(FIGURE_STEMS)))
REPORTS := neutral-spectrum.npz freezeout_neutral.json wall_axion_drag.json strong_walls.json \
	incoherent_modulus.json wall-sweeps.json planar_response.json spectrum_mu0p01.json \
	fixed_density_crossing.json strip_wall_matrix.json
RAW := $(addprefix $(DATA_DIR)/,$(REPORTS))

.PHONY: help all figures data tables quoted-numbers recompute sync $(FIG_TARGETS) $(DATA_TARGETS)

help:
	@printf '%s\n' 'make all          Build the manuscript figures, their arrays, and the table data' \
		'make figures      Build the seven manuscript PDFs' \
		'make data         Build figure arrays, tables, and numerical checks' \
		'make recompute    Repeat the simulations and draw the figures from the new results' \
		'Figure targets' '  $(FIG_TARGETS)' 'Data-only targets' '  $(DATA_TARGETS)'

all: data figures
figures: $(PDFS)
data: $(RAW) $(ARRAYS) tables quoted-numbers
tables: $(DATA_DIR)/tables.json
quoted-numbers: $(DATA_DIR)/quoted-numbers.txt
sync: $(ENV)
recompute:
	$(MAKE) RECOMPUTE=1 DATA_DIR=data/recomputed FIGURES_DIR=figures/recomputed all

$(ENV): pyproject.toml uv.lock .python-version
	$(UV) sync --locked
	@touch $@

PLOT_STYLE := scripts/style.py scripts/revtex.py $(SRC)/paths.py uv.lock
PLOT_DATA := $(wildcard $(SRC)/*.py) uv.lock

fig-setup: $(FIGURES_DIR)/setup.pdf
$(FIGURES_DIR)/setup.pdf: scripts/setup.py $(PLOT_STYLE) | $(ENV)
	$(PY) scripts/setup.py

define figure
fig-$(subst _,-,$(1)): $(FIGURES_DIR)/$(1).pdf
data-$(subst _,-,$(1)): $(DATA_DIR)/figures/$(1).npz

$(FIGURES_DIR)/$(1).pdf: scripts/$(subst -,_,$(1)).py $(PLOT_STYLE) $(DATA_DIR)/figures/$(1).npz | $(ENV)
	$$(PY) scripts/$(subst -,_,$(1)).py

$(DATA_DIR)/figures/$(1).npz: $$(PLOT_DATA) | $(ENV)
	$$(PAPER) figure-data $(1)
endef
$(foreach stem,$(FIGURE_STEMS),$(eval $(call figure,$(stem))))

$(DATA_DIR)/figures/clean_response.npz $(DATA_DIR)/figures/freezeout.npz: $(addprefix $(DATA_DIR)/,neutral-spectrum.npz freezeout_neutral.json)
$(DATA_DIR)/figures/walls.npz: $(addprefix $(DATA_DIR)/,neutral-spectrum.npz wall-sweeps.json strong_walls.json)
$(DATA_DIR)/figures/wall-axion-drag.npz: $(DATA_DIR)/wall_axion_drag.json
$(DATA_DIR)/figures/resolved.npz: $(addprefix $(DATA_DIR)/,planar_response.json strip_wall_matrix.json fixed_density_crossing.json)

$(DATA_DIR)/tables.json: $(RAW) $(PLOT_DATA) $(CALC)/axion_freezeout.py | $(ENV)
	$(PAPER) calculate tables

$(DATA_DIR)/quoted-numbers.txt: $(RAW) $(PLOT_DATA) | $(ENV)
	$(PAPER) calculate quoted-numbers

ifeq ($(RECOMPUTE),1)
CALCULATIONS := $(PLOT_DATA) $(wildcard $(CALC)/*.py)

define calculate
$(DATA_DIR)/$(1): $$(addprefix $(DATA_DIR)/,$(3)) $$(CALCULATIONS) | $(ENV)
	$$(PAPER) calculate $(2)
endef
$(eval $(call calculate,neutral-spectrum.npz,neutral-spectrum))
$(eval $(call calculate,freezeout_neutral.json,mirror-freezeout,neutral-spectrum.npz))
$(eval $(call calculate,wall_axion_drag.json,wall-axion,freezeout_neutral.json))
$(eval $(call calculate,strong_walls.json,classical-walls))
$(eval $(call calculate,incoherent_modulus.json,incoherent-modulus))
$(eval $(call calculate,wall-sweeps.json,wall-sweeps,neutral-spectrum.npz strong_walls.json incoherent_modulus.json))
$(eval $(call calculate,planar_response.json,charged-spectrum))
$(eval $(call calculate,spectrum_mu0p01.json,near-neutral-spectrum))
$(eval $(call calculate,fixed_density_crossing.json,fixed-density))
$(eval $(call calculate,strip_wall_matrix.json,charged-wall-matrix,fixed_density_crossing.json planar_response.json))
else
$(RAW): $(DATA_DIR)/%: paper-data/%
	@mkdir -p $(@D)
	@tmp=$$(mktemp "$@.XXXXXX") && trap 'rm -f "$$tmp"' EXIT && cp "$<" "$$tmp" && mv "$$tmp" "$@"
endif
