#!/usr/bin/env python3
"""Reconstruct the pinned Android source tree in a new directory."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def apply_patches(dest, upstream, lock):
    base = lock["orca"]
    check(re.fullmatch(r"android-v\d+\.\d+\.\d+", base["tag"]), "Invalid Android tag")
    check(base["repository"] == "https://github.com/stablyai/orca.git", "Unexpected upstream")
    patches = sorted((ROOT / "patches").glob("*.patch"))
    check(patches, "Missing patches")
    check(not dest.exists(), f"Refusing to overwrite {dest}")
    dest.mkdir(parents=True)

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(dest), "-c", "core.autocrlf=false", *args], text=True
        ).strip()

    git("init", "-q", "--object-format=sha1")
    url = upstream.resolve().as_uri() if upstream else base["repository"]
    git("fetch", "--quiet", "--no-tags", "--depth=1", url, "refs/tags/" + base["tag"])
    check(git("rev-parse", "FETCH_HEAD^{commit}") == base["commit"], "Upstream tag moved")
    git("checkout", "--quiet", "--detach", base["commit"])
    for number, patch in enumerate(patches, 1):
        check(patch.name.startswith(f"{number:04d}-"), f"Unexpected order: {patch.name}")
        print(f"Applying {patch.name}", flush=True)
        git("apply", "--index", "--whitespace=error", str(patch))
    # Upstream also bumps this value on each Android release. Keep our own sequence.
    path = dest / "mobile/app.json"
    text, count = re.subn(r'("versionCode"\s*:\s*)\d+',
                          lambda m: m[1] + str(lock["android"]["versionCode"]), path.read_text())
    check(count == 1, "Expected one Android versionCode")
    path.write_text(text)
    git("add", "mobile/app.json")


def replay(dest, upstream):
    lock = json.loads((ROOT / "upstream.lock").read_text())
    base = lock["orca"]
    apply_patches(dest, upstream, lock)
    tree = subprocess.check_output(["git", "-C", dest, "write-tree"], text=True).strip()
    check(tree == lock["patchedTree"], f"Unexpected source tree: {tree}")
    mobile = dest / "mobile"
    app = json.loads((mobile / "app.json").read_text())["expo"]
    check("android-v" + app["version"] == base["tag"], "Unexpected Orca version")
    check(app["android"]["versionCode"] == lock["android"]["versionCode"], "Wrong versionCode")
    config = (mobile / "app.config.js").read_text()
    check(f"package: '{lock['android']['package']}'" in config, "Wrong Android package")
    mod = (mobile / "modules/orca-tailscale/native/go.mod").read_text()
    check(re.search(r"^\s*tailscale\.com\s+" + re.escape(lock["tailscale"]) + r"$", mod, re.M),
          "Unexpected Tailscale version")
    print(f"Verified {base['tag']} / {lock['tailscale']} / tree {tree}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Keep the checkout in this new directory")
    parser.add_argument("--local-upstream", type=Path, help="Use an existing repo with the locked tag")
    args = parser.parse_args()
    if args.output:
        replay(args.output.resolve(), args.local_upstream)
    else:
        with tempfile.TemporaryDirectory(prefix="orca-replay-") as tmp:
            replay(Path(tmp) / "source", args.local_upstream)
