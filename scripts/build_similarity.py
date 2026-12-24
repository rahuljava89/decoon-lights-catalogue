#!/usr/bin/env python3
"""
Compute visual + style similarity across all DECOON Lights catalogue products
using Pillow + Python stdlib (zero numpy dependency) and populate each product's
`similar` list (top 6 visually similar fixtures) in data/products.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "products.json"
TOP_K = 6


def normalize(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(v * v for v in vec)) + 1e-8
    return [v / norm for v in vec]


def extract_visual_feature(img_path: Path) -> tuple[list[float], float]:
    """Return a normalized perceptual feature vector (HSV color + spatial luminance + edges) and aspect ratio."""
    with Image.open(img_path) as raw:
        w, h = raw.size
        aspect = w / max(h, 1)
        rgb = raw.convert("RGB")

        # 1. Color histogram in HSV space (12 H x 4 S x 4 V -> 192 dims)
        hsv_img = rgb.resize((48, 48), Image.Resampling.BILINEAR).convert("HSV")
        hist = [0.0] * 192
        for hv, sv, vv in hsv_img.getdata():
            hb = min(11, (hv * 12) // 256)
            sb = min(3, (sv * 4) // 256)
            vb = min(3, (vv * 4) // 256)
            hist[hb * 16 + sb * 4 + vb] += 1.0
        hist = normalize(hist)

        # 2. Spatial luminance (10x10 = 100 dims)
        gray_img = rgb.resize((10, 10), Image.Resampling.BILINEAR).convert("L")
        gray = [px / 255.0 for px in gray_img.getdata()]
        mean_g = sum(gray) / len(gray)
        gray_vec = normalize([px - mean_g for px in gray])

        # 3. Edge structure (10x10 = 100 dims)
        edge_img = rgb.resize((40, 40), Image.Resampling.BILINEAR).convert("L").filter(ImageFilter.FIND_EDGES)
        edge_small = edge_img.resize((10, 10), Image.Resampling.BILINEAR)
        edge_vec = normalize([px / 255.0 for px in edge_small.getdata()])

        feat = [v * 0.55 for v in hist] + [v * 0.25 for v in gray_vec] + [v * 0.20 for v in edge_vec]
        return normalize(feat), aspect


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def tokenize_colors(color_str: str | None) -> set[str]:
    if not color_str:
        return set()
    cleaned = color_str.lower().replace(",", " ").replace("/", " ").replace("&", " ")
    return {t for t in cleaned.split() if len(t) > 2}


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    products = data["products"]
    n = len(products)
    print(f"Extracting visual embeddings for {n} products...")

    feats: list[list[float]] = []
    aspects: list[float] = []
    for p in products:
        img_path = ROOT / p["image"]
        if img_path.exists():
            vec, asp = extract_visual_feature(img_path)
        else:
            vec = [0.0] * 392
            asp = 1.0
        feats.append(vec)
        aspects.append(asp)

    color_sets = [tokenize_colors(p.get("color")) for p in products]

    # Group indices by category so comparisons are fast and high-precision
    # while still considering cross-category visual matches if needed
    for i, p in enumerate(products):
        cat_i = p.get("category", "")
        col_i = p.get("collection", "")
        price_i = p.get("price")
        asp_i = aspects[i]
        colors_i = color_sets[i]
        feat_i = feats[i]

        scores: list[tuple[float, str]] = []
        for j, q in enumerate(products):
            if i == j:
                continue
            same_cat = q.get("category") == cat_i
            # Fast prune: only compute full similarity for same-category or closely related categories
            if not same_cat:
                continue
            v_score = dot(feat_i, feats[j])
            col_bonus = 0.08 if q.get("collection") == col_i else 0.0

            asp_diff = abs(math.log(max(asp_i, 0.1) / max(aspects[j], 0.1)))
            asp_bonus = max(0.0, 0.08 * (1.0 - min(asp_diff, 1.0)))

            colors_j = color_sets[j]
            if colors_i and colors_j:
                overlap = len(colors_i & colors_j) / max(len(colors_i | colors_j), 1)
                color_bonus = 0.08 * overlap
            else:
                color_bonus = 0.0

            price_j = q.get("price")
            if price_i and price_j and price_i > 0 and price_j > 0:
                p_diff = abs(math.log(price_i / price_j))
                price_bonus = max(0.0, 0.05 * (1.0 - min(p_diff / 1.5, 1.0)))
            else:
                price_bonus = 0.0

            total = v_score * 0.65 + col_bonus + asp_bonus + color_bonus + price_bonus
            scores.append((total, q["id"]))

        # If category has fewer than TOP_K+1 items (e.g. Outdoor & Step Lights has 5), top up with best visual matches across all
        if len(scores) < TOP_K:
            existing = {pid for _, pid in scores}
            extra: list[tuple[float, str]] = []
            for j, q in enumerate(products):
                if i == j or q["id"] in existing:
                    continue
                extra.append((dot(feat_i, feats[j]), q["id"]))
            extra.sort(key=lambda x: x[0], reverse=True)
            scores.extend(extra[: TOP_K - len(scores)])

        scores.sort(key=lambda x: x[0], reverse=True)
        p["similar"] = [pid for _, pid in scores[:TOP_K]]

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Updated {DATA_PATH} with top-{TOP_K} visual similarity matches for all {n} products.")
    by_id = {p["id"]: p for p in products}
    for sample_id in ["chn-001", "dhc-001", "hng-001", "wl1-001", "gte-001", "bld-001", "xl-001"]:
        sp = by_id[sample_id]
        sim_names = [f"{by_id[s]['model']} ({by_id[s]['category']})" for s in sp["similar"][:4]]
        print(f"  {sp['model']} [{sp['category']}] -> {', '.join(sim_names)}")


if __name__ == "__main__":
    main()
