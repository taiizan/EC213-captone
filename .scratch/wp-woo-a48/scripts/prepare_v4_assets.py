#!/usr/bin/env python3
"""
Prepare optimized Hero & 7-Category images for Storefront v4.0
from Hinh_Anh_SanPham_Goc/ and Hinh_Anh_SanPham_ToiUu/ (strictly read-only on sources).
"""
import os
from PIL import Image, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GOC_DIR = os.path.join(ROOT, "Hinh_Anh_SanPham_Goc")
TOIUU_DIR = os.path.join(ROOT, "Hinh_Anh_SanPham_ToiUu")
OUT_IMG_DIR = os.path.join(ROOT, "wp-theme", "th-storefront-child", "assets", "images")
OUT_CAT_DIR = os.path.join(OUT_IMG_DIR, "categories")

WARM_BG = (243, 239, 234)  # #F3EFEA Porcelain-100

ASSETS = [
    # (source_path, dest_path, (width, height), mode)
    # Hero showcase slides (1200x800, full-bleed cover matching Slide 1)
    (
        os.path.join(GOC_DIR, "vong-tram-thien-nhien-khuc-mix-vang.png"),
        os.path.join(OUT_IMG_DIR, "hero-vong-tram.jpg"),
        (1200, 800),
        "cover",
    ),
    (
        os.path.join(GOC_DIR, "nhang-khong-tam-hop-go.png"),
        os.path.join(OUT_IMG_DIR, "hero-nhang-tram.jpg"),
        (1200, 800),
        "cover",
    ),
    # 7 Category cards (800x800 square, all from high-res >= 800px sources)
    (
        os.path.join(GOC_DIR, "vong-108-hat-mv01.png"),
        os.path.join(OUT_CAT_DIR, "cat-chuoi-hat-tram.jpg"),
        (800, 800),
        "contain",
    ),
    (
        os.path.join(GOC_DIR, "nhang-thap-do.png"),
        os.path.join(OUT_CAT_DIR, "cat-nhang-tram.jpg"),
        (800, 800),
        "contain",
    ),
    (
        os.path.join(TOIUU_DIR, "prod-14.jpg"),
        os.path.join(OUT_CAT_DIR, "cat-lu-xong-tram.jpg"),
        (800, 800),
        "cover",
    ),
    (
        os.path.join(TOIUU_DIR, "prod-25.jpg"),
        os.path.join(OUT_CAT_DIR, "cat-tu-dan-go-sua.jpg"),
        (800, 800),
        "cover",
    ),
    (
        os.path.join(TOIUU_DIR, "prod-34.jpg"),
        os.path.join(OUT_CAT_DIR, "cat-cay-canh-tram.jpg"),
        (800, 800),
        "cover",
    ),
    (
        os.path.join(TOIUU_DIR, "prod-37.jpg"),
        os.path.join(OUT_CAT_DIR, "cat-tuong-phat-tram.jpg"),
        (800, 800),
        "cover",
    ),
    (
        os.path.join(GOC_DIR, "tram-huong-mieng-tm01.jpg"),
        os.path.join(OUT_CAT_DIR, "cat-tram-hut-thuoc.jpg"),
        (800, 800),
        "cover",
    ),
]


def process_image(src: str, dst: str, size: tuple[int, int], mode: str) -> None:
    if not os.path.exists(src):
        raise FileNotFoundError(f"Missing source image: {src}")

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        if has_alpha and mode == "contain":
            rgba = im.convert("RGBA")
            # Trim transparent margins first so product fills frame nicely
            bbox = rgba.getbbox()
            if bbox:
                rgba = rgba.crop(bbox)
            canvas = Image.new("RGB", size, WARM_BG)
            pad_w = int(size[0] * 0.88)
            pad_h = int(size[1] * 0.88)
            rgba.thumbnail((pad_w, pad_h), Image.Resampling.LANCZOS)
            offset = ((size[0] - rgba.width) // 2, (size[1] - rgba.height) // 2)
            canvas.paste(rgba, offset, rgba)
            out = canvas
        else:
            if has_alpha:
                rgba = im.convert("RGBA")
                bg = Image.new("RGBA", rgba.size, WARM_BG + (255,))
                rgb = Image.alpha_composite(bg, rgba).convert("RGB")
            else:
                rgb = im.convert("RGB")
            if mode == "contain":
                out = ImageOps.pad(rgb, size, method=Image.Resampling.LANCZOS, color=WARM_BG)
            else:
                out = ImageOps.fit(rgb, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

        out.save(dst, format="JPEG", quality=92, optimize=True, progressive=True)


def main() -> None:
    print(f"Preparing {len(ASSETS)} optimized v4.0 images...")
    for src, dst, size, mode in ASSETS:
        process_image(src, dst, size, mode)
        kb = os.path.getsize(dst) / 1024.0
        with Image.open(dst) as chk:
            assert chk.size == size, f"Size mismatch for {dst}: {chk.size} != {size}"
        assert kb < 350.0, f"Image too large ({kb:.1f} KB): {dst}"
        print(f"  OK  {os.path.relpath(dst, ROOT)}  {size[0]}x{size[1]}  {kb:.1f} KB")
    print("All 9 v4.0 assets verified!")


if __name__ == "__main__":
    main()
