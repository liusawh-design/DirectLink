# DirectLink · v0.6.0

[官方網站](https://liusawh-design.github.io/DirectLink/) · [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

用手機瀏覽器操作 Windows 電腦。同一網路掃碼直連，不同網路使用一次性連結，每次跨網都須電腦端確認。

[下載 Windows x64 測試版（未簽署）](https://github.com/liusawh-design/DirectLink/releases/download/v0.6.0/DirectLink.exe) · [版本說明](https://github.com/liusawh-design/DirectLink/releases/tag/v0.6.0)

<a name="preview"></a>

### Tailscale · v0.6.0

跨網直連失敗時，可先讓兩端加入同一個可信任的 Tailscale 私網。選擇「跨網協助」→「Tailscale 備用」，私下傳送連結，在電腦核對 6 位確認碼後授權。這條路徑不依賴 GitHub Pages、ppng.io 或公用 STUN，用完請關閉邀請。

新增信令、公網位址與 TURN 中繼錯誤提示。備用模式需另裝並登入 Tailscale，未內建公共 TURN。不保證所有網路皆可連線。Windows x64 未簽署測試版。 [Tailscale](https://tailscale.com/download) · [WebRTC](INTERNET.md)

## 跨網協助 · 測試功能

結束舊版，開啟新版「跨網協助」→「建立跨網邀請」。私下傳送完整連結或掃碼。對方用系統瀏覽器要求連線。核對身分與雙方 6 位確認碼，再由電腦端選擇僅觀看或允許控制。中斷、拒絕或過期後需新連結，跨網不自動重連。

<img src="screenshots/v06/pc-zh-TW-wan.jpg" width="400" alt="跨網協助 · 測試功能 1"> <img src="screenshots/v06/pc-zh-TW-link.jpg" width="400" alt="跨網協助 · 測試功能 2">

固定碼和自動重連只適用於區域網路。跨網連結 5 分鐘內有效。

跨網需 GitHub Pages、ppng.io 與 Cloudflare STUN。對方與服務商可見 IP。連結含金鑰，請勿公開。未內建公共 TURN，不保證所有網路適用。Windows x64 未簽署測試版。 [TURN · WebRTC](INTERNET.md)

## 介面預覽

Windows 版重新排列了網路介面、邀請和連線記錄。8 位邀請碼每 4 位一組，6 位確認碼每 3 位一組。瀏覽器頂端顯示權限與中斷按鈕，底部集中放置觸控板、鍵盤與遙控器。

<img src="screenshots/v06/pc-zh-TW-home.jpg" width="400" alt="裝置首頁"> <img src="screenshots/v04/pc-zh-TW-confirm.jpg" width="400" alt="確認權限">

<img src="screenshots/v04/web-zh-TW-pair.jpg" width="156" alt="手機配對"> <img src="screenshots/v04/web-zh-TW-confirm.jpg" width="156" alt="確認碼"> <img src="screenshots/v04/web-zh-TW-remote.jpg" width="156" alt="遙控器"> <img src="screenshots/v04/web-zh-TW-keyboard.jpg" width="156" alt="鍵盤"> <img src="screenshots/v04/web-zh-TW-settings.jpg" width="156" alt="更多設定">

*使用範例裝置和模擬畫面，數字僅供示範。*

## 手機操作與授權

- 直接點按時，滑動放開不會補送點擊。雙指縮放，放大後單指平移。開啟「觸控板」後可滑動游標、輕觸點擊及雙指捲動，再按一次即可返回。
- 「滑鼠工具」提供右鍵、拖曳及捲動。「遙控器」可控制播放、暫停、音量與翻頁，實際效果取決於播放器及作用中視窗。文字超過 100 個字元時會保留原文並提醒分段。
- 在「更多」選擇自動畫質後，持續移動游標或捲動時寬度上限降至 854，停止後恢復至 1280。網路往返僅指控制通道的心跳時間。
- 電腦可收回控制並維持僅觀看。重新連線也只能觀看，如需控制請中斷後重新授權。電腦端提供網卡名稱、重新整理與連線排查。

## 介面語言

電腦端預設使用 Windows 顯示語言，可在左下角切換。控制端預設使用瀏覽器語言，可在連線頁面右上角或連線中的頂端工具列切換。兩端可各自選擇，不影響權限。若允許本機儲存，系統會記住選擇。未支援的語言預設使用英文。

## 區域網路連線

1. 執行 DirectLink.exe，選擇與手機同網段的 IPv4 位址，按「開啟邀請」。127.0.0.1 僅供本機測試。
2. 手機掃描 QR Code，或在瀏覽器開啟畫面上的網址並輸入 8 位邀請碼。
3. 確認對方身分，核對雙方的 6 位確認碼。相符後在電腦選擇「僅觀看」或「允許控制」。請拒絕來路不明的要求。
4. 點按即為左鍵。右鍵或拖曳請先選工具，鍵盤可傳送短文字與常用按鍵。畫面寬度上限可選 854、1280 或 1920 像素，最高約 15 fps。
5. 使用完畢後中斷連線，再關閉邀請或程式。

預設等待時每 5 分鐘換碼，中斷時也會換碼。固定邀請碼可重複使用，直到換碼或關閉邀請。自動重連會啟用固定碼。意外斷線後，原頁面可在 60 秒內以相同 IP 和有效的暫時權杖恢復原權限。換碼即可取消。

## 限制與隱私

區域網路連線 · 僅限可信任的私人網路。配對頁面與信令採用 HTTP，同網段的人可能竄改內容。請勿將 TCP 48620 對外開放。WebRTC 也會使用區域網路 UDP。允許控制會開放滑鼠和鍵盤，請先關閉敏感內容。本專案尚未通過獨立安全稽核。

僅支援 IPv4、Windows 主螢幕及單一連線。手機只能作為控制端。不支援無人值守、聲音或檔案傳輸。無法連線時請檢查網段、訪客網路隔離、防火牆及瀏覽器的 WebRTC 支援。

## 從原始碼執行

Python 3.12 + Tk · Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### 測試與啟動檢查

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe main.py --check
.\.venv\Scripts\python.exe check_desktop.py
```

### 打包 Windows 執行檔

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install pyinstaller
python -m PyInstaller --windowed --onefile --name DirectLink --icon DirectLink.ico --add-data "client.html;." --add-data "locales;locales" --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import pynput._util.win32 --collect-binaries av main.py
```

[MIT](LICENSE)
