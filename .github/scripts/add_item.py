import datetime
import html
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
ATTACHMENT_RE = re.compile(
    r"https://github\.com/user-attachments/(?:files/\d+/|assets/)[^\s)\]]+"
)


def parse_body(body):
    fields = {}
    current = None
    for line in body.splitlines():
        match = re.match(r"^###\s+(.+?)\s*$", line)
        if match:
            current = match.group(1)
            fields[current] = []
        elif current is not None:
            fields[current].append(line)
    return {key: "\n".join(lines).strip() for key, lines in fields.items()}


def first_attachment(text):
    match = ATTACHMENT_RE.search(text or "")
    return match.group(0) if match else None


def download(url, dest_dir):
    filename = urllib.parse.unquote(pathlib.PurePosixPath(urllib.parse.urlparse(url).path).name)
    filename = re.sub(r"[^A-Za-z0-9._-]", "_", filename) or "file"
    if "." not in filename:
        filename += ".bin"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / filename
    request = urllib.request.Request(url, headers={"User-Agent": "doldo-haifujo"})
    with urllib.request.urlopen(request) as response:
        dest.write_bytes(response.read())
    return dest


def size_text(path):
    size = path.stat().st_size
    if size < 1024:
        return f"{size}B"
    if size < 1024 * 1024:
        return f"{round(size / 1024)}KB"
    return f"{size / 1024 / 1024:.1f}MB"


def main():
    fields = parse_body(os.environ.get("ISSUE_BODY", ""))
    category = {"素材": "material", "コード": "code"}.get(fields.get("種類", ""))
    name = fields.get("名前", "").strip()
    slug = fields.get("URL名", "").strip().lower()
    description = fields.get("説明", "").strip()
    terms = fields.get("利用条件", "").strip()
    file_url = first_attachment(fields.get("配布ファイル", ""))
    image_url = first_attachment(fields.get("プレビュー画像", ""))

    if not category or not name or not description or not terms or not file_url:
        sys.exit("必須項目か配布ファイルが足りません")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        sys.exit("URL名は半角英数字とハイフンだけにしてください")

    items_path = ROOT / "items.json"
    items = json.loads(items_path.read_text(encoding="utf-8"))
    if any(item["slug"] == slug for item in items):
        sys.exit("そのURL名はもう使われています")

    file_path = download(file_url, ROOT / "files" / slug)
    image_rel = image_url

    today = datetime.date.today().isoformat()
    item = {
        "slug": slug,
        "category": category,
        "name": name,
        "description": description,
        "terms": terms,
        "updated": today,
        "format": f"{file_path.suffix.lstrip('.').upper() or 'ファイル'} {size_text(file_path)}",
        "url": f"items/{slug}.html",
        "downloadUrl": file_url,
        "image": image_rel,
    }
    items.append(item)
    items_path.write_text(
        json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    image_html = (
        f'<div class="preview"><img src="{html.escape(image_rel)}" alt=""></div>'
        if image_rel
        else ""
    )
    page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)}｜ドルドの配布所</title>
<meta name="description" content="{html.escape(description)}">
<style>
  *{{box-sizing:border-box}}
  body{{margin:0;color:#111;background:#fff;
    font-family:"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans JP","Yu Gothic UI",sans-serif;
    line-height:1.6;font-size:15px}}
  a{{color:#111;text-decoration:none}}
  a:hover{{text-decoration:underline}}
  .topbar{{border-bottom:1px solid #ddd}}
  .topbar-inner{{max-width:1040px;margin:0 auto;padding:12px 24px;
    display:flex;align-items:center;justify-content:space-between;gap:16px}}
  .logo{{font-size:18px;font-weight:bold;letter-spacing:.04em}}
  .topbar nav{{display:flex;gap:24px;font-size:14px}}
  main{{max-width:1040px;margin:0 auto;padding:32px 24px 80px}}
  .layout{{display:grid;grid-template-columns:1fr 360px;gap:40px;align-items:start}}
  .preview{{border:1px solid #ddd;border-radius:4px;background:#f5f5f5;
    aspect-ratio:1/1;display:grid;place-items:center;overflow:hidden}}
  .preview img{{width:100%;height:100%;object-fit:contain;image-rendering:pixelated}}
  h1{{font-size:24px;line-height:1.4;margin:0}}
  .meta{{color:#888;font-size:13px;margin:8px 0 0}}
  .price{{font-size:26px;font-weight:bold;margin:20px 0 0}}
  .dl{{display:block;margin:16px 0 0;padding:13px 24px;border-radius:8px;
    background:#175cd3;color:#fff;text-align:center;font-weight:bold;font-size:16px}}
  .dl:hover{{text-decoration:none;background:#124aab}}
  .shop-line{{margin:20px 0 0;padding-top:16px;border-top:1px solid #ddd;
    font-size:14px;color:#555}}
  h2{{font-size:18px;margin:48px 0 8px;padding-bottom:8px;border-bottom:1px solid #ddd}}
  footer{{border-top:1px solid #ddd}}
  .footer-inner{{max-width:1040px;margin:0 auto;padding:24px;color:#666;font-size:13px;
    display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}}
  @media (max-width:760px){{
    .layout{{grid-template-columns:1fr;gap:24px}}
    main{{padding:24px 16px 64px}}
    .topbar-inner{{padding:12px 16px}}
  }}
</style>
</head>
<body>
<div class="topbar">
  <div class="topbar-inner">
    <a class="logo" href="../">ドルドの配布所</a>
    <nav>
      <a href="../#material">素材</a>
      <a href="../#code">コード</a>
      <a href="https://x.com/doldo_x" target="_blank" rel="noopener">𝕏</a>
    </nav>
  </div>
</div>
<main>
<div class="layout">
<div>{image_html}</div>
<div>
<h1>{html.escape(name)}</h1>
<p class="meta">{html.escape(item["format"])}　{today}更新</p>
<p class="price">無料</p>
<a class="dl" href="{html.escape(item["downloadUrl"])}">ダウンロード</a>
<p class="shop-line">ドルドの配布所　<a href="https://x.com/doldo_x" target="_blank" rel="noopener">𝕏 @doldo_x</a></p>
</div>
</div>
<h2>説明</h2>
<p>{html.escape(description).replace(chr(10), "<br>")}</p>
<h2>利用条件</h2>
<p>{html.escape(terms).replace(chr(10), "<br>")}</p>
</main>
<footer>
  <div class="footer-inner">
    <span>ドルドの配布所</span>
    <span>再配布はしないでください。</span>
    <a href="https://x.com/doldo_x" target="_blank" rel="noopener">𝕏 @doldo_x</a>
  </div>
</footer>
</body>
</html>
"""
    page_path = ROOT / "items" / f"{slug}.html"
    page_path.parent.mkdir(parents=True, exist_ok=True)
    page_path.write_text(page, encoding="utf-8")
    pathlib.Path("/tmp/item-url.txt").write_text(
        f"https://doldo-haifujo.pages.dev/items/{slug}.html", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
