"""Prepare one Android build from all selected upstream changes. The build will replay it from scratch on a clean runner."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from replay import apply_patches, check

ORCA = "https://github.com/stablyai/orca.git"
TAILSCALE = "https://github.com/tailscale/tailscale.git"
MODULE = "mobile/modules/orca-tailscale/native"
PATCH = ROOT / "patches/0001-android-tsnet.patch"


def command(*args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def version(tag, prefix):
    match = re.fullmatch(re.escape(prefix) + r"(\d+)\.(\d+)\.(\d+)", tag)
    if match:
        return tuple(map(int, match.groups()))


def latest(repo, prefix, current):
    refs = command("git", "ls-remote", "--tags", repo, "refs/tags/" + prefix + "*")
    tags = {}
    for line in refs.splitlines():
        sha, ref = line.split()
        name = ref.removeprefix("refs/tags/").removesuffix("^{}")
        v = version(name, prefix)
        if v and (prefix != "v" or v[1] % 2 == 0):
            if ref.endswith("^{}") or v not in tags:
                tags[v] = (name, sha)
    old = version(current, prefix)
    check(tags and old in tags, f"Could not verify installed tag {current}")
    return tags[max(tags)]


def update_go(src, tag):
    # Only refresh the two new module files, preserving the original patch metadata.
    env = dict(os.environ, GOWORK="off", GOTOOLCHAIN="auto")
    for args in (["get", "tailscale.com@" + tag], ["mod", "tidy"], ["mod", "verify"]):
        subprocess.run(["go", *args], cwd=src / MODULE, env=env, check=True)
    patch = PATCH.read_text()
    for name in ("go.mod", "go.sum"):
        path = f"{MODULE}/{name}"
        command("git", "add", "--", path, cwd=src)
        diff = command("git", "diff", "--cached", "--full-index", "HEAD", "--", path, cwd=src)
        header = f"diff --git a/{path} b/{path}\n"
        check(diff.startswith(header + "new file mode 100644\n"), f"Unexpected {name} diff")
        start = patch.index(header)
        end = patch.index("\ndiff --git ", start)
        patch = patch[:start] + diff + patch[end:]
    PATCH.write_text(patch)


def prepare(lock, target, dry_run=False):
    sources = {
        "orca": (ORCA, "android-v", lock["orca"]["tag"]),
        "tailscale": (TAILSCALE, "v", lock["tailscale"]),
    }
    updates = {}
    versions = []
    for name, (repo, prefix, old) in sources.items():
        if target not in ("both", name):
            continue
        tag, sha = latest(repo, prefix, old)
        print(f"{name}: pinned {old}, latest stable {tag}", flush=True)
        versions.append(f"{name}: {old} → {tag}" if tag != old else f"{name}: {old} (unchanged)")
        if version(tag, prefix) > version(old, prefix):
            updates[name] = (tag, sha)

    # Make both versions available to the failure report even if patch replay fails.
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print("versions=" + ", ".join(versions), file=output)
    if not updates or dry_run:
        return False

    if "orca" in updates:
        tag, sha = updates["orca"]
        lock["orca"].update(tag=tag, commit=sha)
    if "tailscale" in updates:
        lock["tailscale"] = updates["tailscale"][0]
    return build_candidate(lock, refresh_go="tailscale" in updates)


def build_candidate(lock, *, refresh_go=False):
    lock["android"]["versionCode"] += 1
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "source"
        apply_patches(src, None, lock)
        if refresh_go:
            update_go(src, lock["tailscale"])
        lock["patchedTree"] = command("git", "write-tree", cwd=src)
    (ROOT / "upstream.lock").write_text(json.dumps(lock, indent=2) + "\n")
    return True


def rebuild(lock, requested_code):
    check(requested_code == lock["android"]["versionCode"] + 1,
          "Requested build must be the next Android versionCode")
    return build_candidate(lock)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["both", "orca", "tailscale", "pinned"])
    parser.add_argument("--check", action="store_true", help="Only query upstream tags")
    parser.add_argument("--code", type=int, help="Next build number for a pinned release")
    args = parser.parse_args()
    lock = json.loads((ROOT / "upstream.lock").read_text())
    if args.target == "pinned":
        check(not args.check, "A pinned rebuild requires an explicit release request")
        changed = rebuild(lock, args.code)
    else:
        changed = prepare(lock, args.target, args.check)
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print(f"changed={str(changed).lower()}", file=output)
