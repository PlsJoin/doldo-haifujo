# ドルドの配布所

素材・コード・便利アプリを置く静的サイトです。

## 物を追加する

`index.html` の `ITEMS` に1件追加します。

- `category`: `material`（素材）、`code`（コード）、`app`（便利アプリ）
- `actionLabel`: アプリは「開く」、素材とコードは「ダウンロード」
- `url`: アプリのURL、または配布ファイルのURL
- `terms`: 再配布の可否、クレジットの要否などを必ず書く
- `updated`: `YYYY-MM-DD`

小さい配布ファイルはこのフォルダ内に置けます。大きいZIPはGitHub Releasesなどに置き、`url` にそのダウンロードURLを書きます。

## 公開

Cloudflare Pagesにこのフォルダをそのまま公開できます。ビルドコマンドは不要で、出力先はフォルダ自体です。
