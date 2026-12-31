#!/bin/bash
# Gets the free tools on the GitHub computer. Every piece is open source and free.
set -euo pipefail
cd "$(dirname "$0")/.."
MODELS="${REEL_MODELS:-$HOME/.cache/reel-models}"
mkdir -p "$MODELS" work
# more disk room (old SDKs we don't need), in the background
(sudo rm -rf /usr/local/lib/android /usr/share/dotnet /opt/ghc /usr/local/.ghcup 2>/dev/null || true) &

echo "::group::system tools"
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg espeak-ng libcairo2 zstd > /dev/null
echo "::endgroup::"

echo "::group::python parts"
python -m pip install -q --upgrade pip
python -m pip install -q -r maker/requirements.txt
python -m pip install -q --no-deps kokoro-onnx==0.4.9
echo "::endgroup::"

echo "::group::voice model (Kokoro, open licence)"
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s "$MODELS/kokoro-v1.0.onnx" ] || curl -sSLf -o "$MODELS/kokoro-v1.0.onnx" "$K/kokoro-v1.0.onnx"
[ -s "$MODELS/voices-v1.0.bin" ] || curl -sSLf -o "$MODELS/voices-v1.0.bin" "$K/voices-v1.0.bin"
echo "::endgroup::"

echo "::group::emoji pictures (Twemoji, CC-BY 4.0)"
if [ ! -d "$MODELS/twemoji/package" ]; then
  mkdir -p "$MODELS/twemoji" && (cd "$MODELS/twemoji" && npm pack -q @twemoji/svg@15.0.0 > /dev/null && tar xzf twemoji-svg-15.0.0.tgz && rm twemoji-svg-15.0.0.tgz)
fi
echo "::endgroup::"

echo "::group::script writer (Ollama + ${OLLAMA_MODEL:-qwen2.5:7b}, open licence)"
if ! command -v ollama > /dev/null; then
  curl -fsSL https://ollama.com/install.sh | sh > /tmp/ollama-install.txt 2>&1 || (tail -20 /tmp/ollama-install.txt; exit 1)
fi
sudo systemctl stop ollama 2>/dev/null || true
mkdir -p "$HOME/.ollama/models"
OLLAMA_MODELS="$HOME/.ollama/models" OLLAMA_KEEP_ALIVE=15m nohup ollama serve > /tmp/ollama.txt 2>&1 &
for i in $(seq 1 30); do curl -s http://127.0.0.1:11434/api/tags > /dev/null && break; sleep 1; done
OLLAMA_MODELS="$HOME/.ollama/models" ollama pull "${OLLAMA_MODEL:-qwen2.5:7b}" 2>&1 | tail -2
echo "::endgroup::"
wait || true
df -h / | tail -1
