<h1 align="center">Orca Android · Tailscale</h1>

<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a></p>

<p align="center">
  <strong>Orca Android 非官方特性构建</strong><br>
  本项目由社区独立维护，与 Orca 和 Tailscale 官方均无关联。
</p>

<p align="center">
  通过内置的 Tailscale 连回电脑，在手机上继续 Claude Code 和 Codex 会话、查看代码改动、操作终端。<br>
  <sub>可与官方 Android 版并存</sub>
</p>

<p align="center">
  <a href="docs/build.md">构建 Android APK</a> &nbsp;·&nbsp;
  <a href="#配对">配对指南</a>
</p>

<p align="center">
  本项目只改动 Android 客户端。电脑端请直接使用官方的
  <a href="https://orca.dev/download">Orca 桌面版</a> 和
  <a href="https://tailscale.com/download">Tailscale 客户端</a>。
</p>

<p align="center">
  <img src="docs/orca-mobile.jpg" width="960" alt="Orca 桌面端正在运行的会话，以及手机上的工作区列表">
</p>

## 特性

- **内置 Tailscale**　Android 客户端通过 [tsnet](https://tailscale.com/kb/1244/tsnet) 在应用内接入 Tailscale，手机上原有的 VPN 可以继续使用。
- **按主机设置**　家里的台式机走 Tailscale，手边的笔记本走局域网。手机上的 Orca 只需登录一次，连接多台电脑时共用同一个 Tailscale 节点。
- **UDP 直连**　连接建立后，Tailscale 会持续尝试直连。即使一开始走的是中继，网络条件允许时也会自动切换到直连。

## 配对

**已配对的电脑**　打开「编辑主机」，启用「内置 Tailscale」，填入电脑的 Tailscale 地址并保存。

**首次配对**

1. 在电脑上登录 Tailscale，然后到官方版 Orca 的「设置 → 移动端」里找到配对二维码。
2. 在手机上打开本项目构建的 Orca，扫码或粘贴配对码，然后在确认页打开「内置 Tailscale」。
3. 输入电脑的 Tailscale IP 或完整的 MagicDNS 名称，沿用 Orca 的端口，例如 `100.80.90.10:6768`。
4. 点「登录 Tailscale」，加入电脑所在的网络。看到「已连接 tailnet」后，点「配对」。

如果你的网络启用了设备审批，首次登录后还需要管理员在 Tailscale 控制台批准这台设备。

在 Tailscale 的设备列表中，内置节点的名称来自 Android 设备名称。例如，`Pixel 9 Pro` 会显示为 `orca-pixel-9-pro`。读取不到设备名称时，Orca 会使用机型。修改设备名称后，完全退出并重新打开 Orca 即可更新。若已在 Tailscale 控制台手动命名，控制台会保留该名称。

## 连接与诊断

在主机的「连接日志」中，查看最近一条 `Built-in Tailscale peer path` 记录。

| 日志 | 连接路径 |
| --- | --- |
| `UDP direct` | 手机与电脑直接通信 |
| `Tailscale DERP relay` | 通过 Tailscale 的 DERP 服务器中继 |
| `Tailscale peer relay` | 通过同一 tailnet 中的另一台设备中继 |
| `Unknown` | 暂时无法确定 |

如果应用意外退出，重新打开后可在「设置 → 关于 → 查看崩溃诊断」里查看和分享报告。

## 源码与许可

[查看源码补丁](patches/) · [查看 Orca 和 Tailscale 版本](upstream.lock) · [构建 APK](docs/build.md)

[Orca](https://github.com/stablyai/orca) · [MIT 许可](licenses/Orca-MIT.txt)　　[Tailscale](https://github.com/tailscale/tailscale) · [BSD 3-Clause 许可](licenses/Tailscale-BSD-3-Clause.txt)

配图来自 [Orca 官方移动端介绍](https://github.com/stablyai/orca/blob/HEAD/docs/readme/README.zh-CN.md)。
