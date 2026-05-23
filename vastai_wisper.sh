# Bootstrap Fapi on a Vast.ai instance (PyTorch Docker image).
set -euo pipefail

REPO_DIR="${REPO_DIR:-/workspace/fapi}"
cd "$REPO_DIR"

if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

uv sync
exec uv run uvicorn fapi.app:app --host 0.0.0.0 --port 8060
