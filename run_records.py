"""External-only run receipts and snapshots shared by research entry points."""

import hashlib
import json
import platform
import shutil
import subprocess
import traceback
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def source_record(files: list[str]) -> dict:
    def git(*args):
        try:
            result = subprocess.run(
                ["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except (OSError, subprocess.TimeoutExpired):
            return None

    status = git("status", "--porcelain", "--untracked-files=normal")
    return {
        "revision": git("rev-parse", "HEAD"),
        "worktree_dirty": status != "" if status is not None else None,
        "files": {name: digest(ROOT / name) for name in files},
    }


def run_task(
    output: Path,
    experiment: str,
    hypothesis: str,
    parameters: dict,
    inputs: dict[str, Path],
    files: list[str],
    synthetic: bool,
    operation,
    forbidden: tuple[Path, ...] = (),
) -> int:
    output = output.resolve()
    if any(output.is_relative_to(path.resolve()) for path in (ROOT, *forbidden)):
        raise ValueError("Output must be outside the source checkout and frozen inputs")
    output.mkdir(parents=True, exist_ok=False)
    receipt = {
        "schema": "random-strategies.run.v1",
        "experiment": experiment,
        "hypothesis": hypothesis,
        "parameters": parameters,
        "synthetic": synthetic,
        "started_at_utc": utc_now(),
        "status": "running",
        "inputs": {},
        "requested_inputs": list(inputs),
        "source": source_record(files),
        "python": platform.python_version(),
        "failures": [],
        "executable_performance_supported": False,
    }
    write_json(output / "run-receipt.json", receipt)
    code = 0
    try:
        (output / "inputs").mkdir()
        for name, source in inputs.items():
            if source.resolve().is_relative_to(ROOT):
                raise ValueError("Input must be external to the source checkout")
            target = output / "inputs" / name
            shutil.copyfile(source, target)
            receipt["inputs"][name] = digest(target)
        operation(output, receipt)
        receipt["status"] = "completed"
    except Exception as error:
        code = 1
        receipt["status"] = "failed"
        receipt["failures"].append({"type": type(error).__name__})
        (output / "failure.log").write_text(traceback.format_exc(), encoding="utf-8")
    receipt["finished_at_utc"] = utc_now()
    receipt["artifacts"] = {
        path.relative_to(output).as_posix(): digest(path)
        for path in sorted(output.rglob("*"))
        if path.is_file() and path.name != "run-receipt.json"
    }
    write_json(output / "run-receipt.json", receipt)
    print(json.dumps({"status": receipt["status"], "experiment": experiment}))
    return code
