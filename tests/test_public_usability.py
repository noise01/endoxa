"""Public interfaces return ``unsat.Expr`` values that compose with ``unsat`` and coverage."""

from unsat import UNSAT, Expr, Solver
from unsat.parser import to_tptp_expr

from endoxa.governance import parse_premise_fof, parse_query_fof
from endoxa.instruments.coverage import build_predicate_graph, rule_antecedent_links


def test_parsed_premises_and_queries_interop_with_unsat_and_coverage() -> None:
    name, role, rule_expr = parse_premise_fof(
        "fof(sample, axiom, ![X] : (human(X) => mortal(X))).",
    )
    assert (name, role) == ("sample", "axiom")
    assert isinstance(rule_expr, Expr)

    body = to_tptp_expr(rule_expr)
    _, _, restored = parse_premise_fof(f"fof(sample, axiom, {body}).")
    assert restored is rule_expr

    _, _, fact_expr = parse_premise_fof("fof(fact, axiom, human(socrates)).")
    q_name, q_role, query_expr = parse_query_fof("fof(goal, conjecture, mortal(socrates)).")
    assert (q_name, q_role) == ("goal", "conjecture")
    assert isinstance(query_expr, Expr)

    solver = Solver(rule_expr.ctx)
    solver.add(rule_expr, fact_expr, rule_expr.ctx.mk_not(query_expr))
    assert solver.check() is UNSAT

    graph = build_predicate_graph([rule_expr])
    assert graph.has_edge("human", "mortal")
    assert rule_antecedent_links([rule_expr]) == {"mortal": {"human"}}
