#!/usr/bin/env bash
set -euo pipefail

root=${LUX_DEPENDENCY_ROOT:-"$HOME/.local/share"}
files=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
whisper="$root/lux-stt/whisper.cpp"
voice="$root/lux-tts/voices"
whisper_revision=96ec4d9823e9d0211944172da35f9f29134af990
voice_revision=0e65c26a78e9a841beb05f417d0240aca74d38cb

verify_download() (
    url=$1
    target=$2
    digest=$3
    if [ -f "$target" ] && printf '%s  %s\n' "$digest" "$target" | sha256sum --status -c -; then
        return
    fi
    temp=$(mktemp "$target.XXXXXXXX")
    trap 'rm -f -- "$temp"' EXIT
    curl --fail --location --retry 3 --silent --show-error "$url" --output "$temp"
    printf '%s  %s\n' "$digest" "$temp" | sha256sum -c -
    mv -- "$temp" "$target"
)

mkdir -p "$root/lux-stt/models" "$voice"
if [ ! -e "$whisper" ]; then
    git clone --branch v1.9.6 --depth 1 https://github.com/ggml-org/whisper.cpp.git "$whisper"
fi
if [ "$(git -C "$whisper" rev-parse HEAD)" != "$whisper_revision" ]; then
    printf 'La copia de Whisper en %s no coincide con la versión de Lux.\n' "$whisper" >&2
    exit 1
fi
cmake -S "$whisper" -B "$whisper/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$whisper/build" --target whisper-cli -j 4
verify_download "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin" \
    "$root/lux-stt/models/ggml-base.bin" 60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe

python3 -m venv "$root/lux-tts/venv"
"$root/lux-tts/venv/bin/python" -m pip install -r "$files/piper-requirements.txt"
python3 -m venv --system-site-packages "$root/lux-os/voice-env"
"$root/lux-os/voice-env/bin/python" -m pip install -r "$files/voice-requirements.txt"
voice_url="https://huggingface.co/rhasspy/piper-voices/resolve/$voice_revision/es/es_ES/sharvard/medium"
verify_download "$voice_url/es_ES-sharvard-medium.onnx" \
    "$voice/es_ES-sharvard-medium.onnx" 234dc4cf0fdb53ccb76b9b2c4d7ef1330364762674c1b78c1b62d8608c528a54
verify_download "$voice_url/es_ES-sharvard-medium.onnx.json" \
    "$voice/es_ES-sharvard-medium.onnx.json" c3d92a576c2fb5ac5120c9feeb6dd09e6577a564e20c75b91981ee1ceb441a90
carl_url="https://huggingface.co/rhasspy/piper-voices/resolve/$voice_revision/es/es_ES/carlfm/x_low"
verify_download "$carl_url/es_ES-carlfm-x_low.onnx" "$voice/es_ES-carlfm-x_low.onnx" d69677323a907cd4963f42b29c20a98b5d6bfa7f3e64df339915e4650c00d125
verify_download "$carl_url/es_ES-carlfm-x_low.onnx.json" "$voice/es_ES-carlfm-x_low.onnx.json" d9bdfa9ff01eb2bc9e62e7d2593939d1e4c4d8eb7cf75f972731539d12399966
