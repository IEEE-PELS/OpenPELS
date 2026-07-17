# Cloud Run Deployment: Xfly/C3L Comparison GUI

This deploys the Xfly6S / Xfly8S / C3L comparison GUI as a public Cloud Run service.

## Prerequisites

- A Google Cloud project with billing enabled.
- The Google Cloud CLI installed and authenticated.
- Permission to enable APIs and deploy Cloud Run services.

## One-Time Setup

```sh
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
```

## Deploy

From the repository root:

```sh
./cloudrun/deploy_xfly_compare.sh
```

Or with explicit settings:

```sh
PROJECT=YOUR_PROJECT_ID \
REGION=us-central1 \
SERVICE=xfly-compare \
./cloudrun/deploy_xfly_compare.sh
```

The helper deploys with:

- `--source .`, using the root `Dockerfile`
- `--allow-unauthenticated` by default for a public URL
- `--concurrency 1` and `--max-instances 1` to keep the NGSpice backend simple
- `--min-instances 0` to avoid idle compute cost

Set `PUBLIC=false` to deploy a private service:

```sh
PUBLIC=false ./cloudrun/deploy_xfly_compare.sh
```

## Notes

- The service writes run output to the container filesystem under `output/xfly_gui`; this is ephemeral on Cloud Run.
- For a public demo, keep `MAX_INSTANCES=1` and `CONCURRENCY=1`.
- For production, add rate limiting or authentication and move run artifacts to object storage.
