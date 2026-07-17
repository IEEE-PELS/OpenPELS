#!/usr/bin/env python3
"""Prepare and optionally upload the Xfly/C3L comparison GUI to Hugging Face Spaces."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
STUDY_REL = Path("library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison")
DEFAULT_BUILD_DIR = Path(os.environ.get("TMPDIR", "/tmp")) / "openpels-huggingface-space"
DEFAULT_SPACE_NAME = "xfly-c3l-compare"


def copy_path(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(
            src,
            dst,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "output"),
        )
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def write_space_readme(build_dir: Path, title: str) -> None:
    readme = f"""---
title: {title}
sdk: docker
app_port: 8080
pinned: false
license: mit
---

# {title}

Browser UI for comparing the Xfly6S, Xfly8S, and C3L NGSpice decks.

The container runs a Python HTTP server that generates run-specific NGSpice decks,
executes `ngspice`, parses raw output, and renders comparison plots.

Public demo note: this Space runs simulations on demand. Keep public usage modest,
or add rate limiting/authentication before broader release.
"""
    (build_dir / "README.md").write_text(readme)


def prepare_space(build_dir: Path, title: str) -> None:
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True)

    copy_path(REPO_ROOT / "Dockerfile", build_dir / "Dockerfile")
    copy_path(REPO_ROOT / "requirements-xfly-compare.txt", build_dir / "requirements-xfly-compare.txt")
    copy_path(REPO_ROOT / STUDY_REL, build_dir / STUDY_REL)
    write_space_readme(build_dir, title)


def huggingface_api(token: str | None):
    try:
        from huggingface_hub import HfApi
    except ImportError:
        raise SystemExit(
            "huggingface_hub is not installed. Run:\n"
            "  python3 -m pip install huggingface_hub\n"
            "or use huggingface/deploy_space.sh, which creates a temporary venv."
        ) from None

    return HfApi(token=token)


def resolve_username(api, username: str | None) -> str:
    if username:
        return username
    try:
        identity = api.whoami()
    except Exception as exc:
        raise SystemExit(
            "Could not infer your Hugging Face username. Run `hf auth login` first, "
            "or set HF_USERNAME and HF_TOKEN."
        ) from exc
    resolved = identity.get("name")
    if not resolved:
        raise SystemExit("Could not infer your Hugging Face username; set HF_USERNAME explicitly.")
    return resolved


def upload_space(build_dir: Path, username: str | None, space_name: str, token: str | None, private: bool) -> str:
    api = huggingface_api(token)
    username = resolve_username(api, username)
    repo_id = f"{username}/{space_name}"
    api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="docker", private=private, exist_ok=True)
    api.upload_folder(
        folder_path=str(build_dir),
        repo_id=repo_id,
        repo_type="space",
        commit_message="Deploy Xfly/C3L comparison GUI",
    )
    return f"https://huggingface.co/spaces/{repo_id}"


def bool_env(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


def main() -> None:
    username = os.environ.get("HF_USERNAME") or os.environ.get("HUGGINGFACE_USERNAME")
    space_name = os.environ.get("HF_SPACE_NAME", DEFAULT_SPACE_NAME)
    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
    private = bool_env("HF_PRIVATE", False)
    title = os.environ.get("HF_SPACE_TITLE", "Xfly C3L Compare")
    build_dir = Path(os.environ.get("HF_BUILD_DIR", str(DEFAULT_BUILD_DIR))).resolve()

    prepare_space(build_dir, title)
    print(f"Prepared Hugging Face Space files at {build_dir}")

    url = upload_space(build_dir, username, space_name, token, private)
    print(f"Uploaded Space: {url}")


if __name__ == "__main__":
    main()
