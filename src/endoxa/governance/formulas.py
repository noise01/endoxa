"""Strict additive FOF entry points and the supported query fragment."""

from unsat.syntax import App, BoundVar, Const, DeclKind, Expr, Quantifier, SortKind

from endoxa.errors import InvalidArgumentError, RuleSyntaxError, SortMismatchError
from endoxa.governance._solver import parse_fof_statement

_ALLOWED_DECL_KINDS = frozenset(
    {
        DeclKind.UNINTERPRETED,
        DeclKind.NOT,
        DeclKind.AND,
        DeclKind.OR,
        DeclKind.IMPLIES,
        DeclKind.XOR,
        DeclKind.EQ,
        DeclKind.DISTINCT,
        DeclKind.ITE,
    }
)


def parse_premise_fof(text: str) -> tuple[str, str, Expr]:
    """Parse one closed Boolean FOF premise, retaining its name and role.

    Accepts axiom, hypothesis and assumption. Role is neither source nor stance
    and does not determine whether a Rule is defeasible. The syntax and theory
    fragment are the same as check_entailment; this is not a full TPTP reader.
    """
    return _parse_role(text, frozenset({"axiom", "hypothesis", "assumption"}))


def parse_query_fof(text: str) -> tuple[str, str, Expr]:
    """Parse one closed Boolean FOF conjecture, retaining its name and role."""
    return _parse_role(text, frozenset({"conjecture"}))


def _parse_role(text: str, roles: frozenset[str]) -> tuple[str, str, Expr]:
    if not isinstance(text, str):
        msg = "Expected one FOF statement as a string"
        raise RuleSyntaxError(msg)
    name, role, formula = parse_fof_statement(text)
    if role not in roles:
        msg = f"FOF role {role!r} is not accepted here; expected {sorted(roles)}"
        raise RuleSyntaxError(msg)
    _validate_formula(formula)
    return name, role, formula


def _validate_formula(formula: Expr) -> None:
    if not isinstance(formula, Expr):
        msg = "Expected an unsat Expr"
        raise InvalidArgumentError(msg)
    if not formula.is_bool:
        msg = "Premises and conclusion must be Boolean formulas"
        raise SortMismatchError(msg)
    _validate_node(formula, 0)


def _validate_node(node: Expr, bound_depth: int) -> None:
    if not node.is_bool and node.sort.kind is not SortKind.UNINTERPRETED:
        msg = f"Unsupported sort for entailment: {node.sort}"
        raise SortMismatchError(msg)
    if isinstance(node, BoundVar):
        if node.sort.kind is not SortKind.UNINTERPRETED:
            msg = f"Unsupported sort for bound variable: {node.sort}"
            raise SortMismatchError(msg)
        if node.index < 0 or node.index >= bound_depth:
            msg = f"Free first-order variable at de Bruijn index {node.index}"
            raise InvalidArgumentError(msg)
    elif isinstance(node, Quantifier):
        _validate_quantifier(node, bound_depth)
    elif isinstance(node, App):
        _validate_app(node, bound_depth)
    elif isinstance(node, Const):
        if not node.is_bool:
            msg = f"Unsupported constant for entailment: {node}"
            raise InvalidArgumentError(msg)
    else:
        msg = f"Unsupported expression node: {type(node).__name__}"
        raise InvalidArgumentError(msg)


def _validate_app(node: App, bound_depth: int) -> None:
    if node.decl.kind not in _ALLOWED_DECL_KINDS:
        msg = f"Unsupported operator for entailment: {node.decl.name}"
        raise InvalidArgumentError(msg)
    if node.is_const_symbol and node.sort.kind is SortKind.UNINTERPRETED and node.name[0].isupper():
        msg = f"Free first-order variable: {node.name}"
        raise InvalidArgumentError(msg)
    for child in node.args:
        _validate_node(child, bound_depth)


def _validate_quantifier(node: Quantifier, bound_depth: int) -> None:
    if not node.body.is_bool:
        msg = "Quantifier body must be Boolean"
        raise SortMismatchError(msg)
    if any(sort.kind is not SortKind.UNINTERPRETED for sort in node.var_sorts):
        msg = "Quantifiers require bound variables over uninterpreted sorts"
        raise InvalidArgumentError(msg)
    scope_depth = bound_depth + node.num_vars
    _validate_node(node.body, scope_depth)
    for pattern in node.patterns:
        for expr in pattern:
            _validate_node(expr, scope_depth)


__all__ = ["parse_premise_fof", "parse_query_fof"]
