#!/usr/bin/env bash
set -euo pipefail

VENV="${HF_DEPLOY_VENV:-/tmp/openpels-hf-deploy-venv}"

python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip huggingface_hub
"$VENV/bin/python" huggingface/deploy_space.py
