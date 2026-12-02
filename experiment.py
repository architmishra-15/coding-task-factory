"""Run a real control, reference and mutation experiment on the daily window task."""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from generate import generate


def experiment(repo):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        generate(repo, root / "tasks")
        task = root / "tasks/dailywindow"
        print("\n" + (task / "instruction.md").read_text(), flush=True)
        app = root / "checkout"
        shutil.copytree(repo, app, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        env = dict(os.environ, PYTHONPATH=str(app / "src"), PYTHONDONTWRITEBYTECODE="1",
                   PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        def check(label, code):
            proc = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=no",
                                   str(task / "tests/test_feature.py")], cwd=app, env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            last = proc.stdout.strip().splitlines()[-1]
            print(f"{label}: {last}", flush=True)
            if proc.returncode != code:
                raise RuntimeError(proc.stdout)
            return last
        check("Unmodified Click", 1)
        subprocess.run(["git", "apply", "--no-index", str(task / "solution/reference.patch")],
                       cwd=app, check=True)
        check("Reference patch", 0)
        source = app / "src/click/types.py"
        original = source.read_text(encoding="utf-8")
        bad = original.replace("(h2 * 60 + m2 - start) % 1440", "h2 * 60 + m2 - start")
        assert bad != original
        source.write_text(bad, encoding="utf-8")
        print("Mutation: remove modulo 1440 from the duration calculation.", flush=True)
        summary = check("Incorrect implementation", 1)
        if "1 failed, 6 passed" not in summary:
            raise RuntimeError(summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("repo", type=Path)
    experiment(p.parse_args().repo.resolve())
