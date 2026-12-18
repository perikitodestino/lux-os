#!/usr/bin/env bash
# First installation only. Refuse to patch any installed runtime.
set -euo pipefail
umask 077
files=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root="$HOME/Lux"
cd "$files"
[[ "$files" == "$root/tmp/deployment/source-"*/deploy/pi5 ]]
[[ ! -L "$root/tmp/deployment/lock" ]]
exec 9>>"$root/tmp/deployment/lock"
flock -n 9
python3 -B - <<'PY'
from layout import initialize, current, ROOT, safe, require
initialize()
require(current() is None, "Runtime already active")
for name in ("runtime", "models", "assets/audio"):
    require(not any(safe(ROOT,name).iterdir()), f"Refusing to overwrite {name}")
PY
work=$(mktemp -d "$root/tmp/deployment/deps.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
export TMPDIR="$work" PIP_DISABLE_PIP_VERSION_CHECK=1
whisper_revision=96ec4d9823e9d0211944172da35f9f29134af990
voice_revision=0e65c26a78e9a841beb05f417d0240aca74d38cb
vision_revision=48b10fa505aeb51fbd127fc60a5c660040e823b7
if [[ ${1:-} == --from-legacy ]]; then
    old="$HOME/.local/share"
    python3 -B wheel_cache.py "$work/wheels"
    export PIP_FIND_LINKS="$work/wheels" PIP_NO_INDEX=1
    mkdir "$work/whisper"
    git -C "$old/lux-stt/whisper.cpp" archive "$whisper_revision" | tar -xf - -C "$work/whisper"
else
    git clone --branch v1.9.6 --depth 1 https://github.com/ggml-org/whisper.cpp.git "$work/whisper"
    [[ $(git -C "$work/whisper" rev-parse HEAD) == "$whisper_revision" ]]
fi

# Virtual environments have absolute shebangs. Build at their final paths.
environment() {
    local lock=$1 dir=$2
    shift 2
    python3 -m venv "$@" "$dir"
    "$dir/bin/python" -m pip install --only-binary=:all: --require-hashes -r "$files/$lock-requirements.txt"
    if [[ $lock == voice ]]; then
        # The distro exposes unrelated packages whose PyPI metadata is incomplete.
        "$dir/bin/python" -c 'import serial, websockets.asyncio.client; assert serial.VERSION == "3.5"'
    else
        "$dir/bin/python" -m pip check
    fi
}
environment build "$work/build"
environment voice "$root/runtime/python/voice" --system-site-packages
environment piper "$root/runtime/piper/venv"
environment opencv "$root/runtime/vision/opencv"
environment mediapipe "$root/runtime/vision/mediapipe"
cli="$root/runtime/whisper"
mkdir -p "$cli"/{bin,lib} "$root/models"/{piper,whisper,vision}
cmake="$work/build/bin/cmake"
"$cmake" -S "$work/whisper" -B "$work/out" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON '-DCMAKE_INSTALL_RPATH=$ORIGIN/../lib'
"$cmake" --build "$work/out" --target whisper-cli -j 3
cp "$work/out/bin/whisper-cli" "$cli/bin/"
cp -a "$work/out/bin/"*.so* "$cli/lib/"
"$cli/bin/whisper-cli" --help >/dev/null 2>&1
cd "$root"
if [[ ${1:-} == --from-legacy ]]; then
    cp "$old/lux-stt/models/ggml-base.bin" models/whisper/
    cp "$old/lux-tts/voices/"*.onnx{,.json} models/piper/
    cp "$old/lux-vision/models/"{face_detection_yunet_2023mar.onnx,hand_landmarker.task} models/vision/
    cp "$old/lux-media/test.mp3" assets/audio/speaker-test.mp3
else
    fetch() { curl --fail --location --retry 3 --silent --show-error "$1" -o "$2"; }
    fetch https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin models/whisper/ggml-base.bin
    for voice in sharvard-medium carlfm-x_low davefx-medium; do
        for ext in onnx onnx.json; do
            model="es_ES-$voice.$ext"
            fetch "https://huggingface.co/rhasspy/piper-voices/resolve/$voice_revision/es/es_ES/${voice%-*}/${voice#*-}/$model" "models/piper/$model"
        done
    done
    model=face_detection_yunet_2023mar.onnx
    fetch "https://media.githubusercontent.com/media/opencv/opencv_zoo/$vision_revision/models/face_detection_yunet/$model" "models/vision/$model"
    fetch https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task models/vision/hand_landmarker.task
    fetch https://incompetech.com/music/royalty-free/mp3-royaltyfree/Carefree.mp3 assets/audio/speaker-test.mp3
fi
python3 "$files/wake_assets.py"
sha256sum -c "$files/model-hashes.txt"
dpkg-query -W -f='${binary:Package}\t${Version}\n' > runtime/system-packages.tsv
