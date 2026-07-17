#!/usr/bin/env bash
set -euo pipefail

SERVICE="${SERVICE:-xfly-compare}"
REGION="${REGION:-us-central1}"
MEMORY="${MEMORY:-1Gi}"
CPU="${CPU:-1}"
TIMEOUT="${TIMEOUT:-300}"
CONCURRENCY="${CONCURRENCY:-1}"
MAX_INSTANCES="${MAX_INSTANCES:-1}"
MIN_INSTANCES="${MIN_INSTANCES:-0}"
PUBLIC="${PUBLIC:-true}"

if ! command -v gcloud >/dev/null 2>&1; then
  echo "gcloud was not found. Install the Google Cloud CLI first:" >&2
  echo "  https://cloud.google.com/sdk/docs/install" >&2
  exit 1
fi

args=(
  run deploy "$SERVICE"
  --source .
  --region "$REGION"
  --memory "$MEMORY"
  --cpu "$CPU"
  --timeout "$TIMEOUT"
  --concurrency "$CONCURRENCY"
  --max-instances "$MAX_INSTANCES"
  --min-instances "$MIN_INSTANCES"
)

if [[ -n "${PROJECT:-}" ]]; then
  args+=(--project "$PROJECT")
fi

if [[ "$PUBLIC" == "true" ]]; then
  args+=(--allow-unauthenticated)
else
  args+=(--no-allow-unauthenticated)
fi

gcloud "${args[@]}"
