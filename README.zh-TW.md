# DirectLink · v0.2.0

[官方網站](https://liusawh-design.github.io/DirectLink/) · [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

在同一個可信任的區域網路，用手機或另一台電腦的瀏覽器觀看、操作 Windows 電腦。電腦自行提供配對頁面，畫面與輸入透過 WebRTC 直接傳輸，不需帳號或雲端中繼。

[下載 Windows x64 測試版（未簽署）](https://github.com/liusawh-design/DirectLink/releases/download/v0.2.0/DirectLink.exe) · [版本說明](https://github.com/liusawh-design/DirectLink/releases/tag/v0.2.0)

## 介面語言

電腦端預設使用 Windows 顯示語言，可在左下角切換。控制端預設使用瀏覽器語言，可在連線頁面右上角或連線中的頂端工具列切換。兩端可各自選擇，不影響權限。若允許本機儲存，系統會記住選擇。未支援的語言預設使用英文。

## 開始連線

1. 執行 DirectLink.exe，選擇與手機同網段的 IPv4 位址，按「開啟邀請」。127.0.0.1 僅供本機測試。
2. 手機掃描 QR Code，或在瀏覽器開啟畫面上的網址並輸入 8 位邀請碼。
3. 確認對方身分，核對雙方的 6 位確認碼。相符後在電腦選擇「僅觀看」或「允許控制」。請拒絕來路不明的要求。
4. 點按即為左鍵。右鍵或拖曳請先選工具，鍵盤可傳送短文字與常用按鍵。畫面寬度上限可選 854、1280 或 1920 像素，最高約 15 fps。
5. 使用完畢後中斷連線，再關閉邀請或程式。

預設等待時每 5 分鐘換碼，中斷時也會換碼。固定邀請碼可重複使用，直到換碼或關閉邀請。自動重連會啟用固定碼。意外斷線後，原頁面可在 60 秒內以相同 IP 和有效的暫時權杖恢復原權限。換碼即可取消。

## 限制與隱私

僅限可信任的私人網路。配對頁面與信令採用 HTTP，同網段的人可能竄改內容。請勿將 TCP 48620 對外開放。WebRTC 也會使用區域網路 UDP。允許控制會開放滑鼠和鍵盤，請先關閉敏感內容。本專案尚未通過獨立安全稽核。

僅支援 IPv4、Windows 主螢幕及單一連線。手機只能作為控制端。無外網穿透、無人值守、聲音或檔案傳輸。無法連線時請檢查網段、訪客網路隔離、防火牆及瀏覽器的 WebRTC 支援。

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
```

### 打包 Windows 執行檔

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install pyinstaller
python -m PyInstaller --windowed --onefile --name DirectLink --add-data "client.html;." --add-data "locales;locales" --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import pynput._util.win32 --collect-binaries av main.py
```

<details>
<summary>v0.1 畫面與範例資料</summary>

![Windows](screenshots/home.png)
![QR](screenshots/invite.png)
<img src="screenshots/mobile.png" width="320" alt="Mobile">

</details>

[MIT](LICENSE)
