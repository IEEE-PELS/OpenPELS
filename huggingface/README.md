# Hugging Face Spaces Deployment

This path deploys the Xfly6S / Xfly8S / C3L comparison GUI as a free public Docker Space.

## Prepare Files Locally

```sh
python3 huggingface/deploy_space.py
```

This stages the Space repo under `output/huggingface-space`.

## Upload

Create a Hugging Face access token with write access, then run:

```sh
HF_USERNAME=your-hf-username \
HF_TOKEN=hf_your_token \
./huggingface/deploy_space.sh
```

Optional settings:

```sh
HF_SPACE_NAME=xfly-c3l-compare
HF_SPACE_TITLE="Xfly C3L Compare"
HF_PRIVATE=true
```

The Space uses the root `Dockerfile`, which listens on port `8080` and runs the
embedded Python/NGSpice web app.
