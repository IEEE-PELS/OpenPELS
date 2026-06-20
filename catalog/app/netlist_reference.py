from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


GUIDANCE_TYPES = {
    "ac_src",
    "battery",
    "cap",
    "curr_src",
    "diode",
    "inductor",
    "resistor",
    "swi_ideal",
    "swi_real",
    "volt_src",
    "xformer",
}

SPICE_PREFIX_BY_TYPE = {
    "resistor": "R",
    "cap": "C",
    "inductor": "L",
    "diode": "D",
    "volt_src": "V",
    "ac_src": "V",
    "battery": "V",
    "curr_src": "I",
    "swi_ideal": "S",
    "swi_real": "S",
    "xformer": "K",
    "misc": "X",
    "ground": "GND",
}

SPICE_TYPE_BY_PREFIX = {
    "R": "resistor",
    "C": "cap",
    "L": "inductor",
    "D": "diode",
    "V": "volt_src",
    "I": "curr_src",
    "S": "swi_ideal",
    "W": "swi_ideal",
    "M": "swi_real",
    "Q": "swi_real",
    "J": "swi_real",
    "K": "xformer",
    "X": "misc",
    "B": "misc",
    "E": "misc",
    "F": "misc",
    "G": "misc",
    "H": "misc",
    "A": "misc",
}

LTSPICE_SYMBOL_TYPES = {
    "res": "resistor",
    "resistor": "resistor",
    "cap": "cap",
    "capacitor": "cap",
    "ind": "inductor",
    "inductor": "inductor",
    "diode": "diode",
    "schottky": "diode",
    "voltage": "volt_src",
    "cell": "battery",
    "battery": "battery",
    "current": "curr_src",
    "nmos": "swi_real",
    "pmos": "swi_real",
    "igbt": "swi_real",
    "inmos": "swi_real",
    "ipmos": "swi_real",
    "sw": "swi_ideal",
    "switch": "swi_ideal",
    "xformer": "xformer",
    "transformer": "xformer",
}

PLECS_TYPE_KEYWORDS = (
    ("acvoltage", "ac_src"),
    ("sinusoidalvoltage", "ac_src"),
    ("dcvoltage", "volt_src"),
    ("voltagesource", "volt_src"),
    ("battery", "battery"),
    ("currentsource", "curr_src"),
    ("resistor", "resistor"),
    ("capacitor", "cap"),
    ("inductor", "inductor"),
    ("diode", "diode"),
    ("thyristor", "swi_real"),
    ("triac", "swi_real"),
    ("mosfet", "swi_real"),
    ("igbt", "swi_real"),
    ("transistor", "swi_real"),
    ("idealswitch", "swi_ideal"),
    ("switch", "swi_ideal"),
    ("transformer", "xformer"),
    ("ground", "ground"),
)

PLECS_VALUE_KEYS = {
    "resistor": ("R",),
    "cap": ("C",),
    "inductor": ("L",),
    "volt_src": ("V", "Amplitude"),
    "ac_src": ("V", "Amplitude"),
    "battery": ("V",),
    "curr_src": ("I",),
    "diode": ("Vf",),
    "swi_real": ("Ron",),
    "swi_ideal": ("Ron",),
}

PLECS_PASS_THROUGH_TYPES = {
    "ammeter",
    "currentmeter",
    "currentsensor",
}


def parse_manifest(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = {}
    section: str | None = None
    for line in _read_text(path).splitlines():
        if not line.strip():
            continue
        if not line.startswith(" "):
            section = None
            if line.endswith(":"):
                section = line[:-1]
                if section in {"files", "source"}:
                    data[section] = {}
                continue
            key, _, raw_value = line.partition(":")
            data[key] = _parse_yaml_scalar(raw_value)
            continue
        if section in {"files", "source"} and line.startswith("  "):
            key, _, raw_value = line.strip().partition(":")
            data[section][key] = _parse_yaml_scalar(raw_value)
    data.setdefault("files", {})
    data.setdefault("source", {})
    return data


def extract_entry_reference(entry_dir: Path, manifest: dict[str, Any] | None = None) -> dict[str, Any]:
    entry_dir = Path(entry_dir).resolve()
    manifest = manifest or parse_manifest(entry_dir / "manifest.yaml")
    files = manifest.get("files", {})
    main_rel = files.get("main_simulation_file")
    if not main_rel:
        raise ValueError("entry manifest does not define files.main_simulation_file")
    main_path = (entry_dir / str(main_rel)).resolve()
    if not main_path.is_file():
        raise FileNotFoundError(str(main_path))

    suffix = main_path.suffix.lower()
    if suffix == ".asc":
        return _extract_ltspice_reference(entry_dir, main_path)
    if suffix == ".plecs":
        return parse_plecs_file(main_path, entry_dir)
    if suffix in {".sxsch", ".sxcmp"}:
        net_path = _find_simplis_netlist(main_path)
        if net_path is None:
            return _empty_reference(entry_dir, main_path, "simplis_schematic")
        reference = parse_spice_file(net_path, entry_dir)
        reference["source_kind"] = "simplis_netlist"
        reference["source_path"] = _relative(net_path, entry_dir)
        reference["source_schematic_path"] = _relative(main_path, entry_dir)
        return reference
    if suffix in {".cir", ".sp", ".spi", ".net", ".deck"}:
        return parse_spice_file(main_path, entry_dir)
    return _empty_reference(entry_dir, main_path, f"unsupported:{suffix or 'none'}")


def parse_spice_file(path: Path, entry_dir: Path | None = None) -> dict[str, Any]:
    text = _read_text(path)
    elements = parse_spice_netlist(text)
    counts = _count_elements(elements)
    reference = {
        "source_kind": "spice_netlist",
        "source_path": _relative(path, entry_dir),
        "component_counts": counts,
        "simulation_component_counts": counts,
        "visual_component_counts": {},
        "elements": elements,
    }
    reference["netlist"] = format_reference_netlist(reference)
    return reference


def parse_spice_netlist(text: str) -> list[dict[str, Any]]:
    elements: list[dict[str, Any]] = []
    in_subckt = False
    for line in _logical_spice_lines(text):
        stripped = _strip_spice_comment(line)
        if not stripped:
            continue
        lower = stripped.lower()
        if lower.startswith(".subckt"):
            in_subckt = True
            continue
        if lower.startswith(".ends"):
            in_subckt = False
            continue
        if in_subckt or stripped.startswith("."):
            continue
        element = _parse_spice_element(stripped)
        if element is not None:
            elements.append(element)
    return elements


def parse_detected_netlist(text: str) -> dict[str, Any]:
    elements: list[dict[str, Any]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("*", ".")):
            continue
        comment_type = _detected_comment_type(stripped)
        element_text = stripped.split(";", 1)[0].strip()
        parsed = _parse_spice_element(element_text)
        if parsed is None and comment_type is None:
            continue
        if parsed is None:
            parts = element_text.split()
            ref = parts[0] if parts else f"X{len(elements) + 1}"
            parsed = {"ref": ref, "type": comment_type, "nodes": [], "value": ""}
        if comment_type is not None:
            parsed["type"] = comment_type
        elements.append(parsed)
    counts = _count_elements(elements)
    return {"component_counts": counts, "elements": elements}


def compare_detected_netlist_to_reference(reference: dict[str, Any], detected_netlist: str) -> dict[str, Any]:
    detected = parse_detected_netlist(detected_netlist)
    ref_counts = Counter(reference.get("component_counts", {}))
    det_counts = Counter(detected.get("component_counts", {}))
    keys = sorted(set(ref_counts) | set(det_counts))
    overlap = sum(min(ref_counts[key], det_counts[key]) for key in keys)
    ref_total = sum(ref_counts.values())
    det_total = sum(det_counts.values())
    union = sum(max(ref_counts[key], det_counts[key]) for key in keys)
    precision = overlap / det_total if det_total else (1.0 if ref_total == 0 else 0.0)
    recall = overlap / ref_total if ref_total else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if precision + recall else 0.0
    by_type = {
        key: {
            "reference": int(ref_counts[key]),
            "detected": int(det_counts[key]),
            "matched": int(min(ref_counts[key], det_counts[key])),
            "missing": int(max(ref_counts[key] - det_counts[key], 0)),
            "extra": int(max(det_counts[key] - ref_counts[key], 0)),
        }
        for key in keys
    }
    return {
        "reference_total": int(ref_total),
        "detected_total": int(det_total),
        "matched_total": int(overlap),
        "count_jaccard": overlap / union if union else 1.0,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "reference_counts": dict(sorted(ref_counts.items())),
        "detected_counts": dict(sorted(det_counts.items())),
        "by_type": by_type,
    }


def parse_ltspice_asc_file(path: Path) -> list[dict[str, Any]]:
    elements: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    counters: Counter[str] = Counter()
    for raw in _read_text(path).splitlines():
        line = raw.strip()
        if line.startswith("SYMBOL "):
            if current is not None:
                _finalize_ltspice_symbol(current, counters, elements)
            parts = line.split()
            symbol = parts[1] if len(parts) > 1 else ""
            orientation = parts[4] if len(parts) > 4 else ""
            current = {
                "symbol": symbol,
                "orientation": orientation,
                "attrs": {},
            }
            continue
        if current is not None and line.startswith("SYMATTR "):
            _, key, value = line.split(" ", 2)
            current["attrs"][key] = value
    if current is not None:
        _finalize_ltspice_symbol(current, counters, elements)
    return elements


def parse_plecs_file(path: Path, entry_dir: Path | None = None) -> dict[str, Any]:
    text = _read_text(path)
    components: dict[str, dict[str, Any]] = {}
    ignored_components: list[dict[str, Any]] = []
    type_counters: Counter[str] = Counter()

    for block in _iter_blocks(text, "Component"):
        raw_type = _block_value(block, "Type")
        name = _block_value(block, "Name") or f"component_{len(components) + 1}"
        ctype = classify_plecs_type(raw_type)
        params = _plecs_parameters(block)
        if ctype is None or ctype == "ground":
            ignored_components.append({"name": name, "source_type": raw_type, "type": ctype})
            continue
        type_counters[ctype] += 1
        ref = _source_ref_or_default(name, ctype, type_counters[ctype])
        components[name] = {
            "ref": ref,
            "source_name": name,
            "source_type": raw_type,
            "type": ctype,
            "nodes": [],
            "value": _value_from_params(ctype, params),
            "params": params,
        }

    terminal_nets: dict[tuple[str, int], str] = {}
    net_index = 0
    for block in _iter_blocks(text, "Connection"):
        if (_block_value(block, "Type") or "").lower() != "wire":
            continue
        endpoints = _plecs_connection_endpoints(block)
        if not endpoints:
            continue
        net_index += 1
        net = "0" if _connection_has_ground(endpoints, ignored_components) else f"N{net_index:03d}"
        for endpoint in endpoints:
            terminal_nets[endpoint] = net

    terminal_nets = _merge_plecs_pass_through_nets(terminal_nets, ignored_components)

    for component_name, component in components.items():
        nets_by_terminal = {
            terminal: net
            for (name, terminal), net in terminal_nets.items()
            if name == component_name
        }
        component["nodes"] = [
            net for _, net in sorted(nets_by_terminal.items(), key=lambda item: item[0])
        ]

    elements = list(components.values())
    counts = _count_elements(elements)
    reference = {
        "source_kind": "plecs_schematic",
        "source_path": _relative(path, entry_dir),
        "component_counts": counts,
        "visual_component_counts": counts,
        "simulation_component_counts": {},
        "ignored_components": ignored_components,
        "elements": elements,
    }
    reference["netlist"] = format_reference_netlist(reference)
    return reference


def classify_plecs_type(raw_type: str | None) -> str | None:
    normalized = re.sub(r"[^a-z0-9]+", "", (raw_type or "").lower())
    for needle, ctype in PLECS_TYPE_KEYWORDS:
        if needle in normalized:
            return ctype
    return None


def format_reference_netlist(reference: dict[str, Any]) -> str:
    elements = reference.get("elements", [])
    lines = [
        "* OpenPELS source reference netlist",
        f"* Source kind : {reference.get('source_kind', 'unknown')}",
        f"* Source path : {reference.get('source_path', '')}",
        f"* Components  : {len(elements)}",
        "",
    ]
    fallback_counts: Counter[str] = Counter()
    for element in elements:
        ctype = element.get("type", "misc")
        if ctype == "ground":
            continue
        prefix = SPICE_PREFIX_BY_TYPE.get(ctype, "X")
        ref = str(element.get("ref") or "")
        if not ref or not ref[0].upper().startswith(prefix[0]):
            fallback_counts[prefix] += 1
            ref = f"{prefix}{fallback_counts[prefix]}"
        nodes = " ".join(str(node) for node in element.get("nodes", []) if str(node))
        value = str(element.get("value", "") or "")
        source_name = element.get("source_name")
        comment = f" ; {ctype}"
        if source_name and source_name != ref:
            comment += f" source={source_name}"
        lines.append(f"{ref:<8s} {nodes or 'NC':<24s} {value:<12s}{comment}")
    lines.extend(["", ".end"])
    return "\n".join(lines)


def _extract_ltspice_reference(entry_dir: Path, asc_path: Path) -> dict[str, Any]:
    visual_elements = parse_ltspice_asc_file(asc_path)
    visual_counts = _count_elements(visual_elements)
    cir_path = asc_path.with_suffix(".cir")
    if not cir_path.is_file():
        reference = {
            "source_kind": "ltspice_asc",
            "source_path": _relative(asc_path, entry_dir),
            "component_counts": visual_counts,
            "visual_component_counts": visual_counts,
            "simulation_component_counts": {},
            "elements": visual_elements,
        }
        reference["netlist"] = format_reference_netlist(reference)
        return reference

    simulation = parse_spice_file(cir_path, entry_dir)
    reference = dict(simulation)
    reference.update(
        {
            "source_kind": "ltspice_asc_with_generated_netlist",
            "source_path": _relative(cir_path, entry_dir),
            "source_schematic_path": _relative(asc_path, entry_dir),
            "component_counts": visual_counts or simulation.get("component_counts", {}),
            "visual_component_counts": visual_counts,
            "simulation_component_counts": simulation.get("component_counts", {}),
        }
    )
    return reference


def _parse_spice_element(line: str) -> dict[str, Any] | None:
    if not line:
        return None
    parts = line.split()
    if not parts:
        return None
    ref = parts[0]
    if ref.startswith(("@", "&")):
        return None
    match = re.search(r"[A-Za-z]", ref)
    if not match:
        return None
    prefix = match.group(0).upper()
    ctype = SPICE_TYPE_BY_PREFIX.get(prefix)
    if ctype is None:
        return None
    nodes: list[str] = []
    value = ""
    model = ""
    args = parts[1:]
    if prefix in {"R", "C", "L", "D", "V", "I", "S", "W"}:
        nodes = args[:2]
        value = " ".join(args[2:])
    elif prefix in {"M", "Q", "J"}:
        node_count = 4 if prefix == "M" else 3
        nodes = args[:node_count]
        model = args[node_count] if len(args) > node_count else ""
        value = " ".join(args[node_count:])
    elif prefix == "X":
        stop = len(args)
        for idx, token in enumerate(args):
            if token.lower().startswith("params:"):
                stop = idx
                break
        if stop > 0:
            model = args[stop - 1]
            nodes = args[: stop - 1]
            value = " ".join(args[stop:])
            ctype = _classify_subckt_model(model)
    elif prefix == "K":
        nodes = args[:2]
        value = " ".join(args[2:])
    else:
        nodes = args[:2]
        value = " ".join(args[2:])
    if prefix == "V" and _looks_like_ac_source(value):
        ctype = "ac_src"
    return {
        "ref": ref,
        "type": ctype,
        "nodes": nodes,
        "value": value,
        "model": model,
    }


def _classify_subckt_model(model: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "", model.lower())
    if any(token in normalized for token in ("mos", "igbt", "transistor", "thyristor")):
        return "swi_real"
    if "switch" in normalized or normalized in {"sw"}:
        return "swi_ideal"
    if "diode" in normalized:
        return "diode"
    if "res" in normalized:
        return "resistor"
    if "cap" in normalized:
        return "cap"
    if "ind" in normalized:
        return "inductor"
    if "transformer" in normalized or "xformer" in normalized:
        return "xformer"
    return "misc"


def _looks_like_ac_source(value: str) -> bool:
    upper = value.upper()
    return " AC " in f" {upper} " or upper.startswith(("AC", "SIN", "SINE"))


def _logical_spice_lines(text: str) -> list[str]:
    lines: list[str] = []
    current = ""
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped:
            if current:
                lines.append(current)
                current = ""
            continue
        if stripped.startswith("+"):
            current = f"{current} {stripped[1:].strip()}".strip()
            continue
        if current:
            lines.append(current)
        current = stripped
    if current:
        lines.append(current)
    return lines


def _strip_spice_comment(line: str) -> str:
    stripped = line.strip()
    if stripped.startswith(("*", ";")):
        return ""
    return stripped.split(";", 1)[0].strip()


def _detected_comment_type(line: str) -> str | None:
    match = re.search(r";\s*([a-z][a-z0-9_]*)\s*\(", line)
    if match:
        return match.group(1)
    return None


def _finalize_ltspice_symbol(
    symbol: dict[str, Any], counters: Counter[str], elements: list[dict[str, Any]]
) -> None:
    raw_symbol = str(symbol.get("symbol", ""))
    symbol_name = raw_symbol.replace("\\", "/").rsplit("/", 1)[-1].lower()
    ctype = LTSPICE_SYMBOL_TYPES.get(symbol_name)
    if ctype is None:
        ctype = _classify_subckt_model(symbol_name)
    if ctype not in GUIDANCE_TYPES:
        return
    counters[ctype] += 1
    attrs = symbol.get("attrs", {})
    ref = attrs.get("InstName") or _source_ref_or_default("", ctype, counters[ctype])
    elements.append(
        {
            "ref": ref,
            "source_name": ref,
            "source_type": raw_symbol,
            "type": ctype,
            "nodes": [],
            "value": attrs.get("Value", ""),
            "orientation": symbol.get("orientation", ""),
        }
    )


def _iter_blocks(text: str, block_name: str) -> list[str]:
    blocks: list[str] = []
    lines = text.splitlines()
    index = 0
    needle = f"{block_name} {{"
    while index < len(lines):
        if lines[index].strip() != needle:
            index += 1
            continue
        depth = 0
        block_lines: list[str] = []
        while index < len(lines):
            line = lines[index]
            block_lines.append(line)
            depth += line.count("{") - line.count("}")
            index += 1
            if depth == 0:
                break
        blocks.append("\n".join(block_lines))
    return blocks


def _block_value(block: str, key: str) -> str | None:
    match = re.search(rf"^\s*{re.escape(key)}\s+(.+?)\s*$", block, re.MULTILINE)
    if not match:
        return None
    return _unquote(match.group(1).strip())


def _plecs_parameters(component_block: str) -> dict[str, str]:
    params: dict[str, str] = {}
    for block in _iter_blocks(component_block, "Parameter"):
        variable = _block_value(block, "Variable")
        value = _block_value(block, "Value")
        if variable:
            params[variable] = value or ""
    return params


def _plecs_connection_endpoints(block: str) -> list[tuple[str, int]]:
    endpoints: list[tuple[str, int]] = []
    pending_component: str | None = None
    pending_kind: str | None = None
    for line in block.splitlines():
        comp_match = re.match(r'\s*(Src|Dst)Component\s+"([^"]+)"', line)
        if comp_match:
            pending_kind = comp_match.group(1)
            pending_component = comp_match.group(2)
            continue
        if pending_component and pending_kind:
            term_match = re.match(rf"\s*{pending_kind}Terminal\s+([0-9]+)", line)
            if term_match:
                endpoints.append((pending_component, int(term_match.group(1))))
                pending_component = None
                pending_kind = None
    return endpoints


def _connection_has_ground(
    endpoints: list[tuple[str, int]], ignored_components: list[dict[str, Any]]
) -> bool:
    ground_names = {item["name"] for item in ignored_components if item.get("type") == "ground"}
    return any(component in ground_names for component, _ in endpoints)


def _merge_plecs_pass_through_nets(
    terminal_nets: dict[tuple[str, int], str],
    ignored_components: list[dict[str, Any]],
) -> dict[tuple[str, int], str]:
    parent: dict[str, str] = {}

    def find(net: str) -> str:
        parent.setdefault(net, net)
        if parent[net] != net:
            parent[net] = find(parent[net])
        return parent[net]

    def union(left: str, right: str) -> None:
        left_root = find(left)
        right_root = find(right)
        if left_root == right_root:
            return
        if left_root == "0" or right_root != "0" and left_root < right_root:
            parent[right_root] = left_root
        else:
            parent[left_root] = right_root

    pass_through_names = {
        item["name"]
        for item in ignored_components
        if _is_plecs_pass_through(item.get("source_type"))
    }
    for component_name in pass_through_names:
        nets = [
            net
            for (name, _terminal), net in terminal_nets.items()
            if name == component_name
        ]
        if len(nets) < 2:
            continue
        first = nets[0]
        for net in nets[1:]:
            union(first, net)

    return {endpoint: find(net) for endpoint, net in terminal_nets.items()}


def _is_plecs_pass_through(raw_type: str | None) -> bool:
    normalized = re.sub(r"[^a-z0-9]+", "", (raw_type or "").lower())
    return normalized in PLECS_PASS_THROUGH_TYPES


def _value_from_params(ctype: str, params: dict[str, str]) -> str:
    for key in PLECS_VALUE_KEYS.get(ctype, ()):
        if key in params and params[key] != "":
            return params[key]
    return ""


def _source_ref_or_default(source_name: str, ctype: str, count: int) -> str:
    prefix = SPICE_PREFIX_BY_TYPE.get(ctype, "X")
    if source_name and re.match(rf"^{re.escape(prefix[0])}[A-Za-z0-9_]*$", source_name, re.IGNORECASE):
        return source_name
    return f"{prefix}{count}"


def _find_simplis_netlist(main_path: Path) -> Path | None:
    source_dir = main_path.parent
    candidates = sorted(source_dir.glob("SIMPLIS_Data/*.net"))
    if not candidates:
        candidates = sorted(source_dir.glob("SIMPLIS_Data/*.deck"))
    return candidates[0] if candidates else None


def _count_elements(elements: list[dict[str, Any]]) -> dict[str, int]:
    counts = Counter(
        element.get("type")
        for element in elements
        if element.get("type") in GUIDANCE_TYPES
    )
    return dict(sorted((key, int(value)) for key, value in counts.items()))


def _empty_reference(entry_dir: Path, source_path: Path, source_kind: str) -> dict[str, Any]:
    return {
        "source_kind": source_kind,
        "source_path": _relative(source_path, entry_dir),
        "component_counts": {},
        "visual_component_counts": {},
        "simulation_component_counts": {},
        "elements": [],
        "netlist": "",
    }


def _read_text(path: Path) -> str:
    data = path.read_bytes()
    if not data:
        return ""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace")
    sample = data[:4096]
    if sample.count(b"\x00") > max(4, len(sample) // 20):
        return data.decode("utf-16-le", errors="replace")
    return data.decode("utf-8", errors="replace")


def _parse_yaml_scalar(raw: str) -> Any:
    value = raw.strip()
    if value == "[]":
        return []
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if re.fullmatch(r"-?[0-9]+", value):
        return int(value)
    return value


def _unquote(value: str) -> str:
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1].replace("\\n", "\n").replace('\\"', '"')
    return value


def _relative(path: Path, base: Path | None) -> str:
    path = Path(path)
    if base is None:
        return path.as_posix()
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


def benchmark_entries(
    entries_dir: Path,
    *,
    entry_ids: list[str] | None = None,
    limit: int | None = None,
    run_analyzer: bool = False,
    reference_guided: bool = True,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    selected = {entry_id for entry_id in entry_ids or []}
    analyzer = None
    if run_analyzer:
        import schematic_analysis as analyzer_module

        analyzer = analyzer_module
    for entry in sorted(entries_dir.iterdir()):
        if not entry.is_dir() or (selected and entry.name not in selected):
            continue
        try:
            manifest = parse_manifest(entry / "manifest.yaml")
            reference = extract_entry_reference(entry, manifest)
        except Exception as exc:  # pragma: no cover - CLI diagnostic path
            rows.append({"entry_id": entry.name, "error": str(exc)})
            continue
        guidance = None
        if run_analyzer:
            schematic_rel = manifest.get("files", {}).get("schematic", "schematic.png")
            schematic_path = entry / str(schematic_rel)
            if not schematic_path.is_file():
                rows.append({"entry_id": entry.name, "error": "entry has no schematic image"})
                continue
            bundle = analyzer.analyze_schematic_image(
                schematic_path,
                quiet=True,
                reference_counts=reference.get("component_counts") if reference_guided else None,
                reference_elements=reference.get("elements") if reference_guided else None,
            )
            detected_netlist = bundle.get("netlist", "")
            guidance = bundle.get("reference_guidance")
        else:
            analysis_path = entry / "analysis" / "schematic_detected.sp"
            if not analysis_path.is_file():
                continue
            detected_netlist = analysis_path.read_text(encoding="utf-8", errors="replace")
        comparison = compare_detected_netlist_to_reference(
            reference, detected_netlist
        )
        rows.append(
            {
                "entry_id": entry.name,
                "source_kind": reference.get("source_kind"),
                "source_path": reference.get("source_path"),
                "mode": "fresh_analyzer" if run_analyzer else "saved_analysis",
                "reference_guidance": guidance,
                "comparison": comparison,
            }
        )
        if limit is not None and len(rows) >= limit:
            break
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare saved schematic detections to source references.")
    parser.add_argument("--entries-dir", default=str(Path(__file__).resolve().parents[1] / "entries"))
    parser.add_argument("--entry", action="append", default=[], help="Entry id to evaluate; repeatable.")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--run-analyzer", action="store_true", help="Run recognition instead of scoring saved analysis files.")
    parser.add_argument(
        "--raw",
        action="store_true",
        help="With --run-analyzer, disable source-guided label/netlist alignment.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    parser.add_argument("--fail-under", type=float, default=None, help="Exit non-zero if average F1 is lower.")
    args = parser.parse_args()

    rows = benchmark_entries(
        Path(args.entries_dir),
        entry_ids=args.entry,
        limit=args.limit,
        run_analyzer=args.run_analyzer,
        reference_guided=not args.raw,
    )
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print(f"{'entry':48s} {'kind':32s} {'ref':>4s} {'det':>4s} {'f1':>6s} {'jacc':>6s}")
        print("-" * 106)
        for row in rows:
            if row.get("error"):
                print(f"{row['entry_id']:48s} ERROR {row['error']}")
                continue
            comp = row["comparison"]
            print(
                f"{row['entry_id']:48s} {row['source_kind'][:32]:32s} "
                f"{comp['reference_total']:4d} {comp['detected_total']:4d} "
                f"{comp['f1']:6.3f} {comp['count_jaccard']:6.3f}"
            )

    scored = [row["comparison"]["f1"] for row in rows if "comparison" in row]
    avg_f1 = sum(scored) / len(scored) if scored else 0.0
    if args.fail_under is not None and avg_f1 < args.fail_under:
        raise SystemExit(f"average F1 {avg_f1:.3f} is below {args.fail_under:.3f}")


if __name__ == "__main__":
    main()
