from __future__ import annotations

import argparse
import subprocess
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
SIMPLIS_DIR = REPO / "library" / "simplis"
TOOLS_DIR = REPO / "catalog" / "tools"
SIMETRIX_EXE = Path(r"C:\Program Files\SIMetrix940\bin64\SIMetrix.exe")


def quote_script_path(path: Path) -> str:
    return '"' + str(path).replace('"', '""') + '"'


def build_export_script(width: int, height: int, schematics: list[Path]) -> Path:
    script_path = TOOLS_DIR / "_export_simplis_gui_schematics.sxscr"
    lines: list[str] = []
    for schematic in schematics:
        output = schematic.with_suffix(".png")
        lines.extend(
            [
                f"OpenSchem /readonly {quote_script_path(schematic)}",
                f"CopyClipSchem /file {quote_script_path(output)} /format png /vp {width} {height}",
                "CloseSchem",
            ]
        )
    lines.append("Quit")
    script_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return script_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Export SIMPLIS schematics to GUI-rendered PNG images.")
    parser.add_argument("--width", type=int, default=2400)
    parser.add_argument("--height", type=int, default=1600)
    parser.add_argument("--keep-script", action="store_true")
    args = parser.parse_args()

    if not SIMETRIX_EXE.exists():
        raise FileNotFoundError(f"SIMetrix executable not found: {SIMETRIX_EXE}")

    schematics = sorted(SIMPLIS_DIR.glob("*.sxsch"))
    if not schematics:
        raise RuntimeError(f"No SIMPLIS schematics found under {SIMPLIS_DIR}")

    script_path = build_export_script(args.width, args.height, schematics)
    completed = subprocess.run(
        [str(SIMETRIX_EXE), "/s", str(script_path)],
        cwd=str(REPO),
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"SIMetrix export script failed with exit code {completed.returncode}")

    missing = [schematic.with_suffix(".png") for schematic in schematics if not schematic.with_suffix(".png").exists()]
    if missing:
        joined = "\n".join(str(path) for path in missing)
        raise RuntimeError(f"SIMetrix did not create expected PNG files:\n{joined}")

    if not args.keep_script:
        script_path.unlink(missing_ok=True)

    print(f"Exported {len(schematics)} SIMPLIS schematic PNG files.")


if __name__ == "__main__":
    main()
