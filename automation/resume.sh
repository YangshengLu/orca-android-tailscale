#!/usr/bin/env bash
# A runner can stop after fast-forwarding main but before publishing its draft.
set -euo pipefail
version=$(jq -er '.orca.tag | ltrimstr("android-v")' upstream.lock)
code=$(jq -er '.android.versionCode' upstream.lock)
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ && $code =~ ^[0-9]+$ ]]
tag="v$version-$code"
apk="orca-tailscale-$version-$code.apk"
api="repos/$GITHUB_REPOSITORY/releases"
draft=$(gh api "$api?per_page=100" | jq -ce --arg tag "$tag" --arg sha "$GITHUB_SHA" '
  [.[] | select(.draft and .tag_name == $tag and .target_commitish == $sha
    and .author.login == "github-actions[bot]")] |
  if length > 1 then error("Multiple matching drafts") else .[0] // {} end')
if [[ $draft == '{}' ]]; then exit 0; fi

# Recheck the exact signed files on GitHub. Never publish unrelated or partial drafts.
id=$(jq -er '.id | numbers' <<<"$draft")
assets=("$apk" "$apk.sha256" licenses/*.txt)
mkdir signed
test "$(jq '.assets | length' <<<"$draft")" -eq "${#assets[@]}"
for path in "${assets[@]}"; do
  name=${path##*/}
  asset_id=$(jq -er --arg name "$name" '.assets[] | select(.name == $name and .state == "uploaded") | .id | numbers' <<<"$draft")
  gh api -H 'Accept: application/octet-stream' "$api/assets/$asset_id" > "signed/$name"
  if [[ $path == licenses/* ]]; then cmp "$path" "signed/$name"; fi
done
(cd signed && sha256sum "$apk" | cmp - "$apk.sha256")
"$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" "build-tools;$BUILD_TOOLS"
bash automation/check-release.sh
test "$(gh api "repos/$GITHUB_REPOSITORY/git/ref/heads/main" --jq .object.sha)" = "$GITHUB_SHA"
gh api "$api/$id" | jq -e --argjson original "$draft" '.draft and
  .tag_name == $original.tag_name and .target_commitish == $original.target_commitish and
  ([.assets[].id] | sort) == ([$original.assets[].id] | sort)'
gh api -X PATCH "$api/$id" -F draft=false -f make_latest=true --jq .html_url
