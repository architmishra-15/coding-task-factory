"""Run regression and feature gates separately and preserve both pytest logs."""
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).parent
logs = Path("/logs/verifier")
logs.mkdir(parents=True, exist_ok=True)
score = logs / "reward.txt"
regressions = json.loads((ROOT / "pass_to_pass.json").read_text())


def run(label, targets):
    xml = logs / (label + ".xml")
    with (logs / (label + ".log")).open("w") as stream:
        rc = subprocess.call([sys.executable, "-m", "pytest", "-q", "--junitxml", str(xml), *targets],
                             stdout=stream, stderr=subprocess.STDOUT)
    if rc not in (0, 1):
        raise RuntimeError(f"{label} pytest infrastructure failure: {rc}")
    return rc, ET.parse(xml).findall(".//testcase")


reg_rc, _ = run("regression", regressions)
features = json.loads((ROOT / "fail_to_pass.json").read_text())
_, cases = run("feature", [str(ROOT / node) for node in features])
if len(cases) != len(features):
    raise RuntimeError("Unexpected feature test count")
passed = sum(all(case.find(tag) is None for tag in ("failure", "error", "skipped")) for case in cases)
score.write_text(str(0.0 if reg_rc else passed / len(features)))
