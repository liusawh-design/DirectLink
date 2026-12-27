# DirectLink 直连

[官方网站](https://liusawh-design.github.io/DirectLink/) · [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

用手机浏览器操作 Windows 电脑。同一网络扫码直连，不同网络用一次性链接，每次跨网都需电脑端确认。

**v0.6.0 测试版** · 局域网使用 IPv4，单主屏、单会话。手机作为控制端。暂不提供手机被控、文件传输、声音或无人值守。

[下载 Windows x64 测试版（未签名）](https://github.com/liusawh-design/DirectLink/releases/download/v0.6.0/DirectLink.exe) · [五语发布说明](https://github.com/liusawh-design/DirectLink/releases/tag/v0.6.0)

<a name="preview"></a>

### Tailscale · v0.6.0

跨网直连失败时，可让两端先加入同一可信 Tailscale 私网。在电脑选择「跨网协助」→「Tailscale 备用」，将链接私发给对方，在电脑核对 6 位确认码后授权。此路径独立于 GitHub Pages、ppng.io 和公网 STUN，用完请关闭邀请。

新增信令、公网地址与 TURN 中继失败提示。备用模式需另装并登录 Tailscale，未内置公共 TURN。不保证所有网络连通。Windows x64 未签名测试版。 [Tailscale](https://tailscale.com/download) · [WebRTC](INTERNET.md)

## 跨网协助 · 测试功能

退出旧版，打开新版「跨网协助」→「创建跨网邀请」。私发完整链接或扫码。对方在系统浏览器点击「请求连接」。核实身份、对照双方 6 位确认码后，在电脑上选择「仅观看」或「允许控制」。断开、拒绝或过期后需要新链接，不提供跨网自动重连。

<img src="screenshots/v06/pc-zh-CN-wan.jpg" width="400" alt="跨网协助 · 测试功能 1"> <img src="screenshots/v06/pc-zh-CN-link.jpg" width="400" alt="跨网协助 · 测试功能 2">

固定邀请码和掉线重连选项仅适用于局域网。跨网使用 5 分钟一次性链接。

跨网依赖 GitHub Pages、ppng.io 和 Cloudflare STUN。对方及服务商可见 IP。链接含密钥，请勿公开。没有内置公共 TURN，不能保证所有网络可用。Windows x64 未签名测试版。 [TURN · WebRTC](INTERNET.md)

## 界面预览

Windows 端重新排列了网卡、邀请和连接记录。8 位邀请码分成两组四位，6 位确认码分成两组三位。浏览器把权限和断开放在顶部，底部集中放置触控板、键盘与遥控器。

<img src="screenshots/v06/pc-zh-CN-home.jpg" width="400" alt="设备首页"> <img src="screenshots/v04/pc-zh-CN-confirm.jpg" width="400" alt="核对权限">

<img src="screenshots/v04/web-zh-CN-pair.jpg" width="156" alt="手机配对"> <img src="screenshots/v04/web-zh-CN-confirm.jpg" width="156" alt="确认码"> <img src="screenshots/v04/web-zh-CN-remote.jpg" width="156" alt="遥控器"> <img src="screenshots/v04/web-zh-CN-keyboard.jpg" width="156" alt="键盘"> <img src="screenshots/v04/web-zh-CN-settings.jpg" width="156" alt="更多设置">

*示例设备与合成画面，数字仅用于演示。*

## 手机操作与授权

- 直接点按时，滑动不会在松手处补一次点击。双指缩放，放大后单指平移。开启「触控板」可在屏幕任意位置滑动移指针、轻触点击、双指滚动。再次点「触控板」返回直接点按。
- 「鼠标工具」提供右键、拖动和滚动。「遥控器」控制电脑播放、暂停、音量和翻页，具体响应取决于播放器和当前活动窗口。键盘输入超过 100 个字符会保留原文并提示分段。
- 「更多」中可选自动画质。连续移动指针或滚动时宽度上限降至 854，停下后恢复到 1280。默认仍为均衡档。网络往返仅指控制通道心跳耗时。
- 电脑可随时「收回控制」并保持仅观看。此后掉线只能恢复为仅观看，再次控制须断开并重新获准。电脑端有网卡名称、刷新和「手机连不上？」排查提示。

## 界面语言

电脑默认跟随 Windows 显示语言，手机或另一台电脑默认跟随浏览器语言。可在电脑左下角、浏览器连接页右上角或会话顶部的「更多」中独立切换。设备会在本地存储可用时记住选择。未支持的语言默认使用英语。

两端可以使用不同语言，核对同一组 6 位确认码。切换语言不会改变邀请码或已授予的权限。

## 局域网连接

可直接运行下载的 DirectLink.exe。也可以从源码启动。

需要 Python 3.12 和 Tk。以下命令适用于 Windows PowerShell。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

1. 选择与手机同网段的地址，点击「开启邀请」。
2. 手机扫码，或用浏览器打开电脑显示的地址并输入 8 位邀请码。
3. 核对双方的 6 位确认码，在电脑端选择「仅观看」或「允许控制」。
4. 使用完毕后点击「断开」，在电脑上关闭邀请。

| 连接选项 | 行为 |
| --- | --- |
| 默认 | 等待时 5 分钟换码，断开也会换码 |
| 固定邀请码 | 断开后保留原码，关闭邀请或手动换码后失效 |
| 掉线自动重连 | 同时启用固定码。原页面、相同 IP 和有效临时令牌可在意外掉线后 60 秒内恢复原权限 |

## 使用边界

局域网模式的配对页面和信令使用 HTTP，不能防范同网段攻击者篡改页面。只在可信专用网络中对自己有权操作的设备使用。请勿将 TCP 48620 映射到公网。允许控制会开放当前桌面的鼠标和键盘，请先关闭敏感内容。项目尚未经过独立安全审计。

## 开发与测试

~~~powershell
.\.venv\Scripts\python.exe -m unittest -v
~~~

界面翻译位于 locales/*.json，语言匹配和浏览器页面加载逻辑位于 i18n.py。测试模拟输入和会话状态，不操作真实桌面。桌面窗口位于 main.py，WebRTC、授权和采集逻辑位于 core.py，浏览器控制页面位于 client.html。

[详细使用说明与 Windows 打包方法](使用说明.md)

运行 python check_desktop.py 可检查五种语言在最小窗口下的导航、按钮和授权状态。使用示例数据，不监听端口。

可选交互测试需要本机 Edge 和 Playwright。使用独立测试环境执行 `python -m pip install playwright`，再运行 `python check_browser.py`。测试在 127.0.0.1:48735 建立真实 WebRTC 会话，使用模拟画面和键鼠。

## 许可证

[MIT](LICENSE)
