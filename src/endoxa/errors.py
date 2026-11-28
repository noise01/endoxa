"""What this package raises, and one name that catches all of it.

A caller who wants to handle a bad rule string has to be able to name the thing
that gets raised. Wrapping the underlying ``unsat.parser.TPTPParseError`` at
the boundary of :func:`~endoxa.governance.parse_premise_fof` and
:func:`~endoxa.governance.check_consistency` keeps callers decoupled from the
underlying parser error type.

Everything raised on this package's own behalf now derives from
:class:`EndoxaError`. That is a rule with a test behind it rather than a
convention: ``tests/test_error_surface.py`` reads every ``raise`` in the source
and fails on one that does not.

Each class also derives from the built-in exception a caller would reach for
without knowing about this module -- ``TypeError`` for a sort mismatch,
``ValueError`` for an argument out of range. Catching either the built-in or
:class:`EndoxaError` works; the second tells you *whose* failure it was.
"""


class EndoxaError(Exception):
    """Base for every error this package raises on its own behalf.

    Deliberately not raised directly. It exists to be caught: ``except
    EndoxaError`` is the one clause that separates "this library refused" from a
    ``TypeError`` that came from somewhere else in the same block.
    """


class RuleSyntaxError(EndoxaError, ValueError):
    """A rule, axiom or formula string that could not be parsed.

    Carries the offending text, and chains the underlying parser error as its
    cause: ``raise ... from`` keeps the grammar's own diagnosis reachable through
    ``__cause__`` for anyone who wants the column number, without making the
    parser part of this package's public surface.
    """


class SortMismatchError(EndoxaError, TypeError):
    """A term used where a term of another sort was required.

    Raised while an expression is being built rather than when it is solved: an
    ill-sorted formula has no meaning to check, so it is refused at construction.
    """


class InvalidArgumentError(EndoxaError, ValueError):
    """An argument outside the range the function is defined for."""


__all__ = [
    "EndoxaError",
    "InvalidArgumentError",
    "RuleSyntaxError",
    "SortMismatchError",
]
