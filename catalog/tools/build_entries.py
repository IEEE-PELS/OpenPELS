from __future__ import annotations

import json
import re
import shutil
import stat
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
LIBRARY = REPO / "library"
CATALOG = REPO / "catalog"
ENTRIES = CATALOG / "entries"
INDEX = CATALOG / "index.json"

SKIP_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini", "__pycache__", "-p"}
SKIP_SUFFIXES = {".lck", ".pyc"}
RESULT_SUFFIXES = {".csv", ".raw", ".log", ".lst", ".trace"}
IMAGE_SUFFIXES = {".png", ".emf", ".wmf"}
DOC_SUFFIXES = {".pdf"}
NGSPICE_AUX_DIRS = {"assets", "decks", "docs", "netlists", "plots", "results", "scripts"}

BUILTIN_LTSPICE_SYMBOLS = {
    "bi",
    "bv",
    "cap",
    "cell",
    "current",
    "diode",
    "fra",
    "fraprobe",
    "ind",
    "nmos",
    "pmos",
    "res",
    "schottky",
    "voltage",
}


def rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def entry_rel(path: Path, entry_dir: Path) -> str:
    return path.relative_to(entry_dir).as_posix()


def slugify(text: str) -> str:
    text = text.replace("+", " plus ")
    text = text.replace("&", " and ")
    text = text.replace("@", " at ")
    text = re.sub(r"[^A-Za-z0-9]+", "_", text.lower())
    text = re.sub(r"_+", "_", text).strip("_")
    return text


def title_from_name(path: Path) -> str:
    return path.stem.replace("_", " ").replace("-", " ").strip()


def ensure_clean_entries_dir() -> None:
    ENTRIES.mkdir(parents=True, exist_ok=True)
    existing = [p for p in ENTRIES.iterdir() if p.name != ".gitkeep"]
    if existing:
        generated = all((p / ".generated_by_openpels_builder").exists() for p in existing if p.is_dir())
        if not generated or any(not p.is_dir() for p in existing):
            names = ", ".join(p.name for p in existing[:10])
            raise RuntimeError(
                "catalog/entries contains non-generated content. "
                f"Refusing to clean it automatically: {names}"
            )
        for p in existing:
            shutil.rmtree(p, onexc=make_writable_and_retry)
    gitkeep = ENTRIES / ".gitkeep"
    if gitkeep.exists():
        gitkeep.unlink()


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    dst.chmod(dst.stat().st_mode | stat.S_IWRITE)


def make_writable_and_retry(function, path: str, _exc_info) -> None:
    target = Path(path)
    target.chmod(target.stat().st_mode | stat.S_IWRITE)
    function(path)


def mark_generated(entry_dir: Path) -> None:
    entry_dir.mkdir(parents=True, exist_ok=True)
    (entry_dir / ".generated_by_openpels_builder").touch()


def copy_tree_filtered(src: Path, dst: Path) -> list[Path]:
    copied: list[Path] = []
    for path in src.rglob("*"):
        if any(part in SKIP_NAMES for part in path.parts):
            continue
        if path.is_dir():
            continue
        if path.suffix in SKIP_SUFFIXES:
            continue
        target = dst / path.relative_to(src)
        copy_file(path, target)
        copied.append(target)
    return copied


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def yaml_scalar(value: str | int) -> str:
    if isinstance(value, int):
        return str(value)
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def yaml_list(items: list[str], indent: str = "  ") -> str:
    if not items:
        return "[]"
    return "\n" + "\n".join(f"{indent}- {yaml_scalar(item)}" for item in items)


def write_manifest(
    entry_dir: Path,
    *,
    entry_id: str,
    title: str,
    simulator: str,
    source_path: Path,
    main_file: Path,
    description: Path,
    schematic: Path | None,
    run_script: Path,
    results: list[dict[str, str]],
    keywords: list[str],
    status: str = "needs_verification",
    notes: str = "",
) -> dict[str, str]:
    (entry_dir / "results").mkdir(parents=True, exist_ok=True)
    lines = [
        "schema_version: 1",
        f"id: {yaml_scalar(entry_id)}",
        f"title: {yaml_scalar(title)}",
        f"simulator: {yaml_scalar(simulator)}",
        "source:",
        f"  family: {yaml_scalar(simulator)}",
        f"  path: {yaml_scalar(rel(source_path))}",
        "classification:",
        f"  topology: {yaml_list([])}",
        f"  application: {yaml_list([])}",
        f"  keywords: {yaml_list(keywords, '    ')}",
        "files:",
        f"  description: {yaml_scalar(entry_rel(description, entry_dir))}",
    ]
    if schematic:
        lines.append(f"  schematic: {yaml_scalar(entry_rel(schematic, entry_dir))}")
    lines.extend(
        [
            f"  main_simulation_file: {yaml_scalar(entry_rel(main_file, entry_dir))}",
            f"  source_dir: {yaml_scalar('source')}",
            f"  run_script: {yaml_scalar(entry_rel(run_script, entry_dir))}",
            f"  results_dir: {yaml_scalar('results')}",
        ]
    )
    if results:
        lines.append("results:")
        for item in results:
            lines.extend(
                [
                    f"  - path: {yaml_scalar(item['path'])}",
                    f"    kind: {yaml_scalar(item['kind'])}",
                    f"    description: {yaml_scalar(item['description'])}",
                ]
            )
    else:
        lines.append("results: []")
    lines.extend([f"status: {yaml_scalar(status)}", f"notes: {yaml_scalar(notes)}"])
    write_text(entry_dir / "manifest.yaml", "\n".join(lines) + "\n")
    return {
        "id": entry_id,
        "title": title,
        "simulator": simulator,
        "manifest": entry_rel(entry_dir / "manifest.yaml", CATALOG),
        "status": status,
    }


def extract_ltspice_comments(asc: Path) -> list[str]:
    comments: list[str] = []
    for line in asc.read_text(errors="ignore").splitlines():
        match = re.match(r"TEXT\s+.*?;(.+)$", line)
        if match:
            value = match.group(1).strip()
            if value and not value.startswith("."):
                comments.append(value)
    return comments[:8]


def ltspice_symbols_in_asc(asc: Path) -> set[str]:
    symbols: set[str] = set()
    for line in asc.read_text(errors="ignore").splitlines():
        match = re.match(r"SYMBOL\s+(\S+)", line)
        if match:
            symbol = Path(match.group(1)).name
            if symbol not in BUILTIN_LTSPICE_SYMBOLS:
                symbols.add(symbol)
    return symbols


def collect_ltspice_deps(top_asc: Path) -> list[Path]:
    power = LIBRARY / "ltspice" / "sym" / "PowerSim"
    deps: set[Path] = set()
    queue = list(ltspice_symbols_in_asc(top_asc))
    seen: set[str] = set()
    while queue:
        symbol = queue.pop(0)
        if symbol in seen:
            continue
        seen.add(symbol)
        for suffix in [".asy", ".asc"]:
            candidate = power / f"{symbol}{suffix}"
            if candidate.exists():
                deps.add(candidate)
        sub_asc = power / f"{symbol}.asc"
        if sub_asc.exists():
            queue.extend(sorted(ltspice_symbols_in_asc(sub_asc) - seen))
    return sorted(deps)


def source_model_schematic(source_model: Path) -> Path | None:
    suffix = source_model.suffix.lower()
    if suffix == ".asc":
        image = source_model.with_suffix(".png")
        if image.exists():
            return image
        images = sorted(source_model.parent.glob("*.png"))
        return images[0] if images else None
    if suffix == ".plecs":
        image = source_model.parent / "schematic.png"
        if image.exists():
            return image
        images = sorted(source_model.parent.glob("*.png"))
        return images[0] if images else None
    if suffix == ".sxsch":
        image = source_model.with_suffix(".png")
        if image.exists():
            return image
        return find_simplis_schematic_image(source_model.stem)
    return None


def ngspice_reference_model(model_dir: Path) -> Path | None:
    readme = model_dir / "README.md"
    if not readme.exists():
        return None
    text = readme.read_text(errors="ignore")
    for raw in re.findall(r"`([^`]+?\.(?:asc|plecs|sxsch))`", text, flags=re.IGNORECASE):
        candidate = (model_dir / raw).resolve()
        try:
            candidate.relative_to(REPO)
        except ValueError:
            continue
        if candidate.exists():
            return candidate
    return None


def ngspice_reference_schematic(model_dir: Path) -> Path | None:
    source_model = ngspice_reference_model(model_dir)
    if source_model is None:
        return None
    return source_model_schematic(source_model)


def build_ltspice_entries() -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for asc in sorted((LIBRARY / "ltspice" / "example").rglob("*.asc")):
        model_dir = asc.parent
        entry_id = f"ltspice_{slugify(asc.stem)}"
        entry_dir = ENTRIES / entry_id
        mark_generated(entry_dir)
        source_dir = entry_dir / "source"
        results_dir = entry_dir / "results"
        docs_dir = entry_dir / "docs"
        assets_dir = entry_dir / "assets"

        main_file = source_dir / asc.name
        for path in model_dir.iterdir():
            if path.name in SKIP_NAMES or path.suffix in SKIP_SUFFIXES or path.is_dir():
                continue
            if path.suffix.lower() in RESULT_SUFFIXES:
                copy_file(path, results_dir / path.name)
            elif path.suffix.lower() == ".png":
                copy_file(path, entry_dir / "schematic.png")
            elif path.suffix.lower() in IMAGE_SUFFIXES:
                copy_file(path, assets_dir / path.name)
            else:
                copy_file(path, source_dir / path.name)

        if (model_dir / "results").exists():
            copy_tree_filtered(model_dir / "results", results_dir)

        for dep in collect_ltspice_deps(asc):
            copy_file(dep, source_dir / dep.name)

        comments = extract_ltspice_comments(asc)
        description = entry_dir / "description.md"
        body = [
            f"# {asc.stem}",
            "",
            f"- Simulator: LTspice",
            f"- Source model: `{rel(asc)}`",
            "",
            "## Description",
            "",
        ]
        if comments:
            body.extend(f"- {comment}" for comment in comments)
        else:
            body.append("LTspice example model copied from the OpenPELS LTspice source collection.")
        body.extend(
            [
                "",
                "## Self-Contained Files",
                "",
                "The `source/` folder contains the schematic/netlist files from the model directory plus the referenced PowerSim symbol and subcircuit files required by this schematic. Referenced PowerSim files are placed beside the main LTspice schematic so the bare symbol names resolve locally.",
            ]
        )
        write_text(description, "\n".join(body) + "\n")

        run_script = entry_dir / "run" / "run.ps1"
        write_text(
            run_script,
            "\n".join(
                [
                    "$ErrorActionPreference = 'Stop'",
                    "# Requires LTspice on PATH or edit $ltspiceExe below.",
                    "$ltspiceExe = 'XVIIx64.exe'",
                    "$sourceDir = Resolve-Path (Join-Path $PSScriptRoot '..\\source')",
                    "$resultsDir = Resolve-Path (Join-Path $PSScriptRoot '..\\results')",
                    "$previousLocation = Get-Location",
                    "$exitCode = 0",
                    "Set-Location $sourceDir",
                    "try {",
                    f"    & $ltspiceExe -b '.\\{asc.name}'",
                    "    $exitCode = $LASTEXITCODE",
                    "} finally {",
                    "    Get-ChildItem -Path $sourceDir -File | Where-Object { $_.Extension -in @('.raw', '.log') } | Move-Item -Destination $resultsDir -Force",
                    "    Set-Location $previousLocation",
                    "}",
                    "if ($exitCode -ne 0) { exit $exitCode }",
                ]
            )
            + "\n",
        )

        result_items = [
            {
                "path": entry_rel(p, entry_dir),
                "kind": "raw" if p.suffix.lower() == ".raw" else "log" if p.suffix.lower() == ".log" else "other",
                "description": "Copied LTspice output artifact",
            }
            for p in sorted(results_dir.rglob("*"))
            if p.is_file()
        ]
        entries.append(
            write_manifest(
                entry_dir,
                entry_id=entry_id,
                title=asc.stem,
                simulator="ltspice",
                source_path=asc,
                main_file=main_file,
                description=description,
                schematic=(entry_dir / "schematic.png") if (entry_dir / "schematic.png").exists() else None,
                run_script=run_script,
                results=result_items,
                keywords=["ltspice"],
                notes="Copied from library/ltspice/example with model-local files and referenced PowerSim dependencies.",
            )
        )
    return entries


def build_ngspice_entries() -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    ngspice_root = LIBRARY / "ngspice"
    catalog_cirs = [
        cir
        for cir in sorted(ngspice_root.rglob("*.cir"))
        if not any(part in NGSPICE_AUX_DIRS for part in cir.relative_to(ngspice_root).parts[:-1])
    ]
    cir_count_by_dir: dict[Path, int] = {}
    for cir in catalog_cirs:
        cir_count_by_dir[cir.parent] = cir_count_by_dir.get(cir.parent, 0) + 1

    for cir in catalog_cirs:
        model_dir = cir.parent
        if cir_count_by_dir[model_dir] == 1:
            entry_id = f"ngspice_{slugify(model_dir.name)}"
            title = model_dir.name
        else:
            entry_id = f"ngspice_{slugify(model_dir.name)}_{slugify(cir.stem)}"
            title = f"{model_dir.name}: {cir.stem}"
        entry_dir = ENTRIES / entry_id
        mark_generated(entry_dir)
        source_dir = entry_dir / "source"
        results_dir = entry_dir / "results"
        docs_dir = entry_dir / "docs"
        assets_dir = entry_dir / "assets"
        fallback_schematic: Path | None = None

        main_file = source_dir / cir.name
        for path in model_dir.iterdir():
            if path.name in SKIP_NAMES or path.suffix in SKIP_SUFFIXES:
                continue
            if path.is_dir():
                if path.name == "results":
                    copy_tree_filtered(path, results_dir)
                continue
            suffix = path.suffix.lower()
            if suffix == ".cir":
                copy_file(path, source_dir / path.name)
            elif path.name == "README.md":
                copy_file(path, entry_dir / "description.md")
            elif path.name == "source_schematic.png":
                fallback_schematic = path
            elif path.name.startswith("source_schematic_original"):
                copy_file(path, assets_dir / path.name)
            elif suffix in DOC_SUFFIXES:
                copy_file(path, docs_dir / path.name)
            elif suffix in RESULT_SUFFIXES:
                copy_file(path, results_dir / path.name)
            else:
                copy_file(path, source_dir / path.name)

        description = entry_dir / "description.md"
        if not description.exists():
            write_text(
                description,
                f"# {model_dir.name}\n\nngspice model copied from `{rel(model_dir)}`.\n",
            )

        source_model = ngspice_reference_model(model_dir)
        schematic = source_model_schematic(source_model) if source_model else None
        if schematic:
            copy_file(schematic, entry_dir / "schematic.png")
        elif (
            source_model
            and source_model.suffix.lower() == ".plecs"
            and source_model.parent.name == "frequency_response_of_passive_circuit"
        ):
            render_frequency_response_schematic(entry_dir / "schematic.png")
        elif fallback_schematic:
            copy_file(fallback_schematic, entry_dir / "schematic.png")

        run_script = entry_dir / "run" / "run.ps1"
        write_text(
            run_script,
            "\n".join(
                [
                    "$ErrorActionPreference = 'Stop'",
                    "New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '..\\results') | Out-Null",
                    f"& ngspice -b (Join-Path $PSScriptRoot '..\\source\\{cir.name}')",
                ]
            )
            + "\n",
        )
        result_items = [
            {
                "path": entry_rel(p, entry_dir),
                "kind": "waveform" if p.suffix.lower() == ".csv" else "log" if p.suffix.lower() == ".log" else "other",
                "description": "Copied ngspice result artifact",
            }
            for p in sorted(results_dir.rglob("*"))
            if p.is_file()
        ]
        entries.append(
            write_manifest(
                entry_dir,
                entry_id=entry_id,
                title=title,
                simulator="ngspice",
                source_path=cir,
                main_file=main_file,
                description=description,
                schematic=(entry_dir / "schematic.png") if (entry_dir / "schematic.png").exists() else None,
                run_script=run_script,
                results=result_items,
                keywords=["ngspice"],
                notes="Copied from one ngspice model directory. Schematic image is copied from the referenced LTspice, PLECS, or SIMPLIS source model when available. The .cir file is self-contained unless noted in the original README.",
            )
        )
    return entries


def render_frequency_response_schematic(dst: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    dst.parent.mkdir(parents=True, exist_ok=True)
    scale = 1.75
    offset_x = 70
    offset_y = 55

    def p(x: float, y: float) -> tuple[int, int]:
        return int(x * scale + offset_x), int(y * scale + offset_y)

    image = Image.new("RGB", (910, 520), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
        small = ImageFont.truetype("arial.ttf", 14)
        title = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
        small = font
        title = font

    wire = "#1f2937"
    component = "#111827"
    signal = "#2563eb"

    draw.text(p(115, 5), "Frequency response of passive circuit", fill=component, font=title)

    def line(points: list[tuple[float, float]], fill: str = wire, width: int = 4) -> None:
        draw.line([p(x, y) for x, y in points], fill=fill, width=width, joint="curve")

    line([(130, 60), (165, 60)])
    zigzag = [(165, 60), (173, 48), (185, 72), (197, 48), (209, 72), (221, 48), (233, 72), (245, 60)]
    line(zigzag)
    line([(245, 60), (285, 60), (350, 60)])
    draw.text(p(188, 36), "R1", fill=component, font=small)
    draw.text(p(196, 75), "R", fill=component, font=small)

    line([(130, 60), (130, 84)])
    cx, cy = p(130, 110)
    radius = int(24 * scale)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=component, width=4)
    draw.text(p(122, 93), "+", fill=component, font=font)
    draw.text(p(125, 114), "-", fill=component, font=font)
    draw.text(p(108, 101), "V", fill=component, font=small)
    line([(130, 136), (130, 165), (285, 165), (350, 165)])

    line([(285, 60), (285, 92)])
    draw.line([p(265, 100), p(305, 100)], fill=component, width=4)
    draw.line([p(265, 120), p(305, 120)], fill=component, width=4)
    line([(285, 120), (285, 165)])
    draw.text(p(295, 100), "C1", fill=component, font=small)
    draw.text(p(295, 122), "C", fill=component, font=small)

    vmx, vmy = p(350, 110)
    vr = int(22 * scale)
    draw.ellipse((vmx - vr, vmy - vr, vmx + vr, vmy + vr), outline=component, width=4)
    draw.text(p(341, 101), "V", fill=component, font=font)
    draw.text(p(330, 135), "Vm1", fill=component, font=small)
    line([(350, 60), (350, 88)])
    line([(350, 132), (350, 165)])

    box1 = [p(20, 92), p(92, 128)]
    draw.rounded_rectangle((box1[0][0], box1[0][1], box1[1][0], box1[1][1]), radius=4, outline=signal, width=3)
    draw.text(p(23, 102), "Perturb", fill=signal, font=small)
    line([(92, 110), (106, 110)], fill=signal, width=3)

    box2 = [p(395, 92), p(470, 128)]
    draw.rounded_rectangle((box2[0][0], box2[0][1], box2[1][0], box2[1][1]), radius=4, outline=signal, width=3)
    draw.text(p(399, 102), "Response", fill=signal, font=small)
    line([(372, 110), (395, 110)], fill=signal, width=3)

    draw.text(
        p(70, 220),
        "RC network with small-signal perturbation and response measurement",
        fill="#374151",
        font=font,
    )
    draw.text(p(70, 245), "Generated from the PLECS schematic topology.", fill="#6b7280", font=small)
    image.save(dst)


def build_plecs_entries() -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for plecs_file in sorted((LIBRARY / "plecs").glob("*/*.plecs")):
        model_dir = plecs_file.parent
        entry_id = f"plecs_{slugify(model_dir.name)}"
        entry_dir = ENTRIES / entry_id
        mark_generated(entry_dir)
        source_dir = entry_dir / "source"
        results_dir = entry_dir / "results"
        docs_dir = entry_dir / "docs"

        main_file = source_dir / plecs_file.name
        for path in model_dir.iterdir():
            if path.name in SKIP_NAMES or path.suffix in SKIP_SUFFIXES:
                continue
            if path.is_dir():
                if path.name == "results":
                    copy_tree_filtered(path, results_dir)
                else:
                    copy_tree_filtered(path, source_dir / path.name)
                continue
            suffix = path.suffix.lower()
            if path.name == "schematic.png":
                copy_file(path, entry_dir / "schematic.png")
            elif suffix in DOC_SUFFIXES:
                copy_file(path, docs_dir / path.name)
            elif suffix in RESULT_SUFFIXES and suffix != ".csv":
                copy_file(path, results_dir / path.name)
            else:
                copy_file(path, source_dir / path.name)

        if not (entry_dir / "schematic.png").exists() and model_dir.name == "frequency_response_of_passive_circuit":
            render_frequency_response_schematic(entry_dir / "schematic.png")

        title = model_dir.name.replace("_", " ")
        description = entry_dir / "description.md"
        pdfs = sorted(docs_dir.glob("*.pdf"))
        body = [
            f"# {title}",
            "",
            "- Simulator: PLECS",
            f"- Source model: `{rel(plecs_file)}`",
            "",
            "## Description",
            "",
            "PLECS example model copied from the OpenPELS PLECS source collection.",
        ]
        if pdfs:
            body.append(f"The original explanation PDF is included at `{entry_rel(pdfs[0], entry_dir)}`.")
        body.extend(
            [
                "",
                "## Self-Contained Files",
                "",
                "The `source/` folder contains the `.plecs` model and any companion folders, scripts, XML device files, or model data files found beside the source model.",
            ]
        )
        write_text(description, "\n".join(body) + "\n")

        run_script = entry_dir / "run" / "run.ps1"
        write_text(
            run_script,
            "\n".join(
                [
                    "$ErrorActionPreference = 'Stop'",
                    "# Requires PLECS Standalone XML-RPC server on localhost:1080.",
                    f"$model = (Resolve-Path (Join-Path $PSScriptRoot '..\\source\\{plecs_file.name}')).Path",
                    "$env:OPENPELS_PLECS_MODEL = $model",
                    (
                        'python -c "import os, pathlib, xmlrpc.client; '
                        "model = pathlib.Path(os.environ['OPENPELS_PLECS_MODEL']); "
                        "server = xmlrpc.client.ServerProxy('http://localhost:1080/RPC2', allow_none=True); "
                        "server.plecs.load(str(model).replace('\\\\\\\\', '/')); "
                        "print('Loaded', model)\""
                    ),
                ]
            )
            + "\n",
        )
        result_items = [
            {
                "path": entry_rel(p, entry_dir),
                "kind": "waveform" if p.suffix.lower() == ".csv" else "raw" if p.suffix.lower() in {".mat", ".trace"} else "other",
                "description": "Copied PLECS result artifact",
            }
            for p in sorted(results_dir.rglob("*"))
            if p.is_file()
        ]
        entries.append(
            write_manifest(
                entry_dir,
                entry_id=entry_id,
                title=title,
                simulator="plecs",
                source_path=plecs_file,
                main_file=main_file,
                description=description,
                schematic=(entry_dir / "schematic.png") if (entry_dir / "schematic.png").exists() else None,
                run_script=run_script,
                results=result_items,
                keywords=["plecs"],
                notes="Copied from one PLECS model directory with companion files. Simulation has not been re-run from the catalog entry.",
            )
        )
    return entries


def simplis_data_files(name: str) -> list[Path]:
    data = LIBRARY / "simplis" / "SIMPLIS_Data"
    if not data.exists():
        return []
    files: list[Path] = []
    prefixes = [name, name.replace(" - full", "")]
    for path in data.iterdir():
        if not path.is_file():
            continue
        if any(path.name == f"{prefix}.net" or path.name.startswith(f"{prefix}_0.deck") for prefix in prefixes):
            files.append(path)
    return sorted(files)


def simplis_components(sxsch: Path) -> list[Path]:
    text = sxsch.read_text(errors="ignore")
    component_paths = sorted(set(re.findall(r'path="([^"]+?\.sxcmp)"', text)))
    files: list[Path] = []
    for raw in component_paths:
        candidate = LIBRARY / "simplis" / raw.replace("\\", "/")
        if candidate.exists():
            files.append(candidate)
    return files


def find_simplis_schematic_image(name: str) -> Path | None:
    target_tokens = set(slugify(name).split("_"))
    best: tuple[int, Path] | None = None
    for folder in (LIBRARY / "ngspice").rglob("simplis_*"):
        if not folder.is_dir():
            continue
        image = folder / "source_schematic.png"
        if not image.exists():
            continue
        tokens = set(slugify(folder.name.removeprefix("simplis_")).split("_"))
        score = len(target_tokens & tokens)
        if best is None or score > best[0]:
            best = (score, image)
    return best[1] if best and best[0] >= 2 else None


def build_simplis_entries() -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for sxsch in sorted((LIBRARY / "simplis").glob("*.sxsch")):
        name = sxsch.stem
        entry_id = f"simplis_{slugify(name)}"
        entry_dir = ENTRIES / entry_id
        mark_generated(entry_dir)
        source_dir = entry_dir / "source"
        results_dir = entry_dir / "results"

        main_file = source_dir / sxsch.name
        copy_file(sxsch, main_file)

        desc_src = sxsch.with_suffix(".md")
        description = entry_dir / "description.md"
        if desc_src.exists():
            copy_file(desc_src, description)
        else:
            write_text(description, f"# {name}\n\nSIMPLIS model copied from `{rel(sxsch)}`.\n")

        image = sxsch.with_suffix(".png")
        if not image.exists():
            image = find_simplis_schematic_image(name)
        if image:
            copy_file(image, entry_dir / "schematic.png")

        for component in simplis_components(sxsch):
            copy_file(component, source_dir / component.relative_to(LIBRARY / "simplis"))

        for data_file in simplis_data_files(name):
            copy_file(data_file, source_dir / "SIMPLIS_Data" / data_file.name)

        config = sxsch.with_name(f"{name}_mc.sxscf")
        if config.exists():
            copy_file(config, source_dir / config.name)

        run_script = entry_dir / "run" / "run.ps1"
        write_text(
            run_script,
            "\n".join(
                [
                    "$ErrorActionPreference = 'Stop'",
                    "# Open this model in SIMetrix/SIMPLIS and run the configured analysis.",
                    f"$model = Resolve-Path (Join-Path $PSScriptRoot '..\\source\\{sxsch.name}')",
                    "Write-Output $model",
                ]
            )
            + "\n",
        )
        result_items = [
            {
                "path": entry_rel(p, entry_dir),
                "kind": "other",
                "description": "Copied SIMPLIS generated simulation artifact",
            }
            for p in sorted(results_dir.rglob("*"))
            if p.is_file()
        ]
        entries.append(
            write_manifest(
                entry_dir,
                entry_id=entry_id,
                title=name,
                simulator="simplis",
                source_path=sxsch,
                main_file=main_file,
                description=description,
                schematic=(entry_dir / "schematic.png") if (entry_dir / "schematic.png").exists() else None,
                run_script=run_script,
                results=result_items,
                keywords=["simplis"],
                notes="Copied top-level SIMPLIS schematic, referenced child components, and matching SIMPLIS_Data artifacts. Lock files are intentionally excluded.",
            )
        )
    return entries


def main() -> None:
    ensure_clean_entries_dir()
    all_entries: list[dict[str, str]] = []
    all_entries.extend(build_ltspice_entries())
    all_entries.extend(build_ngspice_entries())
    all_entries.extend(build_plecs_entries())
    all_entries.extend(build_simplis_entries())
    all_entries.sort(key=lambda item: item["id"])
    INDEX.write_text(
        json.dumps({"schema_version": 1, "entries": all_entries}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(all_entries)} catalog entries in {ENTRIES}")


if __name__ == "__main__":
    main()
