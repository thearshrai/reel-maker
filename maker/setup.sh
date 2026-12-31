#!/bin/bash
# Gets the free tools on the GitHub computer. Every piece is open source and free.
# bash maker/setup.sh [system|python|blender|voice|writer|all]
set -euo pipefail
cd "$(dirname "$0")/.."
MODELS="${REEL_MODELS:-$HOME/.cache/reel-models}"
PART="${1:-all}"
mkdir -p "$MODELS" work
t0=$(date +%s)

if [ "$PART" = system ] || [ "$PART" = all ]; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends ffmpeg espeak-ng libcairo2 zstd > /dev/null
  ffmpeg -version | head -1
fi

if [ "$PART" = python ] || [ "$PART" = all ]; then
  python -m pip install -q --upgrade pip
  python -m pip install --progress-bar off -r maker/requirements.txt 2>&1 | grep -E "^(Successfully|ERROR)" || true
  python -m pip install -q --no-deps kokoro-onnx==0.4.9
  python -c "import numpy, cv2; print('numpy', numpy.__version__, 'opencv', cv2.__version__)"
fi

if [ "$PART" = blender ] || [ "$PART" = all ]; then
  python -m pip install --progress-bar off "bpy==4.5.*" "numpy<2" 2>&1 | grep -E "^(Successfully|ERROR)" || true
  python -c "import bpy, numpy; print('blender', bpy.app.version_string, 'numpy', numpy.__version__)"
fi

if [ "$PART" = voice ] || [ "$PART" = all ]; then
  K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
  [ -s "$MODELS/kokoro-v1.0.onnx" ] || curl -sSLf -o "$MODELS/kokoro-v1.0.onnx" "$K/kokoro-v1.0.onnx"
  [ -s "$MODELS/voices-v1.0.bin" ] || curl -sSLf -o "$MODELS/voices-v1.0.bin" "$K/voices-v1.0.bin"
  if [ ! -d "$MODELS/twemoji/package" ]; then
    mkdir -p "$MODELS/twemoji" && (cd "$MODELS/twemoji" && npm pack -q @twemoji/svg@15.0.0 > /dev/null && tar xzf twemoji-svg-15.0.0.tgz && rm twemoji-svg-15.0.0.tgz)
  fi
  ls -la "$MODELS" | head
fi

if [ "$PART" = writer ] || [ "$PART" = all ]; then
  if ! command -v ollama > /dev/null; then
    curl -fsSL https://ollama.com/install.sh -o /tmp/ollama-install.sh
    sh /tmp/ollama-install.sh > /tmp/ollama-install.txt 2>&1 || (tail -20 /tmp/ollama-install.txt; exit 1)
    tail -3 /tmp/ollama-install.txt
  fi
  sudo systemctl stop ollama 2>/dev/null || true
  mkdir -p "$HOME/.ollama/models"
  OLLAMA_MODELS="$HOME/.ollama/models" OLLAMA_KEEP_ALIVE=30m nohup ollama serve > /tmp/ollama.txt 2>&1 &
  for i in $(seq 1 30); do curl -s http://127.0.0.1:11434/api/tags > /dev/null && break; sleep 1; done
  OLLAMA_MODELS="$HOME/.ollama/models" ollama pull "${OLLAMA_MODEL:-qwen2.5:7b}" 2>&1 | tail -1
  # load it once so the first answer is quick
  curl -s http://127.0.0.1:11434/api/generate -d "{\"model\":\"${OLLAMA_MODEL:-qwen2.5:7b}\",\"prompt\":\"hi\",\"stream\":false,\"options\":{\"num_predict\":1}}" > /dev/null || true
fi
echo "took $(( $(date +%s) - t0 )) s"
df -h / | tail -1
