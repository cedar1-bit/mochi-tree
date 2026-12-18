#!/usr/bin/env python3
"""
MochiTree 一键相框图片替换脚本
用法：
  1. 将 1~8 张自己的照片（jpg/jpeg/png/webp）放入本目录的 photos/ 文件夹
  2. 运行：python3 replace_photos.py
  3. 如需同时同步到个人网页仓库 cedar00-web/public/mochi-tree/，加参数 --sync-web
"""
import argparse
import base64
import io
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
PHOTOS_DIR = BASE_DIR / "photos"
INDEX_HTML = BASE_DIR / "index.html"
WEB_MOCHI_DIR = Path("/Users/a33/workspace/projects/cedar00-web/public/mochi-tree")

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
START_MARK = "/* PRESET_PHOTOS:START */"
END_MARK = "/* PRESET_PHOTOS:END */"


def encode_square_webp(path: Path, size: int = 512, quality: int = 84) -> str:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        im = im.crop((left, top, left + side, top + side))
        im = im.resize((size, size), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="WEBP", quality=quality, method=6)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/webp;base64,{b64}"


def collect_photos(photos_dir: Path) -> list[Path]:
    if not photos_dir.exists():
        return []
    files = [
        p for p in sorted(photos_dir.iterdir())
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS and not p.name.startswith(".")
    ]
    return files[:8]


def main() -> int:
    parser = argparse.ArgumentParser(description="批量替换 MochiTree 3D 相框图片")
    parser.add_argument("--size", type=int, default=512, help="输出边长（默认 512）")
    parser.add_argument("--quality", type=int, default=84, help="WebP 画质 1-100（默认 84）")
    parser.add_argument("--sync-web", action="store_true", help="同步 index.html 到 cedar00-web/public/mochi-tree/")
    args = parser.parse_args()

    photos = collect_photos(PHOTOS_DIR)
    if not photos:
        print(f"[ERROR] {PHOTOS_DIR} 中未找到图片文件（支持 jpg/png/webp）。", file=sys.stderr)
        return 1

    uris = []
    total_kb = 0.0
    for p in photos:
        uri = encode_square_webp(p, size=args.size, quality=args.quality)
        uris.append(uri)
        kb = len(uri) / 1024
        total_kb += kb
        print(f"  + {p.name} -> {kb:.1f} KB (WebP {args.size}x{args.size})")

    html = INDEX_HTML.read_text(encoding="utf-8")
    if START_MARK not in html or END_MARK not in html:
        print(f"[ERROR] {INDEX_HTML} 中缺少 {START_MARK} / {END_MARK} 标记。", file=sys.stderr)
        return 1

    replacement = f"{START_MARK}\n      const PRESET_PHOTO_URIS = {json.dumps(uris, ensure_ascii=False)};\n      {END_MARK}"
    pattern = re.compile(re.escape(START_MARK) + r"[\s\S]*?" + re.escape(END_MARK))
    new_html, count = pattern.subn(lambda _: replacement, html, count=1)
    if count != 1:
        print("[ERROR] 未能精准替换 PRESET_PHOTO_URIS 块。", file=sys.stderr)
        return 1

    INDEX_HTML.write_text(new_html, encoding="utf-8")
    print(f"[OK] 已写入 {len(uris)} 张相框图到 {INDEX_HTML}（内嵌总计 {total_kb:.1f} KB）。")

    if args.sync_web:
        WEB_MOCHI_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(INDEX_HTML, WEB_MOCHI_DIR / "index.html")
        print(f"[OK] 已同步到个人网页：{WEB_MOCHI_DIR / 'index.html'}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
