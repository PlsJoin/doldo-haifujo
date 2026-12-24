# ドルドの配布所

素材とコードを置く静的サイトです。

## 物を追加する

`index.html` の `ITEMS` に1件追加します。

- `category`: `material`（素材）、`code`（コード）
- `downloadUrl`: 配布ファイルのURL
- `format`: 形式と容量（例 PNG 16×16 / ZIP 2MB）
- `url`: 配布ページのURL
- `terms`: 再配布の可否、クレジットの要否などを必ず書く
- `updated`: `YYYY-MM-DD`

小さい配布ファイルはこのフォルダ内に置けます。大きいZIPはGitHub Releasesなどに置き、`url` にそのダウンロードURLを書きます。

## 公開

Cloudflare Pagesにこのフォルダをそのまま公開できます。ビルドコマンドは不要で、出力先はフォルダ自体です。
