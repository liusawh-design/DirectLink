# DirectLink · v0.6.0

[Website](https://liusawh-design.github.io/DirectLink/) · [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Control Windows from a browser. Scan on a trusted LAN or share a one-time link across networks. Approve each internet session on the PC.

[Download for Windows x64 (unsigned beta)](https://github.com/liusawh-design/DirectLink/releases/download/v0.6.0/DirectLink.exe) · [Release notes](https://github.com/liusawh-design/DirectLink/releases/tag/v0.6.0)

<a name="preview"></a>

### Tailscale · v0.6.0

If direct access fails, join the same trusted Tailscale network on both devices. Choose Internet → Use Tailscale, privately share the link and verify the six digits before approving on the PC. This path does not require GitHub Pages, ppng.io or public STUN. Stop inviting when done.

New signaling, public candidate and TURN diagnostics. The fallback needs a separate Tailscale installation and sign-in. No public TURN relay is bundled. Connectivity varies. Unsigned Windows x64 beta. [Tailscale](https://tailscale.com/download) · [WebRTC](INTERNET.md)

## Internet access · beta

Quit the old app. Choose Internet → Create invitation on the PC. Send the entire link privately or scan the QR code. Request access in a system browser. Verify identity and compare all six digits before selecting View only or Allow control. Rejection, expiry or disconnect requires a fresh link. No internet auto-reconnect.

<img src="screenshots/v06/pc-en-wan.jpg" width="400" alt="Internet access · beta 1"> <img src="screenshots/v06/pc-en-link.jpg" width="400" alt="Internet access · beta 2">

Reusable codes and automatic recovery apply only to LAN sessions. Internet links expire in five minutes.

Requires GitHub Pages, ppng.io and Cloudflare STUN. The peer and providers can see IP addresses. The link contains a secret. Keep it private. No shared TURN relay is bundled. Connectivity varies. Unsigned Windows x64 beta. [TURN · WebRTC](INTERNET.md)

## Preview

The Windows app separates network selection, invitations and history. Read the invitation code in two groups of four and compare the confirmation code in two groups of three. In the browser, permissions and Disconnect stay at the top, with trackpad, keyboard and remote controls at the bottom.

<img src="screenshots/v06/pc-en-home.jpg" width="400" alt="This device"> <img src="screenshots/v04/pc-en-confirm.jpg" width="400" alt="Approval">

<img src="screenshots/v04/web-en-pair.jpg" width="156" alt="Pairing"> <img src="screenshots/v04/web-en-confirm.jpg" width="156" alt="Confirmation"> <img src="screenshots/v04/web-en-remote.jpg" width="156" alt="Remote"> <img src="screenshots/v04/web-en-keyboard.jpg" width="156" alt="Keyboard"> <img src="screenshots/v04/web-en-settings.jpg" width="156" alt="More">

*Screenshots use sample device data and a simulated stream. All codes are examples.*

## Phone controls and permissions

- In direct mode, swipes no longer click on release. Pinch to zoom and pan with one finger. Toggle Trackpad to slide the pointer, tap to click and scroll with two fingers.
- Open Mouse for right-click, drag and scroll. Remote sends media, volume and page keys to the PC. Playback depends on the player, and page keys go to the active window. Text longer than 100 characters stays in the editor for splitting.
- More contains language, full screen and quality. Optional Auto lowers the width cap to 854 during sustained pointer movement or scrolling, then restores 1280. Network RTT measures only the control heartbeat.
- The PC can revoke control without ending screen sharing. Recovery stays view-only until a new session is explicitly approved. The host lists adapter names and offers refresh and connection help.

## Language

The host follows the Windows display language. The client follows the browser language. Change either independently in the lower-left corner of the desktop app or at the top of the browser page, even during a session. Your choice is remembered locally when storage is available. Unsupported languages fall back to English.

## LAN connection

1. Run DirectLink.exe on the host. Select the IPv4 address on the same subnet as the phone. Use 127.0.0.1 only for local tests. Select **Start invitation**.
2. Scan the QR code or open the displayed address in a browser and enter the 8-digit code.
3. Verify the other person’s identity and compare the 6-digit codes. If both match, choose **View only** or **Allow control** on the PC. Decline unfamiliar requests.
4. Tap to click. For a right-click or drag, choose the tool first. The keyboard sends short text and common keys. Choose a maximum width of 854, 1280 or 1920 pixels at up to 15 fps.
5. Disconnect, then stop inviting or close the host app.

An unused code rotates every 5 minutes by default and changes on disconnect. A reusable code lasts until replaced or closed. Auto-reconnect enables code reuse. After an unexpected drop, the same page can recover prior access for 60 seconds with the same IP and valid temporary token. Change the code to cancel recovery.

## Limits and privacy

LAN connection · Trusted private LAN only. The pairing page and signaling use HTTP and can be tampered with on the network. Never expose TCP 48620 to the internet. WebRTC also uses local UDP. Control grants access to the current mouse and keyboard. Close sensitive content first. No independent security audit has been performed.

One Windows primary display, one session, IPv4 only. Phones are clients only. No unattended access, audio or file transfer. If pairing fails, check the subnet, guest network isolation, firewall rules and browser WebRTC support.

## Run from source

Python 3.12 + Tk · Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### Tests and startup check

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe main.py --check
.\.venv\Scripts\python.exe check_desktop.py
```

### Build a Windows executable

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install pyinstaller
python -m PyInstaller --windowed --onefile --name DirectLink --icon DirectLink.ico --add-data "client.html;." --add-data "locales;locales" --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import pynput._util.win32 --collect-binaries av main.py
```

[MIT](LICENSE)
