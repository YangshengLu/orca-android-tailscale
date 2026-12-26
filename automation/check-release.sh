#!/usr/bin/env bash
set -euo pipefail
# Public SHA-256 certificate fingerprint of the installed Android build.
expected=120c9d333fd91796e6b1a8509abe3af2a1ff2ecf1bcc541e56458133dfee7974
bash scripts/verify-apk.sh signed
actual=$("$ANDROID_HOME/build-tools/$BUILD_TOOLS/apksigner" verify --print-certs signed/*.apk |
  sed -n 's/.*certificate SHA-256 digest: //p')
if [[ "$actual" != "$expected" ]]; then
  echo "Signing certificate differs from the existing app" >&2
  exit 1
fi
