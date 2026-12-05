"""Each skill's worked example runs end to end and matches its golden output."""

import json
import subprocess
import sys
from pathlib import Path


def run_script(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *[str(a) for a in args]],
        capture_output=True,
        text=True,
        check=False,
    )


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_memory_garden_example(repo_root: Path) -> None:
    fixtures = repo_root / "tests" / "fixtures" / "memory-garden"
    result = run_script(
        repo_root / "skills" / "memory-garden" / "scripts" / "garden.py",
        fixtures / "memories.json",
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == load_json(fixtures / "expected-report.json")
