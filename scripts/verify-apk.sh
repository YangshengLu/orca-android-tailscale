#!/usr/bin/env bash
set -euo pipefail

# Run from the patch repository root. The input directory contains one build.
dir=${1:?Specify the APK output directory}
tools="${ANDROID_HOME:?}/build-tools/${BUILD_TOOLS:?}"
shopt -s nullglob
apks=("$dir"/*.apk)
if (( ${#apks[@]} != 1 )); then
  echo "Expected exactly one APK under $dir" >&2
  exit 1
fi
apk=${apks[0]}
(cd "$dir" && sha256sum --check "$(basename "$apk").sha256")
"$tools/apksigner" verify --verbose --print-certs "$apk"
"$tools/zipalign" -c -P 16 4 "$apk"
python3 - "$tools/aapt" "$apk" <<'PY'
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

aapt, apk = sys.argv[1:]
lock = json.loads(Path("upstream.lock").read_text())
expected = {
    "name": lock["android"]["package"],
    "versionCode": str(lock["android"]["versionCode"]),
    "versionName": lock["orca"]["tag"].removeprefix("android-v"),
}
badging = subprocess.check_output([aapt, "dump", "badging", apk], text=True)
line = next(line for line in badging.splitlines() if line.startswith("package: "))
print(line)
fields = dict(re.findall(r"(\w+)='([^']*)'", line))
for key, value in expected.items():
    if fields.get(key) != value:
        raise SystemExit(f"Expected {key}={value}, got {fields.get(key)}")

with zipfile.ZipFile(apk) as archive:
    for entry in ("assets/index.android.bundle", "lib/arm64-v8a/liborca_tailnet.so",
                  "lib/x86_64/liborca_tailnet.so"):
        size = archive.getinfo(entry).file_size
        if size == 0:
            raise SystemExit(f"Empty APK entry: {entry}")
        print(f"{entry}: {size} bytes")
PY
