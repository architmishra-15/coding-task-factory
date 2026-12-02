"""Generate five independent Harbor tasks from a clean local Click checkout."""
import argparse
import ast
import difflib
import json
import subprocess
import textwrap
from pathlib import Path

from contracts import CONTRACTS

BASE = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
ROOT = Path(__file__).resolve().parent


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def diff(path, before, after):
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                        "a/" + path, "b/" + path))


def generate(repo, output):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()
    if git("rev-parse", "HEAD") != BASE or git("status", "--porcelain"):
        raise ValueError("Use a clean checkout of Click 8.5.1 at " + BASE)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Output must be empty")
    paths = ["src/click/types.py", "src/click/__init__.py"]
    types, exports = [(repo / path).read_text(encoding="utf-8") for path in paths]
    classes = {n.name for n in ast.parse(types).body if isinstance(n, ast.ClassDef)}
    if "ParamType" not in classes:
        raise ValueError("Expected Click ParamType extension point")
    regressions = sorted(str(p.relative_to(repo).as_posix()) for p in (repo / "tests").rglob("test_*.py"))
    for c in CONTRACTS:
        if c.symbol in classes or c.symbol in exports:
            raise ValueError(f"{c.symbol} already exists")
        folder = output / c.symbol.lower()
        method = textwrap.indent(c.implementation, " " * 12)
        addition = f'\n\nclass {c.symbol}(ParamType):\n    name = "{c.symbol.lower()}"\n\n    def convert(self, value, param, ctx):\n        import re\n\n        try:\n{method}\n        except (ValueError, TypeError):\n            self.fail("Invalid {c.symbol} value", param, ctx)\n'
        patch = diff(paths[0], types, types + addition) + diff(paths[1], exports, exports + f"\nfrom .types import {c.symbol} as {c.symbol}\n")
        write(folder / "instruction.md", f"# {c.purpose}\n\nExpose a new click.{c.symbol}() parameter type. {c.rules} Invalid input must produce a normal Click usage error identifying the option. Preserve all existing behavior.\n")
        write(folder / "solution/reference.patch", patch)
        write(folder / "solution/solve.sh", "#!/bin/sh\nset -eu\ncd /app\ngit apply /solution/reference.patch\n")
        write(folder / "environment/Dockerfile", f"""FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git less && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN git init && git remote add origin https://github.com/pallets/click && git fetch --depth 1 origin {BASE} && git checkout --detach FETCH_HEAD && test "$(git rev-parse HEAD)" = "{BASE}"
RUN pip install --no-cache-dir -e . pytest==8.4.2
""")
        write(folder / "task.toml", f'version = "1.0"\n[metadata]\nauthor_name = "Archit Mishra"\nrepository = "https://github.com/pallets/click"\nbase_commit = "{BASE}"\nlicense = "BSD-3-Clause"\n[verifier]\ntimeout_sec = 600\n[agent]\ntimeout_sec = 900\n')
        tests = """import click
from click.testing import CliRunner

def invoke(raw):
    seen = []
    @click.command()
    @click.option("--setting", type=click.SYMBOL(), required=True)
    def command(setting):
        seen.append(setting)
    result = CliRunner().invoke(command, ["--setting", raw])
    return result, seen
""".replace("SYMBOL", c.symbol)
        names = []
        for i, (value, expected) in enumerate(c.examples):
            name = f"test_valid_{i}"
            tests += f"\ndef {name}():\n    result, seen = invoke({value!r})\n    assert result.exit_code == 0, result.output\n    assert seen == [{expected!r}]\n    assert type(seen[0]) is {type(expected).__name__}\n"
            names.append(name)
        for i, value in enumerate(c.invalid):
            name = f"test_invalid_{i}"
            tests += f'\ndef {name}():\n    result, seen = invoke({value!r})\n    assert result.exit_code == 2\n    assert "--setting" in result.output\n    assert not seen\n'
            names.append(name)
        write(folder / "tests/test_feature.py", tests)
        write(folder / "tests/fail_to_pass.json", json.dumps(["test_feature.py::" + n for n in names], indent=2))
        write(folder / "tests/pass_to_pass.json", json.dumps(regressions, indent=2))
        write(folder / "tests/verify.py", (ROOT / "verify.py").read_text())
        write(folder / "tests/test.sh", "#!/bin/sh\nset -eu\ncd /app\npython /tests/verify.py\n")
        print(f"Generated {c.symbol}: {len(names)} feature cases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    generate(args.repo.resolve(), args.output.resolve())

