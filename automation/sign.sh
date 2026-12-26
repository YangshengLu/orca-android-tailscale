#!/usr/bin/env bash
# Run only on a fresh signing runner. Never run Gradle or upstream code here.
set -euo pipefail
umask 077
: "${ANDROID_KEYSTORE_BASE64:?Configure the production environment signing key}"
: "${ANDROID_KEYSTORE_PASSWORD:?Configure the production environment password}"
tools="${ANDROID_HOME:?}/build-tools/${BUILD_TOOLS:?}"
keydir=$(mktemp -d "${RUNNER_TEMP:?}/sign.XXXXXXXX")
trap 'rm -rf -- "$keydir"' EXIT
printf '%s' "$ANDROID_KEYSTORE_BASE64" | base64 --decode > "$keydir/release.p12"
unset ANDROID_KEYSTORE_BASE64

shopt -s nullglob
inputs=(artifacts/*.apk)
[[ ${#inputs[@]} == 1 && -f ${inputs[0]} && ! -L ${inputs[0]} ]]
apk=${inputs[0]##*/}
[[ $apk =~ ^orca-tailscale-[0-9]+\.[0-9]+\.[0-9]+-[0-9]+\.apk$ ]]
mkdir signed
"$tools/apksigner" sign --ks "$keydir/release.p12" --ks-type PKCS12 \
  --ks-key-alias orca-tailscale --ks-pass env:ANDROID_KEYSTORE_PASSWORD \
  --key-pass env:ANDROID_KEYSTORE_PASSWORD --v4-signing-enabled false \
  --out "signed/$apk" "artifacts/$apk"
unset ANDROID_KEYSTORE_PASSWORD
(cd signed && sha256sum "$apk" > "$apk.sha256")
