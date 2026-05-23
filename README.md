# Fapi

A small [FastAPI](https://fastapi.tiangolo.com/) service that transcribes audio to text using [OpenAI Whisper](https://github.com/openai/whisper). It is intended for local development or GPU hosts (for example [Vast.ai](https://vast.ai/); see `vastai_wisper.sh`).

## Project layout

```
.
├── fapi/              # Application package
│   ├── app.py         # FastAPI app and routes
│   └── __init__.py
├── vast_launch.py     # Vast.ai instance helper CLI
├── logging.conf
├── pyproject.toml
└── uv.lock
```

## Features

- HTTP API for speech-to-text via Whisper
- Configurable model size, language, and device (CPU or CUDA)
- In-memory model cache so the Whisper model is loaded once per process
- Optional sample and debug endpoints for testing the decode pipeline

## Requirements

- Python **3.10** or **3.11** (3.12 is not supported by Whisper’s `numba` dependency)
- [uv](https://docs.astral.sh/uv/) for dependency management

## Installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then from the repository root:

```bash
uv sync
```

This creates a `.venv` and installs the `fapi` package in editable mode.

## Configuration

Set these environment variables in a `.env` file at the repository root (loaded automatically):

| Variable | Description | Default |
|----------|-------------|---------|
| `WHISPER_LANGUAGE` | Language passed to Whisper decoding | `English` |
| `WHISPER_MODEL_NAME` | Model size: `tiny`, `small`, `medium`, `large`, etc. | `tiny` |
| `WHISPER_DEVICE` | Compute device: `cpu` or `cuda` | `cpu` |

Larger models are more accurate but slower and need more memory (and often a GPU).

## Running the application

Start the server on port **8060** (matches the CORS origins in `fapi/app.py`):

```bash
uv run uvicorn fapi.app:app --host 0.0.0.0 --port 8060
```

Run from the **repository root** so `logging.conf`, `.env`, and sample audio paths resolve correctly.

Then open [http://localhost:8060](http://localhost:8060) in your browser, or call the API endpoints below.

Interactive API docs: [http://localhost:8060/docs](http://localhost:8060/docs) (Swagger) and [http://localhost:8060/redoc](http://localhost:8060/redoc) (ReDoc).

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Health check; lists Whisper models available on the system and models currently loaded in cache |
| `POST` | `/txt` | Transcribe audio: body is form-urlencoded with a `g` field containing base64-encoded audio; writes `to_text.wav`, runs Whisper, returns transcription and timing fields |
| `GET` | `/sample` | Decode `record.wav` at the repo root (smoke test) |
| `POST` | `/test_decoding` | Decode the request body only (no Whisper); for debugging the base64 pipeline |

### `POST /txt` request format

The handler expects URL-encoded form data with a single field:

- `g` — base64-encoded audio bytes

Successful responses include `txt` (transcribed text) and duration fields (`dur`, `audio_proc_dur`, `spectro_proc_dur`, `loading_dur`).

## Deployment on Vast.ai

This project uses the official **[vastai](https://pypi.org/project/vastai/)** Python SDK (`>=1.0`).

### API key

Create a key in the [Vast.ai console](https://cloud.vast.ai/) and set:

```bash
export VAST_API_KEY="your-key-here"
```

The SDK also reads `~/.vast_api_key` if the variable is unset.

### Helper CLI (`vast_launch.py`)

After `uv sync`:

```bash
# Cheapest matching offers
uv run python vast_launch.py search --query "gpu_name=RTX_3090 num_gpus=1 rentable=True" --order dph

# Launch an instance (runs vastai_wisper.sh on start)
uv run python vast_launch.py launch --gpu RTX_3090 --num-gpus 1

# List your instances
uv run python vast_launch.py instances
```

`launch` defaults to a PyTorch CUDA image and an on-start command that clones the repo and runs `vastai_wisper.sh`. Override with `--image`, `--onstart`, and `--disk` as needed.

### On-instance bootstrap

`vastai_wisper.sh` runs **inside** the rented machine: it installs `uv` if needed, runs `uv sync`, and starts the API on port **8060**. Set `REPO_DIR` to the clone path (default `/workspace/fapi`).

SDK reference: [Vast.ai Python SDK](https://docs.vast.ai/sdk/python/reference/vastai).

## Built with

- [Python](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [OpenAI Whisper](https://github.com/openai/whisper) (`openai-whisper`)
- [Uvicorn](https://www.uvicorn.org/)
- [Vast.ai Python SDK](https://pypi.org/project/vastai/) (`vastai`)
