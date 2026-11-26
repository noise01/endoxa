"""Parse closed FOF rules into ``unsat.Expr`` values and inspect rule coverage."""

from unsat import Expr
from unsat.parser import to_tptp_expr

from endoxa.governance import parse_premise_fof
from endoxa.instruments.coverage import rule_antecedent_links

name, role, rule_expr = parse_premise_fof(
    "fof(rule_mortal, axiom, ![X] : (human(X) => mortal(X))).",
)
print(f"parsed header: {name} ({role})")
print(f"unsat expr type: {isinstance(rule_expr, Expr)}")
print(f"expression body: {to_tptp_expr(rule_expr)}")
print(f"antecedent links: {rule_antecedent_links([rule_expr])}")
