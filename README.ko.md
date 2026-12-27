# DirectLink · v0.6.0

[공식 웹사이트](https://liusawh-design.github.io/DirectLink/) · [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

휴대폰 브라우저에서 Windows를 제어하세요. 같은 LAN에서는 QR 코드로, 다른 네트워크에서는 일회용 링크로 연결하고 매번 PC에서 승인합니다.

[Windows x64 다운로드 (서명되지 않은 베타 버전)](https://github.com/liusawh-design/DirectLink/releases/download/v0.6.0/DirectLink.exe) · [릴리스 노트](https://github.com/liusawh-design/DirectLink/releases/tag/v0.6.0)

<a name="preview"></a>

### Tailscale · v0.6.0

직접 연결이 안 되면 두 기기를 신뢰하는 동일한 Tailscale 네트워크에 연결하세요. ‘인터넷 지원’ → ‘Tailscale 연결’을 선택하고 링크를 비공개로 보낸 뒤 6자리 코드를 확인하여 PC에서 승인하세요. 이 방식은 GitHub Pages, ppng.io 또는 공용 STUN에 의존하지 않습니다. 사용 후 초대를 종료하세요.

시그널링, 공인 주소, TURN 진단 안내를 추가했습니다. 대체 연결은 Tailscale 설치 및 로그인이 필요합니다. 공용 TURN은 제공되지 않으며 모든 네트워크에서 연결을 보장하지 않습니다. 서명되지 않은 Windows x64 베타 버전입니다. [Tailscale](https://tailscale.com/download) · [WebRTC](INTERNET.md)

## 인터넷 지원 · 베타

이전 버전을 종료한 후 ‘인터넷 지원’ → ‘초대 만들기’를 선택하세요. 전체 링크를 비공개로 보내거나 QR 코드를 스캔하고 기본 브라우저에서 연결을 요청하세요. 신원과 6자리 코드를 대조한 후 PC에서 보기 전용 또는 제어를 허용하세요. 거절, 만료, 종료 후에는 새 링크가 필요하며 자동으로 재연결되지 않습니다.

<img src="screenshots/v06/pc-ko-wan.jpg" width="400" alt="인터넷 지원 · 베타 1"> <img src="screenshots/v06/pc-ko-link.jpg" width="400" alt="인터넷 지원 · 베타 2">

고정 코드와 자동 재연결은 LAN 전용입니다. 인터넷 링크는 5분간 유효합니다.

GitHub Pages, ppng.io, Cloudflare STUN을 이용하며 상대와 서비스에 IP가 표시됩니다. 링크에 키가 있으므로 공개하지 마세요. 공용 TURN은 제공되지 않으며 환경에 따라 연결되지 않을 수 있습니다. 서명되지 않은 Windows x64 베타 버전입니다. [TURN · WebRTC](INTERNET.md)

## 화면 미리보기

Windows 앱에서 네트워크 선택, 초대, 연결 기록을 정리했습니다. 8자리 초대 코드는 4자리씩, 6자리 확인 코드는 3자리씩 표시됩니다. 브라우저 상단에는 권한과 연결 끊기 버튼을, 하단에는 터치패드와 키보드, 리모컨을 배치했습니다.

<img src="screenshots/v06/pc-ko-home.jpg" width="400" alt="내 기기"> <img src="screenshots/v04/pc-ko-confirm.jpg" width="400" alt="권한 확인">

<img src="screenshots/v04/web-ko-pair.jpg" width="156" alt="페어링"> <img src="screenshots/v04/web-ko-confirm.jpg" width="156" alt="확인 코드"> <img src="screenshots/v04/web-ko-remote.jpg" width="156" alt="리모컨"> <img src="screenshots/v04/web-ko-keyboard.jpg" width="156" alt="키보드"> <img src="screenshots/v04/web-ko-settings.jpg" width="156" alt="더 보기">

*기기 정보와 코드는 예시이며 화면은 테스트용 영상입니다.*

## 휴대폰 조작 및 권한

- 직접 터치 모드에서 스와이프 후 손을 떼도 클릭되지 않습니다. 두 손가락으로 확대하고 한 손가락으로 이동하세요. 터치패드는 포인터 이동, 탭 클릭, 두 손가락 스크롤을 지원합니다.
- 마우스 메뉴에서 우클릭, 드래그, 스크롤을 선택하세요. 리모컨은 재생, 일시 정지, 음량 및 페이지 이동을 지원합니다. 동작은 플레이어와 활성 창에 따라 다릅니다. 100자를 초과한 텍스트는 전송하지 않고 보관합니다.
- 더 보기에서 자동 화질을 선택하면 포인터를 계속 움직이거나 스크롤할 때 최대 너비가 854로 낮아지고 멈추면 1280으로 돌아옵니다. 왕복 시간은 제어 채널의 응답 시간입니다.
- PC에서 제어 권한을 회수해도 보기 전용 공유가 유지됩니다. 재연결 후에도 보기 전용이며 제어하려면 새 연결을 승인해야 합니다. 어댑터 이름, 새로 고침 및 연결 도움말을 추가했습니다.

## 표시 언어

호스트는 Windows 표시 언어를, 접속 기기는 브라우저 언어를 따릅니다. 앱 왼쪽 아래 또는 브라우저 상단에서 연결 중에도 권한 변경 없이 각각 언어를 선택할 수 있습니다. 로컬 저장이 허용되면 선택한 언어가 유지됩니다. 지원하지 않는 언어는 영어로 표시됩니다.

## LAN 연결

1. DirectLink.exe를 실행하고 휴대폰과 같은 서브넷의 IPv4 주소를 선택한 뒤 ‘초대 시작’을 누릅니다. 127.0.0.1은 로컬 테스트 전용입니다.
2. QR 코드를 스캔하거나 브라우저에서 표시된 주소를 열고 8자리 초대 코드를 입력합니다.
3. 상대방의 신원을 확인하고 두 화면의 6자리 확인 코드를 대조하세요. 코드가 일치하면 PC에서 ‘보기 전용’ 또는 ‘제어 허용’을 선택합니다. 모르는 요청은 거절하세요.
4. 탭하면 왼쪽 클릭이 됩니다. 우클릭과 드래그는 먼저 해당 도구를 선택합니다. 키보드로 짧은 텍스트와 자주 쓰는 키를 보낼 수 있습니다. 최대 너비는 854, 1280, 1920픽셀 중 선택하며 최대 약 15 fps입니다.
5. 연결을 끊은 뒤 초대를 종료하거나 앱을 닫습니다.

기본 코드는 대기 중 5분마다, 그리고 연결을 끊을 때마다 바뀝니다. 고정 코드는 변경하거나 초대를 종료할 때까지 유지됩니다. 자동 재연결은 고정 코드를 사용합니다. 예기치 않게 연결이 끊기면 같은 페이지에서 동일한 IP와 유효한 임시 토큰으로 60초 내에 기존 권한을 복원할 수 있습니다. 코드를 변경하면 복원이 취소됩니다.

## 제한과 개인정보

LAN 연결 · 신뢰하는 사설 LAN에서만 사용하세요. 페어링 페이지와 시그널링은 HTTP를 사용하므로 동일 네트워크에서 변조될 수 있습니다. TCP 48620을 인터넷에 공개하지 마세요. WebRTC는 LAN 내 UDP도 사용합니다. 제어를 허용하면 마우스와 키보드를 사용할 수 있으므로 민감한 내용을 먼저 닫으세요. 독립적인 보안 감사를 받지 않았습니다.

IPv4, Windows 주 화면, 단일 세션만 지원합니다. 휴대폰은 제어하는 쪽으로만 사용할 수 있습니다. 무인 제어, 오디오, 파일 전송은 지원하지 않습니다. 연결 실패 시 서브넷, 게스트 Wi-Fi 격리, 방화벽 및 브라우저의 WebRTC 지원을 확인하세요.

## 소스에서 실행

Python 3.12 + Tk · Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### 테스트 및 시작 점검

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe main.py --check
.\.venv\Scripts\python.exe check_desktop.py
```

### Windows 실행 파일 빌드

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install pyinstaller
python -m PyInstaller --windowed --onefile --name DirectLink --icon DirectLink.ico --add-data "client.html;." --add-data "locales;locales" --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import pynput._util.win32 --collect-binaries av main.py
```

[MIT](LICENSE)
