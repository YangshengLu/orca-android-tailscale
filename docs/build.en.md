# Build Orca for Android with Tailscale

[Project overview](../README.en.md) · [简体中文](build.md)

This guide covers the Android APK. On your computer, install the official [Orca desktop app](https://orca.dev/download) and [Tailscale client](https://tailscale.com/download).

## Get the source

On x86-64 Linux, install Git and Python 3, then run the following commands.

```sh
git clone https://github.com/YangshengLu/orca-android-tailscale.git
cd orca-android-tailscale
python3 scripts/replay.py --output source
```

The script creates `source/`, fetches the pinned Orca revision, applies the [patches](../patches/), and verifies the resulting source tree. See [upstream.lock](../upstream.lock) for the Orca and Tailscale versions, Android package name, and build number.

If you already have a local Orca checkout with the required tag, append `--local-upstream /path/to/orca` to the last command.

## Set up the toolchain

Install Node.js, pnpm, a JDK, Go, and OpenSSL. Use Android SDK Manager to install the SDK Platform, Build Tools, NDK, and CMake. Set `ANDROID_HOME` to your Android SDK directory.

Use the files in the checkout to find the tool versions for this build.

| Tool | Where to find the version |
| --- | --- |
| Node.js and JDK | `node-version` and `java-version` in `source/.github/workflows/mobile-android-release.yml` |
| pnpm | `packageManager` in `source/mobile/package.json` |
| Go | The `go` directive in `source/mobile/modules/orca-tailscale/native/go.mod`. Use the exact version required by `build-android.sh` in the same directory. |
| Android Build Tools | The path to `apksigner` in `source/mobile/scripts/build-tailscale-apk.sh` |

## Build and install

Run the build script from the root of the patch repository.

```sh
bash source/mobile/scripts/build-tailscale-apk.sh
```

The script prints the path to the signed APK in `artifacts/`. Transfer that file to your phone and open it to install the app.

If you have ADB installed and USB debugging enabled, you can install the same APK directly from Gradle’s output directory.

```sh
adb install -r source/mobile/android/app/build/outputs/apk/release/app-release.apk
```

**Back up your signing key and password.** The first build saves them in `.workspace/android/signing/`. For subsequent releases, keep the same package name and signing key and increase the build number. Android can then update the app in place and preserve existing pairings.

## Inspect the changes

The script stages the patches in the Git checkout under `source/`. To see a summary followed by the full diff, run the following commands.

```sh
git -C source diff --cached --stat
git -C source diff --cached
```

To verify the patches without keeping a checkout, run `python3 scripts/replay.py`. The script uses a temporary directory and removes it when it finishes. [GitHub Actions](../.github/workflows/verify.yml) runs the same check.

When distributing the APK, include the copyright and license notices required by [Orca](../licenses/Orca-MIT.txt), [Tailscale](../licenses/Tailscale-BSD-3-Clause.txt), and the other dependencies.
