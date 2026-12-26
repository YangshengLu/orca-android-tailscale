#!/usr/bin/env bash
# Only this job can write to the repository. It has no signing credentials.
set -euo pipefail
git config user.name YangshengLu
git config user.email 4264470+YangshengLu@users.noreply.github.com
code=$(jq -er '.android.versionCode' upstream.lock)
orca=$(jq -er '.orca.tag' upstream.lock)
tailscale=$(jq -er '.tailscale' upstream.lock)
[[ $code =~ ^[0-9]+$ && $orca =~ ^android-v[0-9]+\.[0-9]+\.[0-9]+$ && $tailscale =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]
version=${orca#android-v}
tag="v$version-$code"
title="Orca Android $version ($code) · Tailscale $tailscale"
apk="orca-tailscale-$version-$code.apk"
test -s "signed/$apk"
test -s "signed/$apk.sha256"
git fetch --no-tags origin main
test "$(git rev-parse FETCH_HEAD)" = "$GITHUB_SHA" || { echo 'main changed. Retry on the latest revision.' >&2; exit 1; }
test "$code" -eq "$(( $(git show HEAD:upstream.lock | jq -er '.android.versionCode') + 1 ))"
git add -- upstream.lock patches/0001-android-tsnet.patch
git diff --cached --check
# Reuse only an identical candidate from a previous attempt.
branch="updates/$tag-$(git write-tree | cut -c1-12)"
if git ls-remote --exit-code --heads origin "$branch" >/dev/null; then
  git fetch --no-tags origin "refs/heads/$branch"
  test "$(git rev-parse FETCH_HEAD^{tree})" = "$(git write-tree)"
  test "$(git show -s --format=%P FETCH_HEAD)" = "$GITHUB_SHA"
  test "$(git show -s --format='%an <%ae>' FETCH_HEAD)" = "YangshengLu <4264470+YangshengLu@users.noreply.github.com>"
  test "$(git show -s --format='%cn <%ce>' FETCH_HEAD)" = "YangshengLu <4264470+YangshengLu@users.noreply.github.com>"
  git restore --staged --worktree -- upstream.lock patches/0001-android-tsnet.patch
  git switch --detach FETCH_HEAD
else
  git commit -m "Update to $title"
  git push origin "HEAD:refs/heads/$branch"
fi
if [[ -z "$(gh pr list --base main --head "$branch" --state open --json number --jq '.[0].number // empty')" ]]; then
  gh pr create --head "$branch" --base main --title "$title" \
    --body "Verified by $GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID"
fi

# Prepare all assets before advancing main. A retry can resume an unpublished draft.
if gh release view "$tag" --json isDraft,targetCommitish > "$RUNNER_TEMP/draft.json" 2>/dev/null; then
  jq -e --arg sha "$(git rev-parse HEAD)" '.isDraft and .targetCommitish == $sha' "$RUNNER_TEMP/draft.json"
else
  gh release create "$tag" --draft --target "$(git rev-parse HEAD)" --title "$title" \
    --notes "Unofficial Android build of Orca $version with Tailscale $tailscale. Use the official desktop clients. See the repository for pairing instructions and licenses."
fi
gh release upload "$tag" "signed/$apk" "signed/$apk.sha256" licenses/*.txt --clobber
# Fast-forward only. The upgrade PR is merged with the configured author identity.
git push origin HEAD:refs/heads/main
for delay in 0 5 20; do
  sleep "$delay"
  if gh release edit "$tag" --draft=false --latest; then exit 0; fi
done
echo "Could not publish the prepared draft $tag" >&2
exit 1
