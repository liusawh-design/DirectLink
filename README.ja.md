# DirectLink · v0.3.0

[公式サイト](https://liusawh-design.github.io/DirectLink/) · [简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

信頼できる同一 LAN 内で、スマホや別のパソコンのブラウザーから Windows の画面を表示、操作できます。ホストがペアリングページを提供し、画面と入力は WebRTC で直接送信します。アカウントやクラウド中継は不要です。

[Windows x64 版をダウンロード（未署名のベータ版）](https://github.com/liusawh-design/DirectLink/releases/download/v0.3.0/DirectLink.exe) · [リリースノート](https://github.com/liusawh-design/DirectLink/releases/tag/v0.3.0)

## スマホ操作と権限

- 直接操作ではスワイプの終了時にクリックしません。ピンチで拡大し、指で表示位置を移動できます。「パッド」でカーソル移動、タップでクリック、2 本指でスクロールできます。
- 「マウス」で右クリック、ドラッグ、スクロールを選択します。「リモコン」は再生、一時停止、音量、ページ送りに対応します。動作はプレーヤーとアクティブな画面に依存します。100 文字を超える入力は送信せず保持します。
- 「その他」の自動画質では連続したカーソル移動やスクロール時に最大幅が 854 になり、停止後 1280 に戻ります。往復時間は制御チャネルの応答時間です。
- PC で操作権限を取り消しても閲覧は継続します。復元後も閲覧のみです。再度操作するには新しい接続の許可が必要です。ネットワーク名、更新、接続のヒントを追加しました。

## 表示言語

ホストは Windows の表示言語、接続側はブラウザーの言語に従います。アプリ左下またはブラウザー上部で、接続中も権限を変えずに個別に切り替えられます。ローカル保存が可能な場合は選択が記憶されます。未対応の言語では英語で表示されます。

## 接続方法

1. DirectLink.exe を実行し、スマホと同じサブネットの IPv4 アドレスを選んで「招待を開始」を押します。127.0.0.1 はローカルテスト専用です。
2. QR コードを読み取るか、ブラウザーで表示されたアドレスを開き、8 桁の招待コードを入力します。
3. 相手の身元を確認し、双方の 6 桁の確認コードを照合します。一致したらパソコンで「閲覧のみ」または「操作を許可」を選びます。心当たりのない接続は拒否してください。
4. タップで左クリックします。右クリックやドラッグは先にツールを選択します。キーボードから短い文字列やよく使うキーを送信できます。最大幅は 854、1280、1920 ピクセルから選択でき、最大約 15 fps です。
5. 切断したら、招待を終了するかアプリを閉じます。

通常は待機中に 5 分ごと、および切断時にコードを更新します。固定コードは再発行または招待終了まで有効です。自動再接続では固定コードを使用します。予期せぬ切断後、同じページ、同じ IP、有効な一時トークンがあれば 60 秒以内に元の権限を復元できます。コードの再発行で取り消せます。

## 制限とプライバシー

信頼できるプライベート LAN 専用です。ペアリングページとシグナリングは HTTP を使うため、同一ネットワーク上で改ざんされるおそれがあります。TCP 48620 をインターネットに公開しないでください。WebRTC は LAN 内の UDP も使います。操作を許可するとマウスとキーボードを使えるため、事前に機密情報を閉じてください。独立したセキュリティ監査は未実施です。

IPv4、Windows のメイン画面、同時接続 1 台のみ対応。スマホは操作側専用です。外部ネットワークからの接続、無人操作、音声、ファイル転送は非対応です。接続できない場合はサブネット、ゲスト Wi-Fi の端末間通信制限、ファイアウォール、WebRTC 対応状況を確認してください。

## ソースから実行

Python 3.12 + Tk · Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### テストと起動確認

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe main.py --check
```

### Windows 実行ファイルの作成

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install pyinstaller
python -m PyInstaller --windowed --onefile --name DirectLink --add-data "client.html;." --add-data "locales;locales" --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import pynput._util.win32 --collect-binaries av main.py
```

<details>
<summary>v0.1 の画面例</summary>

![Windows](screenshots/home.png)
![QR](screenshots/invite.png)
<img src="screenshots/mobile.png" width="320" alt="Mobile">

</details>

[MIT](LICENSE)
