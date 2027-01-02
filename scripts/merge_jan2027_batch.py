#!/usr/bin/env python3
"""
Process 15 unique new fixtures from the Jan 2027 upload batch (24 photos deduplicated),
generate crisp WebP Room View + Close-Up Detail photos with DECOON_WM_V3 watermarks,
and merge them cleanly into data/products.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path("/home/antigravity/decoon-lights-catalogue")
IMG_DIR = ROOT / "images"
DATA_PATH = ROOT / "data/products.json"
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a77c94cd-3af0-41a4-9102-8ef4e41de05b")

sys.path.insert(0, str(ROOT / "scripts"))
import watermark_images as wm  # noqa: E402


# Crop box (left, top, right, bottom) as fractions of the AI room image to produce a clean Close-Up Detail view
NEW_FIXTURES = [
    {
        "id": "lux-011",
        "model": "DL-FL12",
        "name": "Floral Scalloped Glass & Gold Classic Chandelier",
        "category": "Chandeliers",
        "collection": "New Arrivals 2027",
        "color": "White & Gold",
        "specs": "Curved Ivory Glass Arms · Frosted Scalloped Petal Shades · Ornate Gold Leaf Cups · 3000K Warm Glow",
        "price": None,
        "variant_size": "10-Arm Classic",
        "ai_file": "ai_lux_011_floral_1798892229747.jpg",
        "crop": (0.18, 0.16, 0.80, 0.56),
    },
    {
        "id": "lux-012",
        "model": "B294",
        "name": "B294 Sculptural Gold Ribbon LED Pendant Light",
        "category": "Hanging Lights",
        "collection": "New Arrivals 2027",
        "color": "Gold",
        "specs": "Continuous Twisted Champagne-Gold LED Loop · Warm 3000K Diffused Glow · Round Gold Canopy",
        "price": None,
        "variant_size": "Single Pendant",
        "ai_file": "ai_lux_012_b294_1798892247065.jpg",
        "crop": (0.24, 0.24, 0.74, 0.57),
    },
    {
        "id": "lux-013",
        "model": "506/6+3",
        "name": "506/6+3 9-Ring Crystal LED MP3 Ceiling Chandelier",
        "category": "Chandeliers",
        "collection": "New Arrivals 2027",
        "color": "Gold",
        "specs": "6+3 Crystal-Edged LED Rings · Built-In Bluetooth MP3 Speaker · Flush Ceiling Mount",
        "price": 5250,
        "variant_size": "6+3 Rings (MP3)",
        "ai_file": "ai_lux_013_506_1798892244700.jpg",
        "crop": (0.12, 0.08, 0.88, 0.45),
    },
    {
        "id": "lux-014",
        "model": "3125",
        "name": "3125 Fluted Crystal Glass & Gold Halo Wall Sconce",
        "category": "Wall Lights",
        "collection": "New Arrivals 2027",
        "color": "Gold",
        "specs": "Pleated Fluted Clear Glass Shade · Polished Gold Curved Arm · Warm Backlit Halo Oval Backplate",
        "price": 1150,
        "variant_size": "Single Wall Light",
        "ai_file": "ai_lux_014_3125_1798892236837.jpg",
        "crop": (0.08, 0.18, 0.56, 0.58),
    },
    {
        "id": "lux-015",
        "model": "DL-BF01",
        "name": "Golden Butterfly & Crystal Mesh LED Wall Sconce",
        "category": "Wall Lights",
        "collection": "New Arrivals 2027",
        "color": "Gold",
        "specs": "Backlit Laser-Cut Gold Butterfly Plate · Crystal Butterfly Ornament · Dual-Tier Mesh Diffuser",
        "price": None,
        "variant_size": "Butterfly Sconce",
        "ai_file": "ai_lux_015_butterfly_1798892235531.jpg",
        "crop": (0.20, 0.16, 0.74, 0.72),
    },
    {
        "id": "lux-016",
        "model": "1278",
        "name": "1278 Spiral Ribbon Chrome & Gold LED Wall Sconce",
        "category": "Wall Lights",
        "collection": "New Arrivals 2027",
        "color": "Chrome & Gold",
        "specs": "Helical LED Ribbon Wrapped Around Vertical Metallic Rod · Warm 3000K Glow · Modern Wall",
        "price": None,
        "variant_size": "Spiral LED",
        "ai_file": "ai_lux_016_1278_1798892340707.jpg",
        "crop": (0.14, 0.18, 0.54, 0.62),
    },
    {
        "id": "lux-017",
        "model": "9368-1",
        "name": "9368-1 Sculpted Crescent Moon LED Wall Sconce",
        "category": "Wall Lights",
        "collection": "New Arrivals 2027",
        "color": "White & Warm White",
        "specs": "3D Cratered Alabaster Lunar Crescent · Soft Warm Backlit Halo · Size: W21 × H38cm",
        "price": 2900,
        "variant_size": "W21×H38cm",
        "ai_file": "ai_lux_017_9368_1798892341776.jpg",
        "crop": (0.24, 0.22, 0.68, 0.60),
    },
    {
        "id": "lux-018",
        "model": "C50-1",
        "name": "C50-1 Gold Leaf Hourglass Up-Down LED Wall Sconce",
        "category": "Wall Lights",
        "collection": "New Arrivals 2027",
        "color": "Gold",
        "specs": "Gold-Foil Embedded Crystal Resin Hourglass · Brushed Champagne Gold Band · Up-Down Glow",
        "price": None,
        "variant_size": "Hourglass LED",
        "ai_file": "ai_lux_018_c50_1798892342822.jpg",
        "crop": (0.20, 0.17, 0.58, 0.60),
    },
    {
        "id": "lux-019",
        "model": "PA-Y1528/1A",
        "name": "PA-Y1528/1A Diamond-Lattice Crystal Capsule Pendant",
        "category": "Hanging Lights",
        "collection": "New Arrivals 2027",
        "color": "Gold",
        "specs": "Faceted Diamond-Lattice Crystal Cylinder · Warm Vertical LED Core · Gold Canopy & Finial",
        "price": 1450,
        "variant_size": "Single Pendant",
        "ai_file": "ai_lux_019_y1528_1798892342249.jpg",
        "crop": (0.30, 0.30, 0.68, 0.60),
    },
    {
        "id": "lux-020",
        "model": "1029-6",
        "name": "1029-6 6-Light Smoked Fluted Glass Cluster Chandelier",
        "category": "Hanging Lights",
        "collection": "New Arrivals 2027",
        "color": "Smoke Glass & Gold",
        "specs": "6 Cascading Fluted Smoke-Glass Bell Shades · Antique Brass Holders · Matte Black Round Canopy",
        "price": 7500,
        "variant_size": "6-Light Cluster",
        "ai_file": "ai_lux_020_1029_1798892351861.jpg",
        "crop": (0.28, 0.12, 0.72, 0.62),
    },
    {
        "id": "lux-021",
        "model": "D367-3",
        "name": "D367-3 3-Light Filigree Gold & Frosted Cylinder Pendant",
        "category": "Hanging Lights",
        "collection": "New Arrivals 2027",
        "color": "Gold & Smoke Glass",
        "specs": "3 Tiered Cylinders · Ornate Botanical Gold Filigree Collar · Crystal Ring & Frosted Inner Diffuser",
        "price": None,
        "variant_size": "3-Light Cluster",
        "ai_file": "ai_lux_021_d367_1798892461751.jpg",
        "crop": (0.28, 0.18, 0.72, 0.65),
    },
    {
        "id": "lux-022",
        "model": "235/400mm",
        "name": "235/400mm Lunar Crescent Halo Ring LED Wall Light",
        "category": "Wall Lights",
        "collection": "New Arrivals 2027",
        "color": "Black & White",
        "specs": "400mm Matte Black Frame · Warm 3000K Circular LED Halo Ring · 3D Cratered Moon Relief",
        "price": 2800,
        "variant_size": "400mm",
        "ai_file": "ai_lux_022_235_1798892458432.jpg",
        "crop": (0.16, 0.16, 0.74, 0.64),
    },
    {
        "id": "lux-023",
        "model": "9862/1",
        "name": "9862/1 Crystal Crown Ring & Butterfly Globe Pendant",
        "category": "Chandeliers",
        "collection": "New Arrivals 2027",
        "color": "Gold",
        "specs": "Scalloped Crystal-Encrusted Halo Ring · Faceted Crystal Butterfly Centerpiece · Ribbed Glass Globe",
        "price": 2500,
        "variant_size": "Single Ring",
        "ai_file": "ai_lux_023_9862_1798892472006.jpg",
        "crop": (0.22, 0.14, 0.78, 0.52),
    },
    {
        "id": "lux-024",
        "model": "C114",
        "name": "C114 Laser-Etched Spiral Acrylic LED Wall Sconce",
        "category": "Wall Lights",
        "collection": "New Arrivals 2027",
        "color": "Chrome",
        "specs": "Layered Laser-Etched Optical Acrylic Wings · Brushed Steel Center Collar · Up-Down Architectural LED",
        "price": None,
        "variant_size": "Spiral Acrylic",
        "ai_file": "ai_lux_024_c114_1798892469036.jpg",
        "crop": (0.20, 0.08, 0.58, 0.68),
    },
    {
        "id": "lux-025",
        "model": "321/6",
        "name": "321/6 6-Light Scalloped Lotus Brass Staircase Hanging",
        "category": "Long Stair Hangings",
        "collection": "New Arrivals 2027",
        "color": "Antique Brown & Brass",
        "specs": "6 Cascading Scalloped Lotus Metal Shades · Warm Diffused Frosted Bowls · Dark Walnut/Bronze Canopy",
        "price": 8400,
        "variant_size": "6-Light Staircase",
        "ai_file": "ai_lux_025_321_1798892463871.jpg",
        "crop": (0.28, 0.04, 0.70, 0.66),
    },
]


def save_watermarked_webp(img: Image.Image, out_path: Path, max_dim: int = 1080) -> None:
    rgb = img.convert("RGB")
    w, h = rgb.size
    if max(w, h) > max_dim:
        scale = max_dim / max(w, h)
        rgb = rgb.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
    elif max(w, h) < 760:
        scale = min(2.0, 820.0 / max(w, h))
        rgb = rgb.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)

    rgb = ImageEnhance.Contrast(rgb).enhance(1.03)
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=0.8, percent=70, threshold=3))

    watermarked = wm.apply_watermark(rgb)
    exif = Image.Exif()
    exif[wm.EXIF_SOFTWARE_TAG] = wm.WATERMARK_TAG
    watermarked.save(out_path, "WEBP", quality=87, method=4, exif=exif.tobytes())


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    new_ids = {item["id"] for item in NEW_FIXTURES}
    existing = [p for p in data["products"] if p["id"] not in new_ids]

    added = []
    for item in NEW_FIXTURES:
        src_path = ART_DIR / item["ai_file"]
        if not src_path.exists():
            raise FileNotFoundError(f"Missing generated AI image: {src_path}")

        slug = item["id"].replace("-", "_")
        staged_rel = f"images/ai_staged_{slug}.webp"
        detail_rel = f"images/ai_detail_{slug}.webp"

        with Image.open(src_path) as raw:
            save_watermarked_webp(raw, ROOT / staged_rel, max_dim=1080)

            w, h = raw.size
            l, t, r, b = item["crop"]
            detail_crop = raw.crop((int(w * l), int(h * t), int(w * r), int(h * b)))
            save_watermarked_webp(detail_crop, ROOT / detail_rel, max_dim=900)

        price = item["price"]
        prod = {
            "id": item["id"],
            "model": item["model"],
            "name": item["name"],
            "category": item["category"],
            "collection": item["collection"],
            "color": item["color"],
            "specs": item["specs"],
            "price": price,
            "priceMax": price,
            "variants": [
                {
                    "model": item["model"],
                    "size": item["variant_size"],
                    "color": item["color"],
                    "price": price,
                }
            ],
            "image": staged_rel,
            "gallery": [
                {"src": staged_rel, "label": "Room View"},
                {"src": detail_rel, "label": "Close-Up"},
            ],
            "tone": "ambient",
            "sourcePage": 1,
            "similar": [],
            "hasRoomView": True,
            "isNew": True,
        }
        added.append(prod)

    # Prepend new arrivals or append cleanly — let's append to preserve existing _order,
    # while isNew=True places them prominently in New Arrivals carousel & Newest sort!
    all_products = existing + added
    data["products"] = all_products

    # Recalculate category counts and price ranges
    for cat in data["categories"]:
        cat_prods = [p for p in all_products if p["category"] == cat["name"]]
        cat["count"] = len(cat_prods)
        p_min = [p["price"] for p in cat_prods if p.get("price") is not None]
        p_max = [p["priceMax"] for p in cat_prods if p.get("priceMax") is not None]
        cat["minPrice"] = min(p_min) if p_min else None
        cat["maxPrice"] = max(p_max) if p_max else None

    priced_vals = [p["price"] for p in all_products if p.get("price") is not None]
    priced_max = [p["priceMax"] for p in all_products if p.get("priceMax") is not None]
    data["summary"] = {
        "totalProducts": len(all_products),
        "totalCategories": len(data["categories"]),
        "pricedProducts": sum(1 for p in all_products if p.get("price") is not None),
        "minPrice": min(priced_vals) if priced_vals else None,
        "maxPrice": max(priced_max) if priced_max else None,
    }

    DATA_PATH.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"Merged {len(added)} new fixtures (30 watermarked AI WebP images)! Total products: {len(all_products)}")
    for c in data["categories"]:
        print(f"  {c['name']}: {c['count']}")


if __name__ == "__main__":
    main()
