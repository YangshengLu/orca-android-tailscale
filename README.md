# Orca Android · Tailscale

在 Android 版 [Orca](https://github.com/stablyai/orca) 内嵌 [Tailscale tsnet](https://tailscale.com/kb/1244/tsnet)。按主机选择连接方式，只有启用此选项的 Orca 连接使用内置节点，不申请 Android 系统 VPN 槽位。每份应用安装共用一个节点身份。

这是独立维护的非官方补丁集。仓库只保存定制改动和重放工具。上游源码在验证或构建时获取。

| 组件 | 当前基线 |
| --- | --- |
| Orca | [android-v0.0.84](https://github.com/stablyai/orca/tree/1a03b6976ee3ee7cf7e5e4734f8ba368c700753f) |
| Tailscale | `tailscale.com v1.106.8` |
| Android | `dev.orca.app.tailscale` · versionCode 49 · API 24+ |

## 连接与诊断

1. 在配对确认页或编辑主机时，启用内置 Tailscale。填写电脑的 Tailscale IP 或 MagicDNS 名称和 Orca 端口。
2. 首次使用时完成 Tailscale 登录。若网络要求审批，请先批准新设备，再继续 Orca 配对。
3. 在连接日志里查看实际路径。只有 `UDP direct` 表示已确认 UDP 直连。网络条件不允许时可能通过 DERP 或 peer relay 中继。
4. 崩溃后可以在下次启动时查看并分享诊断。分享前请检查内容。

## 复现源码

需要 Git 和 Python 3.9+。在本仓库根目录执行以下命令。默认只在临时目录中验证，结束时自动清理。

```sh
python3 scripts/replay.py
```

要保留源码供审查或本地构建，指定一个尚不存在的目录。

```sh
python3 scripts/replay.py --output source
git -C source diff --cached --stat
```

有本地上游仓库时可以使用 `--local-upstream /path/to/orca`，该仓库须包含锁定的标签。脚本验证标签对应的 commit，依次将补丁应用到 Git 暂存区，核对完整 Git tree、Android 包名、构建号和 Go 模块版本。锁定值见 [upstream.lock](upstream.lock)。

| 补丁 | 内容 |
| --- | --- |
| 0001 | 内置 tsnet、Android 原生桥接、主机设置与独立包名 |
| 0002 | 拨号前确认连接方式、配对流程和崩溃诊断分享 |
| 0003 | 将 Tailscale 日志状态放入 Android 应用私有目录 |

## 本地构建

已验证的 Linux 工具链包括 Node.js 24.14.0、pnpm 12.18.0、JDK 21、Go 1.27.5、Android SDK 37、Build Tools 36.0.0 和 37.0.0、NDK 27.1.12297006、CMake 3.22.1。设置好 `ANDROID_HOME` 后，从本仓库根目录运行以下命令。

```sh
bash source/mobile/scripts/build-tailscale-apk.sh
```

脚本构建 ARM64 和 x86-64，输出到 `artifacts/`。首次运行会在 `.workspace/android/signing/` 生成本地签名和密码。请妥善保管，不要提交。使用不同证书构建的 APK 无法覆盖已有安装。

## 验证和维护

推送到 main、创建 PR 或手动触发时，GitHub Actions 只读验证补丁重放。该检查不接触签名密钥，不生成或发布 APK。更新基线时请在新分支审查上游变化，逐个解决补丁冲突，核对源码后再更新锁文件和测试结果。

## 上游许可

Orca 的原始版权与许可见 [MIT](licenses/Orca-MIT.txt)。Tailscale Go 模块在构建时下载，许可见 [BSD 3-Clause](licenses/Tailscale-BSD-3-Clause.txt)。分发二进制包时还需保留其他依赖要求的许可与声明。
