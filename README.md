# DirectLink 直连

[官方网站](https://liusawh-design.github.io/DirectLink/) · [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

在同一可信局域网里，用手机或电脑浏览器查看、操作 Windows 电脑。无需注册账号，电脑自己提供配对页面，画面和输入通过 WebRTC 直接传输。

**v0.2.0 测试版** · 只支持局域网 IPv4，单主屏、单会话。手机作为控制端。暂不提供公网穿透、手机被控、文件传输、声音或无人值守。

[下载 Windows x64 测试版（未签名）](https://github.com/liusawh-design/DirectLink/releases/download/v0.2.0/DirectLink.exe) · [五语发布说明](https://github.com/liusawh-design/DirectLink/releases/tag/v0.2.0)

## 界面语言

电脑默认跟随 Windows 显示语言，手机或另一台电脑默认跟随浏览器语言。可在电脑左下角、浏览器连接页右上角或会话顶部独立切换。设备会在本地存储可用时记住选择。未支持的语言默认使用英语。

两端可以使用不同语言，核对同一组 6 位确认码。切换语言不会改变邀请码或已授予的权限。

<details>
<summary>电脑首页（v0.1 界面示例）</summary>

![电脑首页](screenshots/home.png)

</details>

## 快速开始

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

![v0.1 邀请页面，示例数据](screenshots/invite.png)

<details>
<summary>手机连接页预览（v0.1）</summary>

<img src="screenshots/mobile.png" width="320" alt="手机浏览器连接页示例">
</details>

## 使用边界

配对页面和信令使用 HTTP，不能防范同网段攻击者篡改页面。只在可信专用网络中对自己有权操作的设备使用。请勿将 TCP 48620 映射到公网。允许控制会开放当前桌面的鼠标和键盘，请先关闭敏感内容。项目尚未经过独立安全审计。

## 开发与测试

~~~powershell
.\.venv\Scripts\python.exe -m unittest -v
~~~

界面翻译位于 locales/*.json，语言匹配和浏览器页面加载逻辑位于 i18n.py。测试模拟输入和会话状态，不操作真实桌面。桌面窗口位于 main.py，WebRTC、授权和采集逻辑位于 core.py，浏览器控制页面位于 client.html。

[详细使用说明与 Windows 打包方法](使用说明.md)

## 许可证

[MIT](LICENSE)
