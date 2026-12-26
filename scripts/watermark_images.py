#!/usr/bin/env python3
"""
Apply a rich, high-visibility luxury gold DECOON LIGHTS™ trademark watermark to catalogue images.

Idempotent: embeds an EXIF Software tag ("DECOON_WM_V2") inside each watermarked
WebP image so re-running the script safely skips already-watermarked images.
"""

import argparse
import concurrent.futures
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat

WATERMARK_TAG = "DECOON_WM_V2"
EXIF_SOFTWARE_TAG = 0x0131

SERIF_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
]

SANS_BOLD_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

SANS_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def find_font(candidates):
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


SERIF_FONT_PATH = find_font(SERIF_FONT_CANDIDATES)
SANS_BOLD_FONT_PATH = find_font(SANS_BOLD_FONT_CANDIDATES)
SANS_FONT_PATH = find_font(SANS_FONT_CANDIDATES)


def load_font(path, size):
    size = max(10, int(round(size)))
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def is_already_watermarked(img: Image.Image) -> bool:
    try:
        exif = img.getexif()
        if exif and str(exif.get(EXIF_SOFTWARE_TAG, "")).strip() == WATERMARK_TAG:
            return True
    except Exception:
        pass
    return False


def region_luminance(img_rgb: Image.Image, box) -> float:
    w, h = img_rgb.size
    x0 = max(0, min(w - 1, int(box[0])))
    y0 = max(0, min(h - 1, int(box[1])))
    x1 = max(x0 + 1, min(w, int(box[2])))
    y1 = max(y0 + 1, min(h, int(box[3])))
    crop = img_rgb.crop((x0, y0, x1, y1)).convert("L")
    return ImageStat.Stat(crop).mean[0]


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    xy,
    text: str,
    font,
    fill,
    tracking: float = 0.0,
    stroke_width: int = 0,
    stroke_fill=None,
):
    x, y = xy
    for ch in text:
        draw.text(
            (x, y),
            ch,
            font=font,
            fill=fill,
            stroke_width=stroke_width,
            stroke_fill=stroke_fill,
        )
        bbox = draw.textbbox((0, 0), ch, font=font)
        ch_w = bbox[2] - bbox[0]
        x += ch_w + tracking


def measure_tracked_text(draw: ImageDraw.ImageDraw, text: str, font, tracking: float = 0.0):
    total_w = 0.0
    max_h = 0
    for idx, ch in enumerate(text):
        bbox = draw.textbbox((0, 0), ch, font=font)
        total_w += (bbox[2] - bbox[0])
        if idx < len(text) - 1:
            total_w += tracking
        max_h = max(max_h, bbox[3] - bbox[1])
    return int(round(total_w)), int(round(max_h))


def apply_watermark(img: Image.Image) -> Image.Image:
    base = img.convert("RGBA")
    rgb = img.convert("RGB")
    w, h = base.size
    min_dim = min(w, h)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Visible luxury-gold anti-crop diagonal trademark across the center
    center_luma = region_luminance(rgb, (w * 0.2, h * 0.3, w * 0.8, h * 0.7))
    diag_text = "DECOON LIGHTS™"
    diag_font_size = max(18, min(int(w * 0.062), int(min_dim * 0.072), 56))
    diag_font = load_font(SERIF_FONT_PATH, diag_font_size)
    tracking = max(2.0, diag_font_size * 0.18)

    tmp_draw = ImageDraw.Draw(overlay)
    tw, th = measure_tracked_text(tmp_draw, diag_text, diag_font, tracking)

    if tw > w * 0.76:
        scale = (w * 0.76) / max(tw, 1)
        diag_font_size = max(14, int(diag_font_size * scale))
        diag_font = load_font(SERIF_FONT_PATH, diag_font_size)
        tracking = max(1.4, diag_font_size * 0.16)
        tw, th = measure_tracked_text(tmp_draw, diag_text, diag_font, tracking)

    pad = max(28, int(diag_font_size * 0.9))
    stamp = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(stamp)

    if center_luma < 145:
        # Vibrant champagne / royal gold on dark or rich interiors
        main_fill = (246, 198, 76, 118)
        stroke_fill = (20, 14, 4, 96)
        shadow_fill = (10, 7, 2, 118)
    else:
        # Rich burnished royal gold / deep bronze on light/white studio backdrops
        main_fill = (182, 118, 16, 116)
        stroke_fill = (255, 250, 236, 108)
        shadow_fill = (255, 248, 230, 110)

    shadow_off = max(2, int(round(diag_font_size * 0.055)))
    draw_tracked_text(sdraw, (pad + shadow_off, pad + shadow_off), diag_text, diag_font, shadow_fill, tracking)
    draw_tracked_text(
        sdraw,
        (pad, pad),
        diag_text,
        diag_font,
        main_fill,
        tracking,
        stroke_width=1,
        stroke_fill=stroke_fill,
    )

    angle = 24 if (h / max(w, 1)) < 1.65 else 34
    rotated = stamp.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    rw, rh = rotated.size

    if h / max(w, 1) > 1.85:
        for frac in (0.34, 0.66):
            cx = (w - rw) // 2
            cy = int(h * frac) - rh // 2
            overlay.alpha_composite(rotated, (cx, cy))
    else:
        cx = (w - rw) // 2
        cy = (h - rh) // 2
        overlay.alpha_composite(rotated, (cx, cy))

    # 2. High-contrast Warm Obsidian & Royal Gold trademark badge (bottom-right)
    corner_margin_x = max(10, int(w * 0.028))
    corner_margin_y = max(10, int(h * 0.024))
    odraw = ImageDraw.Draw(overlay)

    if w >= 520:
        brand_text = "DECOON LIGHTS™"
        site_text = "  ·  decoonlights.com"
        badge_font_size = max(12, min(int(w * 0.021), 19))
    else:
        brand_text = "DECOON LIGHTS™"
        site_text = ""
        badge_font_size = max(11, min(int(w * 0.033), 16))

    brand_font = load_font(SANS_BOLD_FONT_PATH, badge_font_size)
    site_font = load_font(SANS_FONT_PATH, max(10, int(badge_font_size * 0.92)))
    brand_tracking = max(0.8, badge_font_size * 0.07)

    bw, bh = measure_tracked_text(odraw, brand_text, brand_font, brand_tracking)
    if site_text:
        sbbox = odraw.textbbox((0, 0), site_text, font=site_font)
        sw = sbbox[2] - sbbox[0]
        sh = sbbox[3] - sbbox[1]
    else:
        sw, sh = 0, 0

    text_h = max(bh, sh)
    pad_x = max(10, int(badge_font_size * 0.72))
    pad_y = max(6, int(badge_font_size * 0.42))
    pill_w = bw + sw + pad_x * 2
    pill_h = text_h + pad_y * 2

    px1 = w - corner_margin_x
    py1 = h - corner_margin_y
    px0 = max(corner_margin_x, px1 - pill_w)
    py0 = max(corner_margin_y, py1 - pill_h)
    radius = max(8, pill_h // 2)

    # Translucent obsidian capsule with luminous royal-gold border
    odraw.rounded_rectangle(
        [px0, py0, px1, py1],
        radius=radius,
        fill=(18, 14, 10, 192),
        outline=(232, 184, 72, 235),
        width=max(1, int(badge_font_size >= 16) + 1),
    )

    tx = px0 + pad_x
    brand_top = odraw.textbbox((0, 0), "DECOON", font=brand_font)[1]
    ty = py0 + (pill_h - text_h) // 2 - brand_top
    draw_tracked_text(odraw, (tx, ty), brand_text, brand_font, (250, 208, 96, 252), brand_tracking)
    if site_text:
        site_top = odraw.textbbox((0, 0), "decoonlights.com", font=site_font)[1]
        sy_text = py0 + (pill_h - sh) // 2 - site_top
        odraw.text((tx + bw, sy_text), site_text, font=site_font, fill=(246, 240, 228, 232))

    result = Image.alpha_composite(base, overlay).convert("RGB")
    return result


def process_one(path_str: str, force: bool = False, quality: int = 86):
    path = Path(path_str)
    try:
        with Image.open(path) as img:
            if not force and is_already_watermarked(img):
                return ("skipped", path_str)
            exif = img.getexif()
            exif[EXIF_SOFTWARE_TAG] = WATERMARK_TAG
            exif_bytes = exif.tobytes()
            watermarked = apply_watermark(img)

        tmp_path = path.with_suffix(path.suffix + ".tmp")
        save_kwargs = {"quality": quality, "method": 4, "exif": exif_bytes}
        if path.suffix.lower() == ".webp":
            watermarked.save(tmp_path, "WEBP", **save_kwargs)
        elif path.suffix.lower() in (".jpg", ".jpeg"):
            watermarked.save(tmp_path, "JPEG", quality=90, optimize=True, exif=exif_bytes)
        else:
            watermarked.save(tmp_path)
        os.replace(tmp_path, path)
        return ("updated", path_str)
    except Exception as exc:
        return ("error", f"{path_str}: {exc}")


def make_preview(sample_paths, out_path):
    panels = []
    target_h = 720
    for sp in sample_paths:
        with Image.open(sp) as img:
            wm = apply_watermark(img)
            scale = target_h / wm.height
            resized = wm.resize((int(wm.width * scale), target_h), Image.Resampling.LANCZOS)
            panels.append(resized)

    cols = 2
    rows = (len(panels) + 1) // 2
    col_w = max(p.width for p in panels)
    gap = 20
    grid = Image.new("RGB", (cols * col_w + (cols + 1) * gap, rows * target_h + (rows + 1) * gap), (24, 24, 24))
    for i, p in enumerate(panels):
        r, c = divmod(i, cols)
        x = gap + c * (col_w + gap) + (col_w - p.width) // 2
        y = gap + r * (target_h + gap)
        grid.paste(p, (x, y))
    grid.save(out_path, "JPEG", quality=92)
    print(f"Saved watermark preview grid to {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Bake rich gold DECOON LIGHTS™ trademark watermark into catalogue images.")
    parser.add_argument("--images-dir", default="images", help="Directory containing product images")
    parser.add_argument("--preview", nargs="+", help="Generate a 2x2 preview JPEG from sample image paths")
    parser.add_argument("--preview-out", default="/tmp/watermark_preview_v2.jpg", help="Output path for preview grid")
    parser.add_argument("--force", action="store_true", help="Re-watermark even if EXIF tag is present")
    parser.add_argument("--workers", type=int, default=max(2, (os.cpu_count() or 4)), help="Parallel worker count")
    args = parser.parse_args()

    if args.preview:
        make_preview(args.preview, args.preview_out)
        return

    img_dir = Path(args.images_dir)
    files = sorted(
        str(p) for p in img_dir.iterdir()
        if p.is_file() and p.suffix.lower() in (".webp", ".jpg", ".jpeg", ".png")
    )
    print(f"Processing {len(files)} images in {img_dir} with {args.workers} workers...")

    counts = {"updated": 0, "skipped": 0, "error": 0}
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(process_one, f, args.force) for f in files]
        for idx, fut in enumerate(concurrent.futures.as_completed(futures), 1):
            status, info = fut.result()
            counts[status] += 1
            if status == "error":
                errors.append(info)
            if idx % 250 == 0 or idx == len(files):
                print(f"  [{idx}/{len(files)}] updated={counts['updated']} skipped={counts['skipped']} errors={counts['error']}")

    if errors:
        print("Errors:", errors[:10], file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
