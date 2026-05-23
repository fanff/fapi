# Fapi

A small [FastAPI](https://fastapi.tiangolo.com/) service that transcribes audio to text using [OpenAI Whisper](https://github.com/openai/whisper). It is intended for local development or GPU hosts (for example [Vast.ai](https://vast.ai/); see `vastai_wisper.sh`).

## Features

- HTTP API for speech-to-text via Whisper
- Configurable model size, language, and device (CPU or CUDA)
- In-memory model cache so the Whisper model is loaded once per process
- Optional sample and debug endpoints for testing the decode pipeline

## Requirements

- Python 3.10+
- [Poetry](https://python-poetry.org/) (recommended) or `pip` with `requirements.txt`

## Installation

### With Poetry

```bash
poetry install
```

### With pip

```bash
pip install -r requirements.txt
```

## Configuration

Set these environment variables (for example in a `.env` file; the app loads them via `python-dotenv`):

| Variable | Description | Default |
|----------|-------------|---------|
| `WHISPER_LANGUAGE` | Language passed to Whisper decoding | `English` |
| `WHISPER_MODEL_NAME` | Model size: `tiny`, `small`, `medium`, `large`, etc. | `tiny` |
| `WHISPER_DEVICE` | Compute device: `cpu` or `cuda` | `cpu` |

Larger models are more accurate but slower and need more memory (and often a GPU).

## Running the application

Start the server on port **8060** (matches the CORS origins in `fapi.py`):

```bash
uvicorn fapi:app --host 0.0.0.0 --port 8060
```

Then open [http://localhost:8060](http://localhost:8060) in your browser, or call the API endpoints below.

Interactive API docs: [http://localhost:8060/docs](http://localhost:8060/docs) (Swagger) and [http://localhost:8060/redoc](http://localhost:8060/redoc) (ReDoc).

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Health check; lists Whisper models available on the system and models currently loaded in cache |
| `POST` | `/txt` | Transcribe audio: body is form-urlencoded with a `g` field containing base64-encoded audio; writes `to_text.wav`, runs Whisper, returns transcription and timing fields |
| `GET` | `/sample` | Decode a bundled `record.wav` (useful for smoke tests) |
| `POST` | `/test_decoding` | Decode the request body only (no Whisper); for debugging the base64 pipeline |

### `POST /txt` request format

The handler expects URL-encoded form data with a single field:

- `g` — base64-encoded audio bytes

Successful responses include `txt` (transcribed text) and duration fields (`dur`, `audio_proc_dur`, `spectro_proc_dur`, `loading_dur`).

## Deployment on Vast.ai

This project uses the official **[vastai](https://pypi.org/project/vastai/)** Python SDK (`^1.0`) instead of the legacy `vastai-helper` package.

### API key

Create a key in the [Vast.ai console](https://cloud.vast.ai/) and set:

```bash
export VAST_API_KEY="your-key-here"
```

The SDK also reads `~/.vast_api_key` if the variable is unset.

### Helper CLI (`vast_launch.py`)

After `poetry install` or `pip install -r requirements.txt`:

```bash
# Cheapest matching offers
python vast_launch.py search --query "gpu_name=RTX_3090 num_gpus=1 rentable=True" --order dph

# Launch an instance (runs vastai_wisper.sh on start)
python vast_launch.py launch --gpu RTX_3090 --num-gpus 1

# List your instances
python vast_launch.py instances
```

`launch` defaults to a PyTorch CUDA image and an on-start command that runs `vastai_wisper.sh` on the instance. Override with `--image`, `--onstart`, and `--disk` as needed.

### On-instance bootstrap

`vastai_wisper.sh` runs **inside** the rented machine: it creates a conda env, installs dependencies (including `vastai`), and starts the API on port **8060**. Adjust paths and install source for your layout.

SDK reference: [Vast.ai Python SDK](https://docs.vast.ai/sdk/python/reference/vastai).

## Built with

- [Python](https://www.python.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [OpenAI Whisper](https://github.com/openai/whisper) (`openai-whisper`)
- [Uvicorn](https://www.uvicorn.org/)
- [Vast.ai Python SDK](https://pypi.org/project/vastai/) (`vastai`)
