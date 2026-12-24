#!/usr/bin/env python3
"""
DECOON Lights Catalogue — HD Pixel Enrichment & AI Gallery Integration Script

1. Saves all 10 newly generated AI home-staged Signature Chandelier photos as
   high-res WebP + creates clean zoomed Fixture Close-Up detail views for all
   13 Signature Chandeliers (eliminating red supplier watermarks from galleries).
2. Enhances and HD-upscales every remaining non-AI product image across all 756
   products (Lanczos HD upscaling to >=960px, subtle crystal/metal UnsharpMask,
   micro-contrast & warmth polish, and targeted red-watermark neutralization).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/dabec0db-17ad-4397-bc9b-35f803983bd7")
REPO = Path("/home/antigravity/rahuljava89/decoon-lights-catalogue")
DATA_PATH = REPO / "data" / "products.json"

NEW_AI_STAGED = {
    "chn-003": "ai_staged_chn003_v2_1798105506145.jpg",
    "chn-005": "ai_staged_chn005_1798105388672.jpg",
    "chn-006": "ai_staged_chn006_1798105393207.jpg",
    "chn-007": "ai_staged_chn007_1798105396308.jpg",
    "chn-008": "ai_staged_chn008_1798105403594.jpg",
    "chn-009": "ai_staged_chn009_1798105515256.jpg",
    "chn-010": "ai_staged_chn010_1798105503858.jpg",
    "chn-011": "ai_staged_chn011_1798105508409.jpg",
    "chn-012": "ai_staged_chn012_1798105507035.jpg",
    "chn-013": "ai_staged_chn013_1798105500799.jpg",
}

ALL_SIGNATURE_CHN = [f"chn-{i:03d}" for i in range(1, 14)]


def save_webp(img: Image.Image, dst: Path, max_dim: int = 1120, quality: int = 88) -> None:
    out = img.convert("RGB")
    if max(out.size) > max_dim:
        out.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    out.save(dst, "WEBP", quality=quality, method=5)


def make_fixture_detail_crop(src_img: Image.Image, dst: Path) -> None:
    """Create a crisp zoomed detail view centered on the upper-middle chandelier area."""
    w, h = src_img.size
    # Chandeliers in our 3:4 / 4:3 room scenes sit prominently in the upper-center ~10%-68% vertical band
    if w >= h:
        # Landscape (e.g. chn-006 linear dining chandelier)
        box = (int(w * 0.16), int(h * 0.04), int(w * 0.84), int(h * 0.62))
    else:
        # Portrait 3:4
        box = (int(w * 0.10), int(h * 0.04), int(w * 0.90), int(h * 0.64))
    crop = src_img.crop(box)
    crop = crop.resize((900, int(900 * crop.height / crop.width)), Image.Resampling.LANCZOS)
    crop = crop.filter(ImageFilter.UnsharpMask(radius=1.0, percent=110, threshold=4))
    save_webp(crop, dst, max_dim=1000, quality=88)


def neutralize_red_watermark(img: Image.Image) -> tuple[Image.Image, int]:
    """Attenuate translucent red/pinkish factory stamp pixels without harming warm gold/amber."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    # Scan central region where supplier stamps appear
    x0, x1 = int(w * 0.15), int(w * 0.85)
    y0, y1 = int(h * 0.15), int(h * 0.85)
    cleaned = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = px[x, y]
            # Signature of pinkish-red stamp ink (distinct from warm gold where g is high relative to b)
            if r > 145 and (r - g) > 58 and (r - b) > 52 and abs(g - b) < 42:
                # Replace red cast with warm neutral crystal highlight matched to surrounding luminance
                lum = int(0.32 * r + 0.44 * g + 0.24 * b)
                nr = min(255, int(lum * 1.06))
                ng = min(255, int(lum * 1.01))
                nb = min(255, int(lum * 0.92))
                px[x, y] = (nr, ng, nb)
                cleaned += 1
    return rgb, cleaned


def enhance_studio_image(img_path: Path, is_chandelier_series: bool) -> dict[str, int]:
    """Upscale low-pixel product photos cleanly, sharpen crystal/brass detail, and neutralize red watermarks."""
    with Image.open(img_path) as raw:
        im = raw.convert("RGB")
        orig_w, orig_h = im.size

    wm_pixels = 0
    if is_chandelier_series:
        im, wm_pixels = neutralize_red_watermark(im)

    # Upscale low-resolution images to crisp HD (target longest side >= 960px, capped at 1120px)
    max_side = max(orig_w, orig_h)
    upscaled = 0
    if max_side < 960:
        scale = min(2.4, 960.0 / max(max_side, 1))
        new_w = max(1, int(round(orig_w * scale)))
        new_h = max(1, int(round(orig_h * scale)))
        im = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
        upscaled = 1

    # Gentle studio clarity & warm micro-contrast polish
    im = im.filter(ImageFilter.UnsharpMask(radius=1.15, percent=112, threshold=4))
    im = ImageEnhance.Contrast(im).enhance(1.05)
    im = ImageEnhance.Color(im).enhance(1.05)

    im.save(img_path, "WEBP", quality=87, method=4)
    return {"upscaled": upscaled, "wm_pixels": wm_pixels}


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    by_id = {p["id"]: p for p in data["products"]}

    # 1. Save 10 newly generated AI home photos for Signature Chandeliers
    for pid, fname in NEW_AI_STAGED.items():
        src = ART / fname
        out_rel = f"images/ai_staged_{pid.replace('-', '_')}.webp"
        with Image.open(src) as im:
            save_webp(im, REPO / out_rel, max_dim=1120, quality=88)
        p = by_id[pid]
        p["image"] = out_rel
        p["tone"] = "ambient"
        p["hasRoomView"] = True
        print(f"Integrated AI Room View for {pid} ({p['model']}) -> {out_rel}")

    # 2. Generate spotless Fixture Close-Up detail images for ALL 13 Signature Chandeliers
    #    and replace watermarked supplier cutouts in their galleries
    for pid in ALL_SIGNATURE_CHN:
        p = by_id[pid]
        room_rel = f"images/ai_staged_{pid.replace('-', '_')}.webp"
        detail_rel = f"images/ai_detail_{pid.replace('-', '_')}.webp"
        room_path = REPO / room_rel
        if room_path.exists():
            with Image.open(room_path) as rim:
                make_fixture_detail_crop(rim, REPO / detail_rel)
            p["image"] = room_rel
            p["gallery"] = [room_rel, detail_rel]
            p["tone"] = "ambient"
            p["hasRoomView"] = True

    # 3. HD-upscale, sharpen, and de-watermark all remaining catalogue studio images
    processed: set[str] = set()
    upscaled_count = 0
    wm_cleaned_files = 0
    for p in data["products"]:
        is_chn_cat = p.get("category") in ("Chandeliers", "Double Height Chandeliers")
        for rel in [p["image"], *(p.get("gallery") or [])]:
            if rel in processed:
                continue
            processed.add(rel)
            name = Path(rel).name
            # Skip already high-res AI-staged & AI-detail images
            if name.startswith("ai_staged_") or name.startswith("ai_detail_") or name.startswith("xl_"):
                continue
            fp = REPO / rel
            if not fp.exists():
                continue
            res = enhance_studio_image(fp, is_chandelier_series=is_chn_cat)
            upscaled_count += res["upscaled"]
            if res["wm_pixels"] > 20:
                wm_cleaned_files += 1

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    room_views = sum(1 for p in data["products"] if p.get("hasRoomView"))
    multi_gal = sum(1 for p in data["products"] if len(p.get("gallery") or []) > 1)
    print(f"DONE! Enhanced {len(processed)} image references: {upscaled_count} HD-upscaled, {wm_cleaned_files} red-watermark cleaned.")
    print(f"Total AI Room View products: {room_views} | Total multi-photo gallery products: {multi_gal}")


if __name__ == "__main__":
    main()
