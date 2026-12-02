"""Require a single completed trial with the expected verifier reward."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

results = list(Path(sys.argv[1]).glob("*/result.json"))
if len(results) != 1:
    raise SystemExit(f"Expected one trial, got {len(results)}")
trial = json.loads(results[0].read_text())
verifier = trial.get("verifier_result") or {}
reward = (verifier.get("rewards") or {}).get("reward")
regression = ET.parse(results[0].parent / "verifier/regression.xml")
if regression.findall(".//failure") or regression.findall(".//error") or not regression.findall(".//testcase"):
    raise SystemExit("Upstream baseline failed")
expected = {"oracle": 1.0, "nop": 0.0}[sys.argv[2]]
if trial.get("exception_info") or reward != expected:
    raise SystemExit(f"Unexpected trial result: reward={reward}, exception={trial.get('exception_info')}")
print(f"{results[0].parent.name}: {sys.argv[2]} reward {reward}")

