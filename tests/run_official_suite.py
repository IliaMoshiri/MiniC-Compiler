"""Run the 28 official MiniC cases through the command-line interface."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_CASE_PATTERN = re.compile(
    r"^TEST (\d+) [^\n]+\n\nINPUT:\n-+\n(.*?)\nEXPECTED OUTPUT:",
    re.MULTILINE | re.DOTALL,
)
_EXPECTED = {
    8: ("syntax", "expected ';'"),
    9: ("syntax", "expected ')' after condition"),
    10: ("syntax", "expected an expression"),
    11: ("syntax", "expected ')' after parameter list"),
    12: ("lexical", "invalid character '@'"),
    13: ("syntax", "expected an identifier"),
    15: ("semantic", "requires bool, found int"),
    16: ("semantic", "undefined name 'y'"),
    17: ("semantic", "already declared in this scope"),
    18: ("semantic", "cannot modify constant 'x'"),
    19: ("semantic", "argument 2", "requires int, found bool"),
    20: ("semantic", "return requires int, found bool"),
    21: ("semantic", "if condition requires bool, found int"),
    22: ("semantic", "array index requires int, found bool"),
    23: ("semantic", "a void function cannot return a value"),
    25: ("semantic", "used before declaration"),
    26: ("semantic", "expects 2 arguments but received 1"),
    27: ("semantic", "operator '*'", "cannot be applied to bool and int"),
    28: ("semantic", "requires int, found void"),
}


def read_cases(path: Path) -> list[tuple[int, str]]:
    text = path.read_text(encoding="utf-8-sig")
    cases = [(int(number), source) for number, source in _CASE_PATTERN.findall(text)]
    if [number for number, _ in cases] != list(range(1, 29)):
        raise ValueError("Expected cases 1 through 28 in order in the official suite format.")
    return cases


def check_case(number: int, run: subprocess.CompletedProcess[str]) -> str | None:
    if run.stderr:
        return f"Unexpected stderr: {run.stderr.strip()}"
    try:
        payload = json.loads(run.stdout)
    except ValueError:
        return "Compiler output is not valid JSON."

    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        return "Expected a JSON object with schema_version 1."
    diagnostics = payload.get("diagnostics")
    if not isinstance(diagnostics, list):
        return "Expected a diagnostics list."

    expected = _EXPECTED.get(number)
    if expected is None:
        if run.returncode != 0 or payload.get("status") != "ok" or diagnostics:
            return f"Expected success, received exit {run.returncode}: {diagnostics}"
        tree = payload.get("ast")
        if not isinstance(tree, dict) or tree.get("kind") != "Program":
            return "Expected a Program AST."
        if not isinstance(payload.get("symbols"), list):
            return "Expected a symbol list."
        return None

    phase, *fragments = expected
    if run.returncode != 1 or payload.get("status") != "error":
        return f"Expected a {phase} error, received exit {run.returncode}."
    if "ast" in payload or "symbols" in payload:
        return "Failure output must not contain a valid AST or symbol list."
    if not diagnostics or any(
        not isinstance(item, dict) or item.get("phase") != phase for item in diagnostics
    ):
        return f"Expected {phase} diagnostics, received {diagnostics}."
    if not any(
        all(fragment in str(item.get("message", "")).casefold() for fragment in fragments)
        for item in diagnostics
    ):
        return f"Expected diagnostic fragments {fragments}, received {diagnostics}."
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", type=Path, help="Path to the official test suite text file")
    args = parser.parse_args()
    try:
        cases = read_cases(args.suite)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    passed = 0
    with TemporaryDirectory() as directory:
        path = Path(directory) / "case.mc"
        for number, source in cases:
            path.write_text(source, encoding="utf-8")
            try:
                run = subprocess.run(
                    [sys.executable, "-B", "-m", "minic", str(path)],
                    cwd=_PROJECT_ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=10,
                    check=False,
                )
                failure = check_case(number, run)
            except subprocess.TimeoutExpired:
                failure = "Compiler timed out."
            if failure is None:
                passed += 1
                print(f"PASS {number:02d}")
            else:
                print(f"FAIL {number:02d}: {failure}")

    print(f"{passed}/{len(cases)} official cases passed.")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())