from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import mimetypes
import os
import re
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from netlist_reference import compare_detected_netlist_to_reference, extract_entry_reference


APP_DIR = Path(__file__).resolve().parent
CATALOG_DIR = APP_DIR.parent
REPO_DIR = CATALOG_DIR.parent
ENTRIES_DIR = CATALOG_DIR / "entries"
INDEX_PATH = CATALOG_DIR / "index.json"
STATIC_DIR = APP_DIR / "static"
SCHEMATIC_MODEL_DIR = CATALOG_DIR / "models" / "schematic_analysis"
SCHEMATIC_ANALYSIS_MODULE = APP_DIR / "schematic_analysis.py"
SCHEMATIC_ANALYSIS_JSON = "schematic_analysis.json"
SCHEMATIC_ANALYSIS_NETLIST = "schematic_detected.sp"
SCHEMATIC_ANALYSIS_ENGINE = "OpenPELS schematic_analysis"
SCHEMATIC_ANALYSIS_DEPS = ("cv2", "numpy", "torch", "torchvision", "PIL", "matplotlib")
ANNOTATIONS_DIR = CATALOG_DIR / "annotations"
_SCHEMATIC_ANALYZER = None

STATUS_VALUES = {
    "verified",
    "needs_verification",
    "missing_dependency",
    "manual_export_required",
    "failed",
}
EDITABLE_CLASSIFICATION_FIELDS = ("topology", "application", "keywords")
TEXT_SUFFIXES = {
    ".asc",
    ".cir",
    ".csv",
    ".deck",
    ".dbg",
    ".init",
    ".json",
    ".log",
    ".md",
    ".net",
    ".plecs",
    ".plt",
    ".ps1",
    ".sp",
    ".sxcmp",
    ".sxsch",
    ".txt",
    ".yaml",
}


def json_response(handler: BaseHTTPRequestHandler, payload, status: HTTPStatus = HTTPStatus.OK) -> None:
    data = json.dumps(payload, indent=2).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


def text_response(
    handler: BaseHTTPRequestHandler,
    text: str,
    status: HTTPStatus = HTTPStatus.OK,
    content_type: str = "text/plain; charset=utf-8",
) -> None:
    data = text.encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


def error_response(handler: BaseHTTPRequestHandler, status: HTTPStatus, message: str) -> None:
    json_response(handler, {"error": message}, status)


def read_json_body(handler: BaseHTTPRequestHandler) -> dict:
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0:
        return {}
    return json.loads(handler.rfile.read(length).decode("utf-8"))


def file_sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dependency_status() -> dict[str, bool]:
    return {name: importlib.util.find_spec(name) is not None for name in SCHEMATIC_ANALYSIS_DEPS}


def schematic_class_names() -> list[str]:
    class_map = SCHEMATIC_MODEL_DIR / "class_map.json"
    if not class_map.exists():
        raise FileNotFoundError("Schematic analysis class_map.json is missing")
    raw = json.loads(class_map.read_text(encoding="utf-8"))
    return [raw[str(i)] for i in range(len(raw))]


def get_schematic_analyzer():
    global _SCHEMATIC_ANALYZER
    if _SCHEMATIC_ANALYZER is not None:
        return _SCHEMATIC_ANALYZER
    if not SCHEMATIC_ANALYSIS_MODULE.exists():
        raise FileNotFoundError("Schematic analysis module is missing")
    spec = importlib.util.spec_from_file_location("openpels_schematic_analysis", SCHEMATIC_ANALYSIS_MODULE)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load schematic analysis module")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ModuleNotFoundError as exc:
        raise RuntimeError(f"Missing schematic analysis dependency: {exc.name}") from exc
    _SCHEMATIC_ANALYZER = module
    return module


def entry_schematic_path(entry: Path, manifest: dict) -> Path:
    schematic = manifest.get("files", {}).get("schematic", "schematic.png")
    path = safe_child(entry, schematic)
    if not path.is_file():
        raise FileNotFoundError("Entry has no schematic image")
    if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise ValueError("Schematic analysis requires a PNG/JPEG/WebP image")
    return path


def analysis_payload_for_storage(bundle: dict, entry_id: str, schematic_rel: str) -> dict:
    payload = {key: value for key, value in bundle.items() if key != "image_png_base64"}
    payload["entry_id"] = entry_id
    payload["source_schematic"] = schematic_rel
    payload["analysis_engine"] = SCHEMATIC_ANALYSIS_ENGINE
    return payload


def annotation_payload_for_storage(stored: dict, schematic_path: Path) -> dict:
    model_path = SCHEMATIC_MODEL_DIR / "best_model.pt"
    payload = dict(stored)
    payload["schema_version"] = 1
    payload["annotation_status"] = "draft"
    payload["saved_at"] = datetime.now(timezone.utc).isoformat()
    payload["image_sha256"] = file_sha256(schematic_path)
    payload["model_before"] = {
        "path": model_path.relative_to(CATALOG_DIR).as_posix(),
        "sha256": file_sha256(model_path),
    }
    return payload


def yaml_quote(value: str | int) -> str:
    if isinstance(value, int):
        return str(value)
    escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def yaml_list(values: list[str], indent: str = "    ") -> str:
    clean = [str(item).strip() for item in values if str(item).strip()]
    if not clean:
        return "[]"
    return "\n" + "\n".join(f"{indent}- {yaml_quote(item)}" for item in clean)


def parse_scalar(raw: str):
    raw = raw.strip()
    if raw == "[]":
        return []
    if raw.startswith('"') and raw.endswith('"'):
        return raw[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if raw.isdigit():
        return int(raw)
    return raw


def parse_manifest(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    data: dict = {}
    section: str | None = None
    pending_list: tuple[str, str] | None = None
    current_result: dict | None = None

    for line in lines:
        if not line.strip():
            continue
        if not line.startswith(" "):
            section = None
            pending_list = None
            current_result = None
            if line.endswith(":"):
                section = line[:-1]
                if section in {"source", "classification", "files"}:
                    data[section] = {}
                elif section == "results":
                    data[section] = []
                continue
            key, _, value = line.partition(":")
            data[key] = parse_scalar(value)
            continue

        if section in {"source", "files"} and line.startswith("  "):
            key, _, value = line.strip().partition(":")
            data[section][key] = parse_scalar(value)
            continue

        if section == "classification" and line.startswith("  "):
            stripped = line.strip()
            if stripped.startswith("- ") and pending_list:
                data["classification"][pending_list[1]].append(parse_scalar(stripped[2:]))
                continue
            key, _, value = stripped.partition(":")
            parsed = parse_scalar(value)
            if isinstance(parsed, list):
                data["classification"][key] = parsed
            else:
                data["classification"][key] = []
                pending_list = ("classification", key)
            continue

        if section == "results" and line.startswith("  "):
            stripped = line.strip()
            if stripped.startswith("- "):
                current_result = {}
                data["results"].append(current_result)
                key, _, value = stripped[2:].partition(":")
                if key:
                    current_result[key] = parse_scalar(value)
                continue
            if current_result is not None:
                key, _, value = stripped.partition(":")
                current_result[key] = parse_scalar(value)

    data.setdefault("classification", {})
    for field in EDITABLE_CLASSIFICATION_FIELDS:
        data["classification"].setdefault(field, [])
    data.setdefault("results", [])
    data["_manifest_path"] = path.relative_to(CATALOG_DIR).as_posix()
    return data


def write_manifest(entry_dir: Path, manifest: dict) -> None:
    files = manifest.get("files", {})
    source = manifest.get("source", {})
    classification = manifest.get("classification", {})
    lines = [
        f"schema_version: {yaml_quote(manifest.get('schema_version', 1))}",
        f"id: {yaml_quote(manifest['id'])}",
        f"title: {yaml_quote(manifest.get('title', manifest['id']))}",
        f"simulator: {yaml_quote(manifest['simulator'])}",
        "source:",
    ]
    for key in ("family", "path", "url", "license", "notes"):
        if key in source and source[key] not in ("", None):
            lines.append(f"  {key}: {yaml_quote(source[key])}")
    lines.extend(
        [
            "classification:",
            f"  topology: {yaml_list(classification.get('topology', []))}",
            f"  application: {yaml_list(classification.get('application', []))}",
            f"  keywords: {yaml_list(classification.get('keywords', []))}",
            "files:",
        ]
    )
    for key in ("description", "schematic", "main_simulation_file", "source_dir", "run_script", "results_dir"):
        if key in files and files[key] not in ("", None):
            lines.append(f"  {key}: {yaml_quote(files[key])}")

    results = manifest.get("results", [])
    if results:
        lines.append("results:")
        for result in results:
            lines.append(f"  - path: {yaml_quote(result.get('path', ''))}")
            lines.append(f"    kind: {yaml_quote(result.get('kind', 'other'))}")
            if result.get("description"):
                lines.append(f"    description: {yaml_quote(result['description'])}")
    else:
        lines.append("results: []")

    lines.append(f"status: {yaml_quote(manifest.get('status', 'needs_verification'))}")
    lines.append(f"notes: {yaml_quote(manifest.get('notes', ''))}")
    (entry_dir / "manifest.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def load_index() -> dict:
    return json.loads(INDEX_PATH.read_text(encoding="utf-8"))


def save_index(entries: list[dict]) -> None:
    payload = {"schema_version": 1, "entries": sorted(entries, key=lambda item: item["id"])}
    INDEX_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def safe_entry_id(raw: str) -> str:
    entry_id = unquote(raw)
    if not re.fullmatch(r"[a-z0-9]+(?:_[a-z0-9]+)*", entry_id):
        raise ValueError("Invalid entry id")
    return entry_id


def entry_dir(entry_id: str) -> Path:
    path = ENTRIES_DIR / entry_id
    if not path.is_dir():
        raise FileNotFoundError(entry_id)
    return path


def safe_child(base: Path, raw: str) -> Path:
    relative = Path(unquote(raw).replace("\\", "/"))
    if relative.is_absolute() or any(part == ".." for part in relative.parts):
        raise ValueError("Invalid path")
    target = (base / relative).resolve()
    if not str(target).startswith(str(base.resolve())):
        raise ValueError("Invalid path")
    return target


def count_files(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for item in path.rglob("*") if item.is_file())


def file_rows(base: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(base.rglob("*")):
        if path.name == ".generated_by_openpels_builder":
            continue
        rel = path.relative_to(base).as_posix()
        rows.append(
            {
                "path": rel,
                "name": path.name,
                "type": "dir" if path.is_dir() else "file",
                "size": path.stat().st_size if path.is_file() else None,
                "suffix": path.suffix.lower() if path.is_file() else "",
                "text": path.is_file() and path.suffix.lower() in TEXT_SUFFIXES and path.stat().st_size <= 750_000,
            }
        )
    return rows


def read_description(entry: Path, manifest: dict) -> str:
    description = manifest.get("files", {}).get("description", "description.md")
    path = safe_child(entry, description)
    if path.is_file():
        return path.read_text(encoding="utf-8", errors="replace")
    return ""


def entry_summary(entry_id: str, manifest_path: Path | None = None) -> dict:
    entry = entry_dir(entry_id)
    manifest = parse_manifest(manifest_path or entry / "manifest.yaml")
    files = manifest.get("files", {})
    schematic_path = entry / files.get("schematic", "schematic.png")
    source_dir = entry / files.get("source_dir", "source")
    results_dir = entry / files.get("results_dir", "results")
    docs_dir = entry / "docs"
    return {
        "id": manifest["id"],
        "title": manifest.get("title", manifest["id"]),
        "simulator": manifest.get("simulator", ""),
        "status": manifest.get("status", ""),
        "source": manifest.get("source", {}),
        "classification": manifest.get("classification", {}),
        "manifest": manifest.get("_manifest_path", f"entries/{entry_id}/manifest.yaml"),
        "schematic_url": f"/entry-file/{entry_id}/{files.get('schematic', 'schematic.png')}" if schematic_path.exists() else None,
        "main_file": files.get("main_simulation_file", ""),
        "source_file_count": count_files(source_dir),
        "result_file_count": count_files(results_dir),
        "doc_file_count": count_files(docs_dir),
    }


def list_entries() -> list[dict]:
    index = load_index()
    rows: list[dict] = []
    for item in index.get("entries", []):
        entry_id = item["id"]
        manifest_path = CATALOG_DIR / item["manifest"]
        rows.append(entry_summary(entry_id, manifest_path))
    return rows


def refresh_index_entry(entry_id: str, manifest: dict) -> None:
    index = load_index()
    rows = [item for item in index.get("entries", []) if item.get("id") != entry_id]
    rows.append(
        {
            "id": manifest["id"],
            "title": manifest.get("title", manifest["id"]),
            "simulator": manifest.get("simulator", ""),
            "manifest": f"entries/{entry_id}/manifest.yaml",
            "status": manifest.get("status", "needs_verification"),
        }
    )
    save_index(rows)


class OpenPELSHandler(BaseHTTPRequestHandler):
    server_version = "OpenPELSDatabaseManager/1.0"

    def log_message(self, format: str, *args) -> None:
        print(f"{self.address_string()} - {format % args}")

    def do_GET(self) -> None:
        try:
            parsed = urlparse(self.path)
            path = parsed.path
            if path == "/":
                self.serve_static("index.html")
            elif path.startswith("/static/"):
                self.serve_static(path.removeprefix("/static/"))
            elif path == "/api/entries":
                self.handle_entries()
            elif path == "/api/schematic-analysis/health":
                self.handle_schematic_analysis_health()
            elif path == "/api/schematic-analysis/classes":
                self.handle_schematic_analysis_classes()
            elif path.startswith("/api/entries/") and path.endswith("/schematic-analysis"):
                self.handle_entry_schematic_analysis_read(path.removeprefix("/api/entries/").removesuffix("/schematic-analysis"))
            elif path.startswith("/api/entries/"):
                self.handle_entry_detail(path.removeprefix("/api/entries/"))
            elif path.startswith("/api/read/"):
                self.handle_read_file(path.removeprefix("/api/read/"), parsed.query)
            elif path.startswith("/entry-file/"):
                self.serve_entry_file(path.removeprefix("/entry-file/"))
            else:
                error_response(self, HTTPStatus.NOT_FOUND, "Not found")
        except FileNotFoundError:
            error_response(self, HTTPStatus.NOT_FOUND, "Entry or file not found")
        except ValueError as exc:
            error_response(self, HTTPStatus.BAD_REQUEST, str(exc))
        except Exception as exc:
            error_response(self, HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

    def do_POST(self) -> None:
        try:
            parsed = urlparse(self.path)
            path = parsed.path
            if path.startswith("/api/entries/") and path.endswith("/schematic-analysis"):
                self.handle_entry_schematic_analysis_run(path.removeprefix("/api/entries/").removesuffix("/schematic-analysis"))
            elif path.startswith("/api/entries/") and path.endswith("/schematic-analysis/save"):
                self.handle_entry_schematic_analysis_save(path.removeprefix("/api/entries/").removesuffix("/schematic-analysis/save"))
            elif path == "/api/schematic-analysis/bbox-orig-to-skel":
                self.handle_schematic_bbox_orig_to_skel()
            elif path == "/api/schematic-analysis/rebuild-connectivity":
                self.handle_schematic_rebuild_connectivity()
            elif path == "/api/schematic-analysis/regenerate-netlist":
                self.handle_schematic_regenerate_netlist()
            else:
                error_response(self, HTTPStatus.NOT_FOUND, "Not found")
        except FileNotFoundError:
            error_response(self, HTTPStatus.NOT_FOUND, "Entry or file not found")
        except ValueError as exc:
            error_response(self, HTTPStatus.BAD_REQUEST, str(exc))
        except RuntimeError as exc:
            error_response(self, HTTPStatus.SERVICE_UNAVAILABLE, str(exc))
        except Exception as exc:
            error_response(self, HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

    def do_PATCH(self) -> None:
        try:
            parsed = urlparse(self.path)
            if not parsed.path.startswith("/api/entries/"):
                error_response(self, HTTPStatus.NOT_FOUND, "Not found")
                return
            self.handle_entry_update(parsed.path.removeprefix("/api/entries/"))
        except FileNotFoundError:
            error_response(self, HTTPStatus.NOT_FOUND, "Entry not found")
        except ValueError as exc:
            error_response(self, HTTPStatus.BAD_REQUEST, str(exc))
        except Exception as exc:
            error_response(self, HTTPStatus.INTERNAL_SERVER_ERROR, str(exc))

    def serve_static(self, raw: str) -> None:
        target = safe_child(STATIC_DIR, raw or "index.html")
        if not target.is_file():
            raise FileNotFoundError(raw)
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def serve_entry_file(self, raw: str) -> None:
        entry_id, _, rel_path = raw.partition("/")
        entry = entry_dir(safe_entry_id(entry_id))
        target = safe_child(entry, rel_path)
        if not target.is_file():
            raise FileNotFoundError(raw)
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_entries(self) -> None:
        rows = list_entries()
        stats: dict[str, int] = {}
        statuses: dict[str, int] = {}
        for row in rows:
            stats[row["simulator"]] = stats.get(row["simulator"], 0) + 1
            statuses[row["status"]] = statuses.get(row["status"], 0) + 1
        json_response(self, {"entries": rows, "stats": stats, "statuses": statuses, "count": len(rows)})

    def handle_entry_detail(self, raw_id: str) -> None:
        entry_id = safe_entry_id(raw_id)
        entry = entry_dir(entry_id)
        manifest = parse_manifest(entry / "manifest.yaml")
        payload = entry_summary(entry_id)
        payload["manifest_data"] = {key: value for key, value in manifest.items() if not key.startswith("_")}
        payload["description"] = read_description(entry, manifest)
        payload["files"] = file_rows(entry)
        json_response(self, payload)

    def handle_read_file(self, raw_id: str, query: str) -> None:
        entry_id = safe_entry_id(raw_id)
        entry = entry_dir(entry_id)
        params = parse_qs(query)
        raw_path = params.get("path", [""])[0]
        target = safe_child(entry, raw_path)
        if not target.is_file():
            raise FileNotFoundError(raw_path)
        if target.suffix.lower() not in TEXT_SUFFIXES or target.stat().st_size > 750_000:
            raise ValueError("File preview is only available for small text files")
        text_response(self, target.read_text(encoding="utf-8", errors="replace"))

    def handle_schematic_analysis_health(self) -> None:
        deps = dependency_status()
        model_path = SCHEMATIC_MODEL_DIR / "best_model.pt"
        class_map = SCHEMATIC_MODEL_DIR / "class_map.json"
        json_response(
            self,
            {
                "ok": bool(model_path.exists() and class_map.exists() and all(deps.values())),
                "model": model_path.relative_to(CATALOG_DIR).as_posix(),
                "model_exists": model_path.exists(),
                "class_map": class_map.relative_to(CATALOG_DIR).as_posix(),
                "class_map_exists": class_map.exists(),
                "dependencies": deps,
            },
        )

    def handle_schematic_analysis_classes(self) -> None:
        json_response(self, {"class_names": schematic_class_names()})

    def handle_entry_schematic_analysis_read(self, raw_id: str) -> None:
        entry_id = safe_entry_id(raw_id)
        entry = entry_dir(entry_id)
        analysis_path = entry / "analysis" / SCHEMATIC_ANALYSIS_JSON
        if not analysis_path.is_file():
            json_response(self, {"entry_id": entry_id, "exists": False})
            return
        payload = json.loads(analysis_path.read_text(encoding="utf-8"))
        payload["exists"] = True
        payload["analysis_url"] = f"/entry-file/{entry_id}/analysis/{SCHEMATIC_ANALYSIS_JSON}"
        payload["netlist_url"] = f"/entry-file/{entry_id}/analysis/{SCHEMATIC_ANALYSIS_NETLIST}"
        json_response(self, payload)

    def handle_entry_schematic_analysis_run(self, raw_id: str) -> None:
        entry_id = safe_entry_id(raw_id)
        entry = entry_dir(entry_id)
        payload = read_json_body(self)
        persist = bool(payload.get("persist", True))
        include_image = bool(payload.get("include_image", False))
        reference_guided = bool(payload.get("reference_guided", True))

        manifest = parse_manifest(entry / "manifest.yaml")
        schematic = entry_schematic_path(entry, manifest)
        schematic_rel = schematic.relative_to(entry).as_posix()
        reference = None
        reference_error = None
        try:
            reference = extract_entry_reference(entry, manifest)
        except Exception as exc:
            reference_error = str(exc)

        analyzer = get_schematic_analyzer()
        bundle = analyzer.analyze_schematic_image(
            schematic,
            write_disk=False,
            save_figure=False,
            quiet=True,
            reference_counts=reference.get("component_counts") if reference and reference_guided else None,
            reference_elements=reference.get("elements") if reference and reference_guided else None,
        )
        if reference:
            reference_summary = {
                "source_kind": reference.get("source_kind"),
                "source_path": reference.get("source_path"),
                "source_schematic_path": reference.get("source_schematic_path"),
                "component_counts": reference.get("component_counts", {}),
                "visual_component_counts": reference.get("visual_component_counts", {}),
                "simulation_component_counts": reference.get("simulation_component_counts", {}),
            }
            bundle["reference"] = reference_summary
            bundle["reference_comparison"] = compare_detected_netlist_to_reference(
                reference,
                bundle.get("netlist", ""),
            )
        elif reference_error:
            bundle["reference_error"] = reference_error

        response_payload = dict(bundle)
        if not include_image:
            response_payload.pop("image_png_base64", None)
        response_payload["entry_id"] = entry_id
        response_payload["source_schematic"] = schematic_rel
        response_payload["schematic_url"] = f"/entry-file/{entry_id}/{schematic_rel}"

        if persist:
            analysis_dir = entry / "analysis"
            analysis_dir.mkdir(parents=True, exist_ok=True)
            stored = analysis_payload_for_storage(bundle, entry_id, schematic_rel)
            (analysis_dir / SCHEMATIC_ANALYSIS_JSON).write_text(
                json.dumps(stored, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            (analysis_dir / SCHEMATIC_ANALYSIS_NETLIST).write_text(
                bundle.get("netlist", ""),
                encoding="utf-8",
                newline="\n",
            )
            response_payload["analysis_url"] = f"/entry-file/{entry_id}/analysis/{SCHEMATIC_ANALYSIS_JSON}"
            response_payload["netlist_url"] = f"/entry-file/{entry_id}/analysis/{SCHEMATIC_ANALYSIS_NETLIST}"

        json_response(self, response_payload)

    def handle_entry_schematic_analysis_save(self, raw_id: str) -> None:
        entry_id = safe_entry_id(raw_id)
        entry = entry_dir(entry_id)
        payload = read_json_body(self)
        manifest = parse_manifest(entry / "manifest.yaml")
        schematic = entry_schematic_path(entry, manifest)
        schematic_rel = schematic.relative_to(entry).as_posix()

        components = payload.get("components", [])
        incidence_matrix = payload.get("incidence_matrix", [])
        image_name = payload.get("image_name", schematic.name)
        netlist = payload.get("netlist")
        if netlist is None:
            analyzer = get_schematic_analyzer()
            netlist, vlm = analyzer.netlist_from_edited_components(
                components,
                incidence_matrix,
                image_name,
            )
            vlm_graph = json.loads(json.dumps(vlm, default=analyzer._json_default_numpy))
        else:
            vlm_graph = payload.get("vlm_graph", {})

        stored = {
            "entry_id": entry_id,
            "source_schematic": schematic_rel,
            "analysis_engine": SCHEMATIC_ANALYSIS_ENGINE,
            "edited": True,
            "image_name": image_name,
            "image_width": payload.get("image_width"),
            "image_height": payload.get("image_height"),
            "detections": payload.get("detections", []),
            "components": components,
            "incidence_matrix": incidence_matrix,
            "netlist": netlist,
            "class_names": payload.get("class_names", schematic_class_names()),
            "SE": payload.get("SE"),
            "sf": payload.get("sf"),
            "vlm_graph": vlm_graph,
        }

        analysis_dir = entry / "analysis"
        analysis_dir.mkdir(parents=True, exist_ok=True)
        (analysis_dir / SCHEMATIC_ANALYSIS_JSON).write_text(
            json.dumps(stored, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        (analysis_dir / SCHEMATIC_ANALYSIS_NETLIST).write_text(
            netlist,
            encoding="utf-8",
            newline="\n",
        )

        annotation_dir = ANNOTATIONS_DIR / "draft"
        annotation_dir.mkdir(parents=True, exist_ok=True)
        annotation_payload = annotation_payload_for_storage(stored, schematic)
        (annotation_dir / f"{entry_id}.json").write_text(
            json.dumps(annotation_payload, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

        json_response(
            self,
            {
                "saved": True,
                "entry_id": entry_id,
                "analysis_url": f"/entry-file/{entry_id}/analysis/{SCHEMATIC_ANALYSIS_JSON}",
                "netlist_url": f"/entry-file/{entry_id}/analysis/{SCHEMATIC_ANALYSIS_NETLIST}",
                "annotation_path": f"catalog/annotations/draft/{entry_id}.json",
            },
        )

    def handle_schematic_bbox_orig_to_skel(self) -> None:
        payload = read_json_body(self)
        analyzer = get_schematic_analyzer()
        y1, y2, x1, x2 = analyzer.original_bbox_to_skel(
            int(payload["x"]),
            int(payload["y"]),
            int(payload["w"]),
            int(payload["h"]),
            int(payload["image_width"]),
            int(payload["image_height"]),
        )
        json_response(self, {"location_skel": [y1, y2, x1, x2]})

    def handle_schematic_rebuild_connectivity(self) -> None:
        payload = read_json_body(self)
        analyzer = get_schematic_analyzer()
        img_bgr = analyzer.decode_image_bgr_from_png_base64(payload.get("image_png_base64", ""))
        result = analyzer.rebuild_connectivity_from_image_bgr(
            img_bgr,
            payload.get("components", []),
            payload.get("image_name", "schematic.png"),
        )
        json_response(self, result)

    def handle_schematic_regenerate_netlist(self) -> None:
        payload = read_json_body(self)
        analyzer = get_schematic_analyzer()
        netlist, vlm = analyzer.netlist_from_edited_components(
            payload.get("components", []),
            payload.get("incidence_matrix", []),
            payload.get("image_name", "schematic.png"),
        )
        json_response(
            self,
            {
                "netlist": netlist,
                "vlm_graph": json.loads(json.dumps(vlm, default=analyzer._json_default_numpy)),
            },
        )

    def handle_entry_update(self, raw_id: str) -> None:
        entry_id = safe_entry_id(raw_id)
        entry = entry_dir(entry_id)
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        manifest = parse_manifest(entry / "manifest.yaml")

        if "title" in payload:
            title = str(payload["title"]).strip()
            if not title:
                raise ValueError("Title cannot be empty")
            manifest["title"] = title
        if "status" in payload:
            status = str(payload["status"]).strip()
            if status not in STATUS_VALUES:
                raise ValueError("Invalid status")
            manifest["status"] = status
        if "notes" in payload:
            manifest["notes"] = str(payload["notes"]).strip()
        if "classification" in payload:
            classification = manifest.setdefault("classification", {})
            incoming = payload["classification"] or {}
            for field in EDITABLE_CLASSIFICATION_FIELDS:
                if field in incoming:
                    if not isinstance(incoming[field], list):
                        raise ValueError(f"{field} must be a list")
                    values = []
                    seen = set()
                    for item in incoming[field]:
                        value = str(item).strip()
                        if value and value.lower() not in seen:
                            seen.add(value.lower())
                            values.append(value)
                    classification[field] = values

        write_manifest(entry, manifest)
        refresh_index_entry(entry_id, manifest)
        json_response(self, entry_summary(entry_id))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the OpenPELS catalog manager.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("OPENPELS_DB_PORT", "8765")),
    )
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), OpenPELSHandler)
    url = f"http://{args.host}:{args.port}/"
    print(f"OpenPELS catalog manager running at {url}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
