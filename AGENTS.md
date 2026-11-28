# AGENTS.md

Engineering guide for coding agents working in `endoxa` (Python 3.14+).

## Repository Layout

- `src/endoxa/errors.py` — `EndoxaError` hierarchy (all library-raised exceptions derive from `EndoxaError`)
- `src/endoxa/syntax/` — Flat ground atom parser (`atoms.py`)
- `src/endoxa/governance/` — Premise checks (`check_consistency`, `check_entailment`, `check_support`), bounded revision proposals (`propose_revision`), input validators, and internal `unsat` adapter (`_solver.py`)
- `src/endoxa/trace/` — Optional trace records and async store protocol (`endoxa[trace]`)
- `src/endoxa/instruments/` — Independent calibration and rule-network coverage measures (`endoxa[coverage]`)
- `examples/` — Runnable scripts verified by `tests/test_examples.py`
- `tests/` — Unit, governance, contract, boundary, example, and README tests

## Architectural & Boundary Invariants

1. **5-Layer Import DAG**: `[tool.importlinter]` in `pyproject.toml` enforces `instruments -> trace -> governance -> syntax -> errors` strictly downward. `endoxa.instruments` must never be imported by lower layers.
2. **`unsat` Backend Boundary**: `unsat>=0.3.0` supplies the SMT solver, `unsat.Expr` AST, and zero-dependency TPTP FOF parser (`unsat.parser`). `unsat.parser` imports stay isolated inside `src/endoxa/governance/_solver.py` (lazily imported at parse time so importing `endoxa.governance` does not load parser/CLI modules), and parser failures are wrapped as `RuleSyntaxError`.
3. **Unified Error Surface**: Every `raise` in `src/endoxa/` must raise an `EndoxaError` subclass (`tests/test_error_surface.py`).
4. **PEP 649 Public Annotations**: Keep runtime-resolvable type annotations on exported symbols (`tests/test_public_annotations.py`). `TC001`/`TC002`/`TC003` are intentionally disabled in `pyproject.toml`.
5. **Documentation & Prose Hygiene**: Keep source comments, docstrings, and markdown strictly in English, free of stale cross-references (`tests/test_package_boundary.py`), and keep `README.md` code blocks and `examples/` scripts runnable (`tests/test_readme.py`, `tests/test_examples.py`).

## Verification Commands

Run all CI checks before committing:

```bash
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run lint-imports
uv run rumdl check .
uv run pytest --cov=endoxa
```

Do not leave a `dist/` build directory lingering in the repository root; pass `--out-dir` outside the repo when testing `uv build` locally.
