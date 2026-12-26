# 构建内置 Tailscale 的 Orca Android 客户端

[返回项目首页](../README.md) · [English](build.en.md)

本指南只构建 Android APK。电脑端直接使用官方的 [Orca 桌面版](https://orca.dev/download) 和 [Tailscale 客户端](https://tailscale.com/download)。

## 获取源码

在 Linux x86-64 上安装 Git 和 Python 3，然后运行以下命令。

```sh
git clone https://github.com/YangshengLu/orca-android-tailscale.git
cd orca-android-tailscale
python3 scripts/replay.py --output source
```

脚本会把 Orca 源码下载到新建的 `source/` 目录，应用[补丁](../patches/)并校验结果。Orca 和 Tailscale 的版本、Android 包名和构建号都可以在 [upstream.lock](../upstream.lock) 里查到。

如果本地已有包含对应标签的 Orca 仓库，可以在最后一条命令后加上 `--local-upstream /path/to/orca`。

## 准备构建环境

安装 Node.js、pnpm、JDK、Go 和 OpenSSL。通过 Android SDK Manager 安装 SDK Platform、Build Tools、NDK 和 CMake，再把 `ANDROID_HOME` 指向 Android SDK 目录。

要确定工具版本，可以直接查刚下载的源码。

| 工具 | 版本参考 |
| --- | --- |
| Node.js、JDK | `source/.github/workflows/mobile-android-release.yml` 中的 `node-version` 和 `java-version` |
| pnpm | `source/mobile/package.json` 中的 `packageManager` |
| Go | `source/mobile/modules/orca-tailscale/native/go.mod` 中的 `go` 指令，需与原生构建脚本要求的版本一致 |
| Android Build Tools | `source/mobile/scripts/build-tailscale-apk.sh` 中的 `apksigner` 路径 |

## 编译和安装

在仓库根目录运行构建脚本。

```sh
bash source/mobile/scripts/build-tailscale-apk.sh
```

构建完成后，脚本会打印 `artifacts/` 下生成的 APK 路径。把这个文件传到手机上，点开即可安装。

如果手机已开启 USB 调试，也可以直接安装 Gradle 生成的同一份 APK。

```sh
adb install -r source/mobile/android/app/build/outputs/apk/release/app-release.apk
```

**请备份签名密钥和密码。** 首次构建时，脚本会把它们保存在 `.workspace/android/signing/`。以后发布新版本时，沿用相同的包名和签名，并递增构建号，用户就可以覆盖安装并保留配对记录。

## 查看改动

补丁应用后，改动都在 `source/` 的 Git 暂存区里。

```sh
git -C source diff --cached --stat
git -C source diff --cached
```

单独运行 `python3 scripts/replay.py` 可以在临时目录中验证补丁，结束后自动清理。[GitHub Actions](../.github/workflows/verify.yml) 也会执行这项检查。

分发 APK 时，请一并保留 [Orca](../licenses/Orca-MIT.txt)、[Tailscale](../licenses/Tailscale-BSD-3-Clause.txt) 及其他依赖要求的版权和许可声明。
