#!/usr/bin/env python3
"""Run SIMPLIS schematics through SIMetrix embedded Python.

This wrapper is launched by normal Python. It writes a temporary embedded
Python script, executes it through SxCommand.exe, then waits for the summary
file that the embedded script updates as each schematic finishes.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import time


COMMON_INSTALL_DIRS = [
    Path("C:/Program Files/SIMetrix950/bin64"),
    Path("C:/Program Files/SIMetrix940/bin64"),
    Path("C:/Program Files/SIMetrix930/bin64"),
    Path("C:/Program Files (x86)/SIMetrix940/bin64"),
]


def resolve_existing(path_text: str | None) -> Path | None:
    if not path_text:
        return None
    path = Path(path_text).expanduser()
    return path if path.exists() else None


def find_executable(explicit: str | None, env_name: str, executable_name: str) -> Path:
    candidate = resolve_existing(explicit) or resolve_existing(os.environ.get(env_name))
    if candidate:
        return candidate

    for directory in COMMON_INSTALL_DIRS:
        candidate = directory / executable_name
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        f"Could not find {executable_name}. Pass --{env_name.lower()} or set {env_name}."
    )


def collect_schematics(target: Path, recursive: bool) -> list[Path]:
    target = target.resolve()
    if target.is_file():
        if target.suffix.lower() != ".sxsch":
            raise ValueError(f"Expected a .sxsch file, got {target}")
        return [target]
    if not target.is_dir():
        raise FileNotFoundError(f"Target does not exist: {target}")

    pattern = "**/*.sxsch" if recursive else "*.sxsch"
    schematics = sorted(path.resolve() for path in target.glob(pattern))
    if not schematics:
        raise FileNotFoundError(f"No .sxsch files found under {target}")
    return schematics


def default_summary_path(target: Path) -> Path:
    base_dir = target if target.is_dir() else target.parent
    return (base_dir / "results" / "simplis_run_summary.csv").resolve()


def detail_path_for(summary_path: Path) -> Path:
    return summary_path.with_name(summary_path.stem.replace("_summary", "_details") + ".txt")


def embedded_script_text(schematics: list[Path], summary_path: Path, detail_path: Path) -> str:
    payload = {
        "schematics": [str(path) for path in schematics],
        "summary_path": str(summary_path),
        "detail_path": str(detail_path),
    }
    payload_json = json.dumps(payload)
    return textwrap.dedent(
        f"""
        from pathlib import Path
        import csv
        import json
        import time
        import traceback

        import simetrix as sx

        CONFIG = json.loads({payload_json!r})
        SCHEMATICS = [Path(path) for path in CONFIG["schematics"]]
        SUMMARY_PATH = Path(CONFIG["summary_path"])
        DETAIL_PATH = Path(CONFIG["detail_path"])


        def as_text(value):
            return "" if value is None else str(value)


        def append_detail(message):
            DETAIL_PATH.parent.mkdir(parents=True, exist_ok=True)
            with DETAIL_PATH.open("a", encoding="utf-8") as handle:
                handle.write(message.rstrip() + "\\n")


        def write_summary(rows):
            SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
            with SUMMARY_PATH.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "status",
                        "schematic",
                        "elapsed_s",
                        "schematic_valid",
                        "simulator_mode",
                        "run_status",
                        "run_success",
                        "data_groups",
                        "error",
                    ],
                )
                writer.writeheader()
                writer.writerows(rows)


        def run_schematic(path):
            start = time.time()
            row = {{
                "status": "FAIL",
                "schematic": path.name,
                "elapsed_s": "",
                "schematic_valid": "",
                "simulator_mode": "",
                "run_status": "",
                "run_success": "",
                "data_groups": "",
                "error": "",
            }}

            try:
                schem = sx.openSchematic(str(path), [sx.SchematicOptions.VISIBLE])
                row["schematic_valid"] = as_text(schem.valid)
                row["simulator_mode"] = as_text(schem.simulatorMode)

                if not schem.valid:
                    row["status"] = "OPEN_FAILED"
                    row["error"] = "schematic did not open as valid"
                    return row

                sim = schem.run()
                row["run_status"] = as_text(sim.status)
                row["run_success"] = as_text(sim.status == sx.RunStatus.success)

                if getattr(sim, "dataGroups", None):
                    row["data_groups"] = ";".join(group.name for group in sim.dataGroups)

                if getattr(sim, "errorMessage", None):
                    row["error"] = as_text(sim.errorMessage)

                row["status"] = "PASS" if sim.status == sx.RunStatus.success else "FAIL"
                return row
            except Exception:
                row["status"] = "EXCEPTION"
                row["error"] = traceback.format_exc().replace("\\r", " ").replace("\\n", " ")[:1000]
                append_detail(f"EXCEPTION while running {{path.name}}\\n{{traceback.format_exc()}}")
                return row
            finally:
                row["elapsed_s"] = f"{{time.time() - start:.2f}}"


        def main():
            if DETAIL_PATH.exists():
                DETAIL_PATH.unlink()

            rows = []
            append_detail(f"Found {{len(SCHEMATICS)}} schematics")

            for index, schematic in enumerate(SCHEMATICS, 1):
                append_detail(f"[{{index}}/{{len(SCHEMATICS)}}] RUN {{schematic.name}}")
                row = run_schematic(schematic)
                rows.append(row)
                write_summary(rows)
                append_detail(
                    f"[{{index}}/{{len(SCHEMATICS)}}] {{row['status']}} "
                    f"elapsed={{row['elapsed_s']}}s run_status={{row['run_status']}} "
                    f"data_groups={{row['data_groups']}} error={{row['error']}}"
                )

            counts = {{}}
            for row in rows:
                counts[row["status"]] = counts.get(row["status"], 0) + 1
            append_detail("DONE " + " ".join(f"{{key}}={{value}}" for key, value in sorted(counts.items())))


        main()
        """
    ).strip() + "\n"


def run_sxcommand(sxcommand: Path, script_path: Path) -> subprocess.CompletedProcess[str]:
    script_for_simetrix = str(script_path).replace("\\", "/")
    command = f"Echo pyfile={{PythonExecFile('{script_for_simetrix}')}}"
    return subprocess.run(
        [str(sxcommand), command],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


def start_simetrix(simetrix_exe: Path, wait_s: float) -> None:
    subprocess.Popen([str(simetrix_exe)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(wait_s)


def wait_for_done(summary_path: Path, detail_path: Path, expected_rows: int, timeout_s: float) -> str:
    deadline = time.time() + timeout_s
    last_detail = ""

    while time.time() < deadline:
        if detail_path.exists():
            last_detail = detail_path.read_text(encoding="utf-8", errors="replace")
            if "\nDONE " in last_detail or last_detail.startswith("DONE "):
                return last_detail

        if summary_path.exists():
            with summary_path.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            if len(rows) >= expected_rows:
                return last_detail

        time.sleep(1.0)

    raise TimeoutError(f"Timed out waiting for SIMPLIS run after {timeout_s:g}s")


def remove_stale_output(summary_path: Path, detail_path: Path) -> None:
    for path in (summary_path, detail_path):
        try:
            path.unlink()
        except FileNotFoundError:
            pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SIMPLIS .sxsch models through SIMetrix.")
    parser.add_argument("target", help="A .sxsch file or a directory containing .sxsch files")
    parser.add_argument("--summary", help="Summary CSV path")
    parser.add_argument("--recursive", action="store_true", help="Run .sxsch files recursively under a directory")
    parser.add_argument("--timeout", type=float, default=1800.0, help="Seconds to wait for completion")
    parser.add_argument("--sxcommand", help="Path to SxCommand.exe")
    parser.add_argument("--simetrix", help="Path to SIMetrix.exe")
    parser.add_argument("--startup-wait", type=float, default=8.0, help="Seconds to wait after starting SIMetrix")
    parser.add_argument("--no-start", action="store_true", help="Do not start SIMetrix if SxCommand cannot connect")
    args = parser.parse_args()

    target = Path(args.target).expanduser()
    schematics = collect_schematics(target, args.recursive)
    summary_path = Path(args.summary).expanduser().resolve() if args.summary else default_summary_path(target)
    detail_path = detail_path_for(summary_path)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    remove_stale_output(summary_path, detail_path)

    sxcommand = find_executable(args.sxcommand, "SXCOMMAND_EXE", "SxCommand.exe")
    simetrix_exe = None if args.no_start else find_executable(args.simetrix, "SIMETRIX_EXE", "SIMetrix.exe")

    with tempfile.NamedTemporaryFile("w", suffix="_run_simplis.py", delete=False, encoding="utf-8") as handle:
        script_path = Path(handle.name)
        handle.write(embedded_script_text(schematics, summary_path, detail_path))

    try:
        result = run_sxcommand(sxcommand, script_path)
        if result.returncode != 0 and "Cannot connect to SIMetrix process" in result.stdout and simetrix_exe:
            start_simetrix(simetrix_exe, args.startup_wait)
            result = run_sxcommand(sxcommand, script_path)

        if result.returncode != 0:
            sys.stderr.write(result.stdout)
            return result.returncode

        if args.timeout > 0:
            wait_for_done(summary_path, detail_path, len(schematics), args.timeout)

        print(f"summary={summary_path}")
        print(f"details={detail_path}")
        return 0
    finally:
        try:
            script_path.unlink()
        except (FileNotFoundError, PermissionError):
            pass


if __name__ == "__main__":
    raise SystemExit(main())
