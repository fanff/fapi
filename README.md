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

`vastai_wisper.sh` is a helper script for a PyTorch Docker image on Vast.ai: it creates a conda environment, installs dependencies, and runs `uvicorn fapi:app`. Adjust paths and install source as needed for your instance.

## Built with

- [Python](https://www.python.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [OpenAI Whisper](https://github.com/openai/whisper) (`openai-whisper`)
- [Uvicorn](https://www.uvicorn.org/)
