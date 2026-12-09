# Patterned edges and the nonlocal viscosity of electron fluids

This is the code behind the [Letter and Supplemental Material](https://arxiv.org/abs/2612.02626),
which compare the drag that patterned walls exert on holographic and Dirac fluids.

## Reproducing the results

You will need Python 3.12, Git, Make, and [uv](https://docs.astral.sh/uv/), and the figures
also need LaTeX with `type1cm`, `cm-super`, and `dvipng`. Supplement Fig. S3 needs no
channel solve, so it makes a quick first check. From the repository root, run

```sh
make fig-dirac-edges
```

and Make will use `uv` to install the locked environment. Before running Make, ensure
that the sibling `../holograpy` checkout exists and is on the local `prb-observables`
branch, since `uv` installs it in editable mode and its `Background` method provides
the mean charge density for the fixed-density calculation.

`make all` builds every figure and dataset. Each `fig-*` target has a `data-*` counterpart
that writes its arrays to `data/figures/`, from which the script of the same name in
`scripts/` draws the PDF, and `make tables` and `make quoted-numbers`
write `data/supplement-tables.json` and `data/quoted-numbers.txt`. Most of the time goes
into resolving the channel backgrounds, but reruns reuse the checkpoints in `results/`,
which are grouped by a hash of the solver source.
