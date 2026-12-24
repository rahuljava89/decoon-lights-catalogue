#!/usr/bin/env python3
"""
Merge new lighting articles from DECOON Excel packing list into data/products.json,
applying studio image enhancement to all embedded photos and keeping factory RMB costs private.
"""

import io
import json
import re
from pathlib import Path

import numpy as np
import openpyxl
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

XLSX_PATH = "/home/antigravity/upload/d710e6dc-f1ff-4937-b09d-1ac2e4bc37ce/1_装箱单-DECOOIN-261101-as6z5z.xlsx"
ROOT = Path("/home/antigravity/decoon-lights-catalogue")
IMG_DIR = ROOT / "images"
DATA_PATH = ROOT / "data/products.json"

# Curated classification & customer-facing metadata for each unique Excel article row
ARTICLE_META = {
    7: {
        "id": "xl-001",
        "model": "MYD412/12W",
        "name": "MYD412/12W Garden Spike Spotlight",
        "category": "Outdoor & Step Lights",
        "collection": "Landscape, Spike & Step Lights",
        "color": "Black",
        "specs": "12W LED • Warm White • Outdoor Garden Spike Spotlight",
    },
    8: {
        "id": "xl-002",
        "model": "MYS1K",
        "name": "MYS1K Outdoor Wall Light",
        "category": "Wall Lights",
        "collection": "Outdoor Architectural Wall Lights",
        "color": "Black",
        "specs": "Single-Way LED • Warm White • Weatherproof Facade Light",
    },
    9: {
        "id": "xl-003",
        "model": "MYS2K",
        "name": "MYS2K Up-Down Wall Light",
        "category": "Wall Lights",
        "collection": "Outdoor Architectural Wall Lights",
        "color": "Black",
        "specs": "Up-Down LED • Warm White • Architectural Facade Light",
    },
    10: {
        "id": "xl-004",
        "model": "B1004/2W",
        "name": "B1004/2W Architectural Wall Light",
        "category": "Wall Lights",
        "collection": "Outdoor Architectural Wall Lights",
        "color": "Black",
        "specs": "2W LED • Warm White • Compact Exterior Accent Light",
    },
    11: {
        "merge_existing": "MYZ3007",
        "extra_specs": "Also available in E-27 Socket",
    },
    12: {
        "id": "xl-005",
        "model": "MYD413/3W SENSOR",
        "name": "MYD413/3W Motion Sensor Step Light",
        "category": "Outdoor & Step Lights",
        "collection": "Landscape, Spike & Step Lights",
        "color": "Black",
        "specs": "3W LED • Warm White • Built-in Motion Sensor • Recessed Step Light",
    },
    13: {
        "id": "xl-006",
        "model": "MYD408/3W",
        "name": "MYD408/3W Louver Step Light",
        "category": "Outdoor & Step Lights",
        "collection": "Landscape, Spike & Step Lights",
        "color": "Black",
        "specs": "3W LED • Warm White • Anti-Glare Recessed Louver Step Light",
    },
    14: {
        "id": "xl-007",
        "model": "MYD415/3W",
        "name": "MYD415/3W Slit Recessed Step Light",
        "category": "Outdoor & Step Lights",
        "collection": "Landscape, Spike & Step Lights",
        "color": "Black",
        "specs": "3W LED • Warm White • Minimal Vertical-Slit Recessed Step Light",
    },
    15: {
        "id": "xl-008",
        "model": "MYD406/3W",
        "name": "MYD406/3W Surface Spotlight",
        "category": "Outdoor & Step Lights",
        "collection": "Landscape, Spike & Step Lights",
        "color": "Black",
        "specs": "3W LED • Warm White • Adjustable Bracket Outdoor Spotlight",
    },
    16: {
        "id": "xl-009",
        "model": "MY5105/2+2W",
        "name": "MY5105/2+2W Solar Wall Light",
        "category": "Wall Lights",
        "collection": "Solar & Outdoor Wall Lights",
        "color": "Black",
        "specs": "2+2W LED • Warm White • Solar Powered Up-Down Wall Light",
    },
    17: {
        "id": "xl-010",
        "model": "MY5105/3+3W",
        "name": "MY5105/3+3W Solar Wall Light",
        "category": "Wall Lights",
        "collection": "Solar & Outdoor Wall Lights",
        "color": "Black",
        "specs": "3+3W LED • Warm White • Solar Powered Up-Down Wall Light",
    },
    18: {
        "id": "xl-011",
        "model": "MYZ127/RD",
        "name": "MYZ127/RD Solar Gate Light",
        "category": "Gate Lights",
        "collection": "Outdoor Gate & Pillar Lights",
        "color": "Black",
        "specs": "Round Solar Powered • Warm White • Textured Crystal Diffuser",
    },
    20: {
        "id": "xl-012",
        "model": "MYZ127/SQ",
        "name": "MYZ127/SQ Solar Gate Light",
        "category": "Gate Lights",
        "collection": "Outdoor Gate & Pillar Lights",
        "color": "Black",
        "specs": "Square Solar Powered • Warm White • Textured Crystal Diffuser",
    },
    22: {
        "id": "xl-013",
        "model": "MY707/2+1W",
        "name": "MY707/2+1W Ring Up-Down Wall Light",
        "category": "Wall Lights",
        "collection": "Outdoor Architectural Wall Lights",
        "color": "Black",
        "specs": "2+1W LED • Warm White • Center Halo & Up-Down Beam Wall Light",
    },
    23: {
        "id": "xl-014",
        "model": "MY3022/2+1",
        "name": "MY3022/2+1 Hexagonal Wall Light",
        "category": "Wall Lights",
        "collection": "Outdoor Architectural Wall Lights",
        "color": "Black",
        "specs": "2+1W LED • Warm White • Geometric Hexagonal Up-Down Wall Light",
    },
    24: {
        "merge_existing": "MYZ3006",
        "extra_color": "Antique Brown, Black",
        "extra_specs": "Lamp / Socket: E-27 • Classic Lantern Gate Light",
    },
    26: {
        "id": "xl-015",
        "model": "MYZ3006 WALL",
        "name": "MYZ3006 Classic Lantern Wall Light",
        "category": "Wall Lights",
        "collection": "Outdoor Architectural Wall Lights",
        "color": "Antique Brown, Black",
        "specs": "Lamp / Socket: E-27 • Classic Heritage Outdoor Lantern",
        "variants": [
            {"model": "MYZ3006 WALL", "size": "Antique Brown", "color": "Antique Brown", "price": None},
            {"model": "MYZ3006 WALL", "size": "Black", "color": "Black", "price": None},
        ],
    },
}


def enhance_image_bytes(img_bytes: bytes, out_path: Path) -> str:
    """Apply studio border trim, smooth Lanczos upscale, adaptive tone polish, and WebP save."""
    img = Image.open(io.BytesIO(img_bytes))
    if img.mode == "RGBA":
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[3])
        img = bg
    elif img.mode != "RGB":
        img = img.convert("RGB")

    arr = np.asarray(img, dtype=np.uint8)
    h, w, _ = arr.shape

    bw = max(2, int(w * 0.06))
    bh = max(2, int(h * 0.06))
    border_pixels = np.concatenate([
        arr[:bh, :, :].reshape(-1, 3),
        arr[-bh:, :, :].reshape(-1, 3),
        arr[:, :bw, :].reshape(-1, 3),
        arr[:, -bw:, :].reshape(-1, 3),
    ], axis=0)
    border_lum = float(border_pixels.mean())
    border_std = float(border_pixels.std())

    # Trim flat margins
    if h > 60 and w > 60:
        gray = arr.mean(axis=2)
        if border_lum > 235 and border_std < 28:
            mask = gray < 245
        elif border_lum < 25 and border_std < 24:
            mask = gray > 18
        else:
            mask = None
        if mask is not None and mask.any():
            ys = np.where(mask.any(axis=1))[0]
            xs = np.where(mask.any(axis=0))[0]
            if len(ys) > 0 and len(xs) > 0:
                pad_y = max(4, int(h * 0.03))
                pad_x = max(4, int(w * 0.03))
                y0 = max(0, min(int(h * 0.14), int(ys[0]) - pad_y))
                y1 = min(h, max(int(h * 0.86), int(ys[-1]) + 1 + pad_y))
                x0 = max(0, min(int(w * 0.14), int(xs[0]) - pad_x))
                x1 = min(w, max(int(w * 0.86), int(xs[-1]) + 1 + pad_x))
                if (y1 - y0) > h * 0.65 and (x1 - x0) > w * 0.65:
                    img = img.crop((x0, y0, x1, y1))
                    arr = np.asarray(img, dtype=np.uint8)
                    h, w, _ = arr.shape

    if border_lum < 42 and border_std < 48:
        tone = "dark"
    elif border_lum > 224 and border_std < 42:
        tone = "light"
    else:
        tone = "ambient"

    # Upscale small icons smoothly; cap large photos at 880px
    max_dim = max(w, h)
    if max_dim < 560:
        scale = min(4.0, 600.0 / max_dim)
        img = img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
    elif max_dim > 880:
        scale = 880.0 / max_dim
        img = img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)

    f_arr = np.asarray(img, dtype=np.float32)
    if tone == "dark":
        f_arr = np.where(f_arr < 16.0, f_arr * 0.25, (f_arr - 12.0) * (255.0 / 243.0))
        img = Image.fromarray(np.clip(f_arr, 0, 255).astype(np.uint8), mode="RGB")
        img = ImageEnhance.Contrast(img).enhance(1.09)
        img = ImageEnhance.Color(img).enhance(1.12)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=110, threshold=3))
    elif tone == "light":
        p98 = np.percentile(f_arr, 98)
        if 225 < p98 < 253:
            f_arr = np.clip(f_arr * min(1.06, 254.0 / p98), 0, 255)
        img = Image.fromarray(f_arr.astype(np.uint8), mode="RGB")
        img = ImageEnhance.Contrast(img).enhance(1.07)
        img = ImageEnhance.Color(img).enhance(1.11)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=100, threshold=3))
    else:
        auto = ImageOps.autocontrast(img, cutoff=0.4)
        img = Image.blend(img, auto, alpha=0.45)
        img = ImageEnhance.Contrast(img).enhance(1.06)
        img = ImageEnhance.Color(img).enhance(1.10)
        img = ImageEnhance.Brightness(img).enhance(1.02)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=95, threshold=3))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="WEBP", quality=86, method=4)
    return tone


def main():
    wb = openpyxl.load_workbook(XLSX_PATH, data_only=True)
    ws = wb["Sheet1"]

    row_images = {}
    for img in ws._images:
        r0 = img.anchor._from.row + 1
        if r0 >= 7:
            row_images[r0] = img._data()

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    products = data["products"]

    # Remove any previous xl-* entries so this script is 100% idempotent
    products = [p for p in products if not p["id"].startswith("xl-")]

    # Clean Bk+Ww / Bk+E27 shorthand colors on existing gate lights
    for p in products:
        if p.get("color") in ("Bk+Ww", "Bk+E27"):
            p["color"] = "Black"
            for v in p.get("variants", []):
                if v.get("color") in ("Bk+Ww", "Bk+E27"):
                    v["color"] = "Black"

    added = 0
    enriched = 0
    for row_idx in sorted(ARTICLE_META.keys()):
        meta = ARTICLE_META[row_idx]
        img_bytes = row_images.get(row_idx)
        if not img_bytes:
            print(f"WARNING: No image for row {row_idx}")
            continue

        if "merge_existing" in meta:
            target_model = meta["merge_existing"]
            fname = f"xl_extra_{target_model.lower()}.webp"
            tone = enhance_image_bytes(img_bytes, IMG_DIR / fname)
            rel_img = f"images/{fname}"
            for p in products:
                if p["model"].upper() == target_model.upper():
                    if rel_img not in p["gallery"]:
                        p["gallery"].append(rel_img)
                    if meta.get("extra_color"):
                        p["color"] = meta["extra_color"]
                    if meta.get("extra_specs"):
                        if not p["specs"]:
                            p["specs"] = meta["extra_specs"]
                        elif meta["extra_specs"] not in p["specs"]:
                            p["specs"] = f"{p['specs']} • {meta['extra_specs']}"
                    enriched += 1
                    print(f"[ENRICHED] {p['model']} (kept existing ₹{p['price']}, added gallery photo {rel_img})")
                    break
            continue

        fname = f"{meta['id'].replace('-', '_')}.webp"
        tone = enhance_image_bytes(img_bytes, IMG_DIR / fname)
        rel_img = f"images/{fname}"

        variants = meta.get("variants") or [
            {"model": meta["model"], "size": "", "color": meta["color"], "price": None}
        ]
        new_item = {
            "id": meta["id"],
            "model": meta["model"],
            "name": meta["name"],
            "category": meta["category"],
            "collection": meta["collection"],
            "color": meta["color"],
            "specs": meta["specs"],
            "price": None,
            "priceMax": None,
            "variants": variants,
            "image": rel_img,
            "gallery": [rel_img],
            "tone": tone,
            "sourcePage": row_idx,
        }
        products.append(new_item)
        added += 1
        print(f"[ADDED] {new_item['id']} | {new_item['model']:18s} | {new_item['category']:22s} | tone={tone}")

    # Rebuild category metadata across all 8 categories
    cat_order = [
        "Chandeliers",
        "Double Height Chandeliers",
        "Hanging Lights",
        "Long Stair Hangings",
        "Wall Lights",
        "Gate Lights",
        "Bollards",
        "Outdoor & Step Lights",
    ]
    categories = []
    for c in cat_order:
        c_items = [p for p in products if p["category"] == c]
        if c_items:
            prices = [p["price"] for p in c_items if p["price"] is not None]
            categories.append({
                "name": c,
                "slug": re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-"),
                "count": len(c_items),
                "minPrice": min(prices) if prices else None,
                "maxPrice": max(prices) if prices else None,
                "coverImage": c_items[0]["image"],
                "coverTone": c_items[0]["tone"],
            })

    data["products"] = products
    data["categories"] = categories
    data["summary"] = {
        "totalProducts": len(products),
        "totalCategories": len(categories),
        "pricedProducts": sum(1 for p in products if p["price"] is not None),
        "priceOnRequest": sum(1 for p in products if p["price"] is None),
    }

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"\nDONE: +{added} new articles, {enriched} existing enriched -> {len(products)} total products across {len(categories)} categories")


if __name__ == "__main__":
    main()
