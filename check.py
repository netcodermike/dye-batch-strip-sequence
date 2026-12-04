"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

steps = report["ranked_steps"]
assert [row["difference"] for row in steps] == [12, 10, 5, 2, 0]
assert [row["above_limit"] for row in steps] == [True, True, False, False, False]
assert steps[0]["before"] == "O2" and steps[0]["after"] == "O3"
assert report["strips"]["Ocean strip"]["mean_difference"] == 5.666667
from core import analyze

entry = {"id": "A", "lab": [0, -2, 5]}
assert analyze({"strips": [{"name": "A", "swatches": [entry]}]})["ranked_steps"] == []
pair = [{"name": "A", "swatches": [entry, {"id": "B", "lab": [3, 2, 5]}]}]
assert analyze({"limit": 5, "strips": pair})["ranked_steps"][0]["above_limit"] is False
rejects({"strips": [{"name": "A", "swatches": [entry, entry]}]})
rejects({"strips": [{"name": "A", "swatches": [{"id": "A", "lab": [101, 0, 0]}]}]})

print("Synthetic sample and edge cases passed.")
