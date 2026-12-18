#!/usr/bin/env python3
"""
将指定目录（或传入的图片路径）批量转换为 MochiTree 相框所需的 8 张 640x640 WebP，
自动更新桌面版 index.html 与 cedar00-web/public/mochi/ 的图片和引用列表。

用法：
  python3 一键替换相框图.py /path/to/你的拉花照片文件夹
  python3 一键替换相框图.py img1.jpg img2.png img3.webp
"""
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent
WEB_MOCHI = Path("/Users/a33/workspace/projects/cedar00-web/public/mochi")
TARGETS = [BASE] + ([WEB_MOCHI] if WEB_MOCHI.exists() else [])
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp"}


def collect_images(args):
    files = []
    for a in args:
        p = Path(a).expanduser().resolve()
        if p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() in EXTS and not child.name.startswith("."):
                    files.append(child)
        elif p.is_file() and p.suffix.lower() in EXTS:
            files.append(p)
    return files


def patch_default_urls(index_path: Path, urls: list[str]) -> bool:
    if not index_path.exists():
        return False
    html = index_path.read_text(encoding="utf-8")
    replacement = "const DEFAULT_PHOTO_URLS = " + json.dumps(urls, ensure_ascii=False, indent=8) + ";"
    new_html, n = re.subn(
        r"const DEFAULT_PHOTO_URLS\s*=\s*\[[\s\S]*?\];",
        lambda _: replacement,
        html,
        count=1,
    )
    if n == 1:
        index_path.write_text(new_html, encoding="utf-8")
        return True
    return False


def main():
    if len(sys.argv) < 2:
        print("请传入图片文件或文件夹路径，例如：python3 一键替换相框图.py ~/Downloads/我的拉花图")
        sys.exit(1)
    imgs = collect_images(sys.argv[1:])
    if not imgs:
        print("未找到有效图片文件（支持 jpg/jpeg/png/webp）")
        sys.exit(1)

    urls = [f"./photos/custom-{idx + 1}.webp" for idx in range(8)]
    for root in TARGETS:
        (root / "photos").mkdir(parents=True, exist_ok=True)

    for idx in range(8):
        src = imgs[idx % len(imgs)]
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        im = ImageOps.fit(im, (640, 640), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        for root in TARGETS:
            im.save(root / "photos" / f"custom-{idx + 1}.webp", "WEBP", quality=88)
        print(f"[{idx + 1}/8] {src.name} -> photos/custom-{idx + 1}.webp")

    for root in TARGETS:
        ok = patch_default_urls(root / "index.html", urls)
        print(f"[{'OK' if ok else 'WARN'}] 更新 {root / 'index.html'}")

    print("完成！刷新浏览器或重新推送 GitHub Pages / 个人网页即可生效。")


if __name__ == "__main__":
    main()
