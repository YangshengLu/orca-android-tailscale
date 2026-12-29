<h1 align="center">Orca Android · Tailscale</h1>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<p align="center">
  <strong>An unofficial build of Orca for Android with Tailscale built in</strong><br>
  This community project is independent of both Orca and Tailscale.
</p>

<p align="center">
  Pick up your Claude Code or Codex session on your phone, review a diff, or run a command on your computer.<br>
  <sub>You can install this build alongside the official Orca app.</sub>
</p>

<p align="center">
  <a href="docs/build.en.md">Build the APK</a> &nbsp;·&nbsp;
  <a href="#pairing">Pair your phone</a>
</p>

<p align="center">
  This project customizes only the Android app. On your computer, use the official
  <a href="https://orca.dev/download">Orca desktop app</a> and
  <a href="https://tailscale.com/download">Tailscale client</a>.
</p>

<p align="center">
  <img src="docs/orca-mobile.jpg" width="960" alt="An active Orca session on the desktop and the workspace list on a phone">
</p>

## Features

- **Keep your VPN running.** Orca uses [tsnet](https://tailscale.com/kb/1244/tsnet) to connect to Tailscale inside the app, leaving Android’s VPN connection available for other apps.
- **Choose how to reach each computer.** Connect to your home desktop over Tailscale and a nearby laptop over your local network. Sign in once on your phone. All Tailscale connections in Orca share a single node.
- **Connect directly over UDP.** If a session starts on a relay, Tailscale keeps looking for a direct path and switches as soon as one becomes available.

## Pairing

**Already paired in this app?** Open **Edit computer**, turn on **Built-in Tailscale**, enter the computer’s Tailscale address, and save.

**Pairing for the first time**

1. On your computer, sign in to Tailscale. Open **Settings → Mobile** in Orca to find the pairing QR code.
2. On your phone, open this build of Orca. Scan the QR code or paste the pairing code, then turn on **Built-in Tailscale** on the confirmation screen.
3. Enter the computer’s Tailscale IP address or full MagicDNS name. Keep the port shown by Orca. For example, the address might be `100.80.90.10:6768`.
4. Tap **Sign in to Tailscale** and join the same Tailscale network (tailnet) as your computer. If your tailnet requires device approval, ask an admin to approve the new node in the Tailscale admin console.
5. When you see **Tailnet connected**, tap **Pair**.

The built-in node uses your Android device name in Tailscale. For example, `Pixel 9 Pro` appears as `orca-pixel-9-pro`. Orca falls back to the device model if it can't read the name. After renaming your device, close Orca completely and reopen it. A name you set manually in the Tailscale admin console takes precedence.

## Connection details and diagnostics

Open the computer’s **Connection log** and look for the latest `Built-in Tailscale peer path` entry.

| Log entry | How your phone reaches the computer |
| --- | --- |
| `UDP direct` | Directly over UDP |
| `Tailscale DERP relay` | Through a Tailscale DERP server |
| `Tailscale peer relay` | Through another device on your tailnet |
| `Unknown` | The connection path is still unknown |

If the app crashes, reopen it and go to **Settings → About → View crash diagnostics** to review or share the report.

## Source and licenses

[Browse patches](patches/) · [Orca and Tailscale versions](upstream.lock) · [Build the APK](docs/build.en.md)

[Orca](https://github.com/stablyai/orca) · [MIT](licenses/Orca-MIT.txt) &nbsp;·&nbsp; [Tailscale](https://github.com/tailscale/tailscale) · [BSD 3-Clause](licenses/Tailscale-BSD-3-Clause.txt)

Image from the [Orca project](https://github.com/stablyai/orca#features).
