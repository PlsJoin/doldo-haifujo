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
  *{box-sizing:border-box}
  body{margin:0;color:#111;background:#fff;
    font-family:"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans JP","Yu Gothic UI",sans-serif;
    line-height:1.7;font-size:15px}
  header{background:#111;color:#fff}
  .header-inner{max-width:880px;margin:0 auto;padding:14px 20px;
    display:flex;align-items:center;justify-content:space-between;gap:16px}
  .site-name{font-size:17px;font-weight:bold;letter-spacing:.04em}
  .site-name a{color:#fff;text-decoration:none}
  nav{display:flex;gap:20px;font-size:14px}
  nav a{color:#ddd;text-decoration:none}
  main{max-width:880px;margin:0 auto;padding:40px 20px 72px}
  h1{font-size:30px;line-height:1.3;margin:0 0 8px}
  h2{font-size:18px;margin:40px 0 8px;padding-bottom:6px;border-bottom:2px solid #111}
  a{color:#175cd3}
  .meta{color:#666;font-size:13px;margin:0}
  .dl{display:inline-block;margin:20px 0 4px;padding:11px 26px;border-radius:8px;
    background:#175cd3;color:#fff;text-decoration:none;font-weight:bold}
  .preview{border:1px solid #ddd;border-radius:4px;background:#f6f6f6;
    padding:20px;text-align:center;margin:24px 0}
  .preview img{max-width:100%;image-rendering:pixelated}
  footer{background:#111;color:#ccc}
  .footer-inner{max-width:880px;margin:0 auto;padding:28px 20px;font-size:13px}
  .footer-inner p{margin:4px 0}
  .footer-inner a{color:#fff}
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <div class="site-name"><a href="../">ドルドの配布所</a></div>
    <nav>
      <a href="../#material">素材</a>
      <a href="../#code">コード</a>
      <a href="https://x.com/doldo_x" target="_blank" rel="noopener">X</a>
    </nav>
  </div>
</header>
<main>
<h1>{html.escape(name)}</h1>
<p class="meta">{today}更新 / {html.escape(item["format"])}</p>
{image_html}
<p>{html.escape(description).replace(chr(10), "<br>")}</p>
<p><a class="dl" href="{html.escape(item["downloadUrl"])}">ダウンロード</a></p>
<h2>利用条件</h2>
<p>{html.escape(terms).replace(chr(10), "<br>")}</p>
</main>
<footer>
  <div class="footer-inner">
    <p><strong style="color:#fff">ドルドの配布所</strong></p>
    <p>再配布はしないでください。</p>
    <p><a href="https://x.com/doldo_x" target="_blank" rel="noopener">X（@doldo_x）</a></p>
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
