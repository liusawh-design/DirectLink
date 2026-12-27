# DirectLink · 跨网协助 / Internet access

## Tailscale 备用连接 / Private fallback

在两端[安装并登录 Tailscale](https://tailscale.com/download)，只在同一个可信私网内使用。电脑打开「跨网协助」→「Tailscale 备用」，私发链接或让对方扫码。此模式通过私网 IP 提供 HTTP 配对页面，继续使用 WebRTC 传输画面和操作。双方核对 6 位确认码，电脑端手动授权。每 5 分钟更新等待中的邀请码，断开后轮换，关闭邀请后停止监听。固定码与自动恢复不适用于此模式。

此功能不会安装 Tailscale、添加设备、修改系统路由或防火墙。只有匹配 Tailscale 网卡且地址位于 100.64.0.0/10 的设备才会显示可用邀请。普通运营商共享地址不会被当作局域网。若无法连接，请检查两端在线状态、私网访问策略和浏览器的 WebRTC 支持。请勿为了连接而公开端口或把不信任的设备加入私网。

This optional path requires a separate Tailscale account and app on both endpoints. The host serves HTTP pairing on the detected Tailscale IPv4 address only. DirectLink uses no external signaling or public STUN on this path. [Tailscale may relay private traffic](https://tailscale.com/docs/reference/connection-types) when the underlying direct route is unavailable. Network policy and WebRTC support still apply. Tailscale is independent of this project. No public TURN bandwidth or availability guarantee is included.

Verification used a simulated adapter, loopback pairing, synthetic video, mock input and a separate local TURN fixture. A real two-device Tailscale session over different providers has not been verified.

## 手机和电脑不在同一网络

电脑保持开机，由可信的人在电脑旁确认。先关闭已有局域网邀请，在左栏选择「跨网协助」→「创建跨网邀请」。用手机扫码或通过可信渠道私发完整链接。手机使用系统浏览器打开，点击「请求连接」。核实身份和双方屏幕上的 6 位数字后，再选择「仅观看」或「允许控制」。号码不一致或来源不明时拒绝。

- 邀请等待时间为 5 分钟。成功收到请求后，建立连接和人工授权各有独立超时。拒绝、断开或失败后须重新邀请。无固定码、自动重连、无人值守或后台常驻。
- 邀请链接的 # 后包含房间标识和密钥。不要公开、转发到群聊或提交到日志。复制的链接可能保留在剪贴板历史与聊天记录中。示例截图使用无效的演示链接。
- 电脑不在公网监听 48620。局域网 HTTP 模式仍仅适用于可信私网。不要把端口转发到互联网，也不要关闭防火墙。
- 若手机打不开，请确认完整链接未被截断，用系统浏览器打开，检查能否访问 GitHub Pages。断开后重新生成链接。若长时间停在连接中，检查双方能否访问 ppng.io、UDP 是否可用，必要时配置自己的 TURN 服务。即使配置中继，也不保证适用所有网络。

## How it works

Start **Internet → Create invitation** on the Windows host. Open the private link on the other device, request access, verify the person and the six digits, then approve on the PC. Only one session is allowed. An unused invite expires after five minutes. Rejection or disconnect ends that invitation. Use a fresh link for each session.

The browser loads the static client from GitHub Pages. The invitation secret is in the URL fragment. The page removes the fragment from its current history entry after parsing it. Anyone with the link can request a session. Trust the client origin and your sharing channel. Never paste a link into a public issue or screenshot. Browser extensions, clipboard sync and chat archives can retain it.

[HTTPS Piping Server](https://github.com/nwtgck/piping-server) at ppng.io carries encrypted session descriptions. DirectLink uses AES-GCM with a random per-invite key, independent nonces and room/direction context. The screen and input use WebRTC. [Cloudflare STUN](https://developers.cloudflare.com/realtime/turn/) assists with address discovery. [ICE](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API/Connectivity) selects a working path. Providers may observe connection metadata such as IP addresses, request times and room paths. The other device receives network candidates. External services can be slow, unavailable or blocked. This beta has not had an independent security audit.

## TURN 配置 / Optional host relay

默认只尝试直连。没有附带公共 TURN 账号。若网络限制了直连，可在启动前向 Windows 主机进程提供以下三个环境变量。中继账号只交给主机使用，不放进链接、浏览器或仓库。服务商可能按流量计费。使用短期凭据，勿将密钥写入脚本或提交到 Git。

| Host environment variable | Value |
| --- | --- |
| DIRECTLINK_TURN_URL | 服务地址，例如 turns:relay.example.org:5349?transport=tcp |
| DIRECTLINK_TURN_USER | 中继服务分配的临时用户名 / temporary TURN username |
| DIRECTLINK_TURN_PASSWORD | 对应的临时凭据 / temporary TURN credential |

Configure all three variables before launching the host. The example hostname is a placeholder. The host gathers relay candidates alongside direct candidates. The browser still needs a working path to the relay. A TURN server cannot repair a blocked signaling service.

## Development

Use Python 3.12, the pinned dependencies, Edge and Playwright. Run these from the repository root. The local integration test uses synthetic frames and mock input. Only the optional public tests contact external signaling and STUN services.

~~~powershell
python build_client.py
python -m unittest -v
python check_desktop.py
python check_tailnet.py
python check_browser.py
python check_internet.py
# Optional, with external services
python check_internet.py --public
python check_internet.py --public --live
~~~

Regenerate docs/connect-v1.html after editing client.html or the browser translations. The v1 link format targets the official GitHub Pages client. For a fork, change PAGE in internet.py and deploy your own matching client. Internet sessions never require exposing the LAN listener.
