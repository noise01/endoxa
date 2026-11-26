"""Importing this package does not eagerly load parser or CLI modules.

A caller that only counts Brier scores or builds premise checks should not pay
for loading ``unsat.parser`` or ``unsat.cli`` at import time. The TPTP parser
is imported lazily on the first parse via :mod:`endoxa.governance._solver`.

Each check runs in a fresh interpreter. Once a module is in ``sys.modules`` the
question cannot be asked any more, and the suite has almost certainly imported
everything by the time this runs.
"""

import subprocess
import sys

import pytest

#: Modules a caller can import without loading ``unsat.parser`` or ``unsat.cli``.
PARSERLESS = [
    "endoxa.errors",
    "endoxa.governance",
    "endoxa.instruments.calibration",
    "endoxa.instruments.coverage",
    "endoxa.syntax",
    "endoxa.trace",
]


def _in_fresh_interpreter(script: str) -> str:
    result = subprocess.run(  # noqa: S603 - our own interpreter, our own script
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


@pytest.mark.parametrize("module", PARSERLESS)
def test_importing_it_does_not_load_the_parser_or_cli(module):
    loaded = _in_fresh_interpreter(
        f"import sys, {module}; "
        "print('unsat.parser' in sys.modules or 'unsat.cli' in sys.modules or 'lark' in sys.modules)"
    )
    assert loaded == "False", f"importing {module} eagerly loaded a parser/CLI module"


def test_the_check_can_fail():
    """The control: the same question, asked where parsing has to load the parser."""
    loaded = _in_fresh_interpreter(
        "import sys\nfrom endoxa.governance import parse_premise_fof\n"
        "parse_premise_fof('fof(r, axiom, human(a)).')\n"
        "print('unsat.parser' in sys.modules)",
    )
    assert loaded == "True", "parsing did not load unsat.parser, so the check above proves nothing"
