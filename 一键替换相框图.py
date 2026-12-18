#!/usr/bin/env python3
"""
将指定目录（或传入的图片路径）批量转换为 MochiTree 相框所需的 8 张 640x640 WebP，
并同步更新桌面版与 cedar00-web/public/mochi/photos/。

用法：
  python3 一键替换相框图.py /path/to/你的照片文件夹
  python3 一键替换相框图.py img1.jpg img2.png img3.webp
"""
import os
import sys
import shutil
from pathlib import Path
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent
OUT_DIRS = [
    BASE / "photos",
    Path("/Users/a33/workspace/projects/cedar00-web/public/mochi/photos"),
]
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp"}

def collect_images(args):
    files = []
    for a in args:
        p = Path(a).expanduser().resolve()
        if p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() in EXTS:
                    files.append(child)
        elif p.is_file() and p.suffix.lower() in EXTS:
            files.append(p)
    return files

def main():
    if len(sys.argv) < 2:
        print("请传入图片文件或文件夹路径，例如：python3 一键替换相框图.py ~/Downloads/我的照片")
        sys.exit(1)
    imgs = collect_images(sys.argv[1:])
    if not imgs:
        print("未找到有效图片文件（支持 jpg/jpeg/png/webp）")
        sys.exit(1)
    for out_dir in OUT_DIRS:
        if out_dir.parent.exists():
            out_dir.mkdir(parents=True, exist_ok=True)
    for idx in range(8):
        src = imgs[idx % len(imgs)]
        im = Image.open(src).convert("RGB")
        im = ImageOps.fit(im, (640, 640), method=Image.Resampling.LANCZOS, centering=(0.5, 0.28))
        for out_dir in OUT_DIRS:
            if out_dir.parent.exists():
                dst = out_dir / f"{idx + 1}.webp"
                im.save(dst, "WEBP", quality=88)
        print(f"[{idx + 1}/8] {src.name} -> photos/{idx + 1}.webp")
    print("完成！刷新浏览器或重新推送 GitHub Pages 即可生效。")

if __name__ == "__main__":
    main()
