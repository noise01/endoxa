"""Internal adapter wrapping ``unsat`` for premise parsing and satisfiability checks."""

from collections.abc import Sequence

from unsat import Expr, Solver, SolveResult, default_context

from endoxa.errors import InvalidArgumentError, RuleSyntaxError
from endoxa.governance.results import SolverStatus


def parse_fof_statement(text: str) -> tuple[str, str, Expr]:
    """Parse one TPTP ``fof`` statement into ``(name, role, formula)``.

    Raises:
        RuleSyntaxError: If ``text`` is malformed, chaining the parser error as
            ``__cause__``.
    """
    # Imported lazily so importing endoxa.governance avoids loading unsat.parser.
    from unsat.parser import TPTPParseError, parse_fof  # noqa: PLC0415

    try:
        return parse_fof(text, ctx=default_context())
    except TPTPParseError as exc:
        msg = f"not a well-formed TPTP fof statement: {text!r}"
        raise RuleSyntaxError(msg) from exc


def make_ground_atom(predicate: str, args: tuple[str, ...]) -> Expr:
    """Build a ground Boolean predicate application over uninterpreted constants."""
    ctx = default_context()
    u_sort = ctx.mk_uninterpreted_sort("U")
    arg_exprs = tuple(ctx.mk_const(arg, u_sort) for arg in args)
    decl = ctx.mk_decl(predicate, (u_sort,) * len(arg_exprs), ctx.bool_sort)
    return ctx.mk_app(decl, *arg_exprs)


def negate(expr: Expr) -> Expr:
    """Return the logical negation of ``expr`` in its own context."""
    return expr.ctx.mk_not(expr)


def disjoin(*exprs: Expr) -> Expr:
    """Return the logical disjunction of ``exprs`` in their shared context."""
    ctx = exprs[0].ctx
    for expr in exprs[1:]:
        if expr.ctx is not ctx:
            msg = "All formulas in a disjunction must belong to the same Context"
            raise InvalidArgumentError(msg)
    return ctx.mk_or(*exprs)


def check_satisfiability(
    formulas: Sequence[Expr],
    assumptions: Sequence[Expr] = (),
    *,
    max_rounds: int | None = None,
    max_matches: int | None = None,
) -> tuple[SolverStatus, tuple[Expr, ...]]:
    """Check ``formulas`` under ``assumptions`` and return ``(status, unsat_core)``."""
    all_exprs = (*formulas, *assumptions)
    ctx = all_exprs[0].ctx if all_exprs else default_context()
    for expr in all_exprs[1:]:
        if expr.ctx is not ctx:
            msg = "All formulas and assumptions must belong to the same Context"
            raise InvalidArgumentError(msg)

    solver = Solver(ctx)
    if formulas:
        solver.add(*formulas)
    verdict = solver.check(
        *assumptions,
        max_quantifier_rounds=max_rounds,
        max_quantifier_matches=max_matches,
    )
    if verdict is SolveResult.SAT:
        return "SAT", ()
    if verdict is SolveResult.UNSAT:
        return "UNSAT", tuple(solver.unsat_core())
    return "UNKNOWN", ()
