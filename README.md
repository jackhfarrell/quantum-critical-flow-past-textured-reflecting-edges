# Quantum critical flow past textured reflecting edges

This repository contains the code and numerical data I used for
*Quantum critical flow past textured reflecting edges*. The
[first commit](https://github.com/jackhfarrell/quantum-critical-flow-past-textured-reflecting-edges/tree/b7379d6c6ed0188aedfe87688e0c1baabbb651d8)
contains the materials for the earlier version, *Patterned edges and the nonlocal
viscosity of electron fluids*.

With Python 3.12, Git, Make, [uv](https://docs.astral.sh/uv/), and LaTeX with
`type1cm`, `cm-super`, and `dvipng`, run

```sh
make all
```

The build installs `holograpy` v0.1.0 from GitHub, then writes the
seven figures to `figures/` and their arrays, table data, and numerical checks
to `data/`. For a quick check that needs no channel solve, run `make fig-dirac-edges`.

To repeat the simulations, run `make recompute`. This can take hours and uses
checkpoints in `results/` when available. The new data and figures go in
`data/recomputed/` and `figures/recomputed/`.
