#!/usr/bin/env python3
"""
DECOON Lights PDF Catalogue Extractor & Studio Image Enhancer.
Extracts structured product data and enhances all embedded photos into crisp WebP assets.
"""

import glob
import io
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

UPLOAD_ROOT = "/home/antigravity/upload"
OUT_ROOT = Path("/home/antigravity/decoon-lights-catalogue")
IMG_DIR = OUT_ROOT / "images"
DATA_DIR = OUT_ROOT / "data"

# Canonical color / finish normalization
COLOR_MAP = {
    "GD": "Gold",
    "GOLD": "Gold",
    "GOLDEN": "Gold",
    "BK": "Black",
    "BLK": "Black",
    "BLACK": "Black",
    "CH": "Chrome",
    "CHROME": "Chrome",
    "RG": "Rose Gold",
    "RGD": "Rose Gold",
    "ROSE GOLD": "Rose Gold",
    "WH": "White",
    "WHITE": "White",
    "WW": "Warm White",
    "WW+WH": "Warm White & White",
    "AB": "Antique Brass",
    "ANTIQUE BRASS": "Antique Brass",
    "BRASS": "Brass",
    "COPPER": "Copper",
    "COFFEE": "Coffee",
    "BRONZE": "Bronze",
    "SILVER": "Silver",
    "SMOKE": "Smoke Glass",
    "AMBER": "Amber Glass",
    "CLEAR": "Clear Crystal",
    "GREY": "Grey",
    "GRAY": "Grey",
    "SAND BLACK": "Sand Black",
    "MATT BLACK": "Matte Black",
    "MATTE BLACK": "Matte Black",
}

PDF_CONFIGS = [
    {
        "match": "CHANDELIER_STC_1_NEW",
        "type": "slide_multi_variant",
        "category": "Chandeliers",
        "collection": "Signature Crystal Chandeliers",
        "prefix": "chn",
    },
    {
        "match": "DECOON_STC_1_(2026)",
        "type": "table",
        "category": "Chandeliers",
        "collection": "Classic & Modern Chandeliers",
        "prefix": "ch1",
        "photo_col": (47.5, 214.9),
        "cols": {
            "sr": (0, 47.5),
            "photo": (47.5, 214.9),
            "alt_model": (214.9, 304.4),
            "item": (304.4, 434.1),
            "dec": (434.1, 522.5),
            "price": (522.5, 620.0),
        },
        "header_y": 144.0,
    },
    {
        "match": "DECOON_DOUBLE_HEIGHT_CHANDLIERS",
        "type": "table",
        "category": "Double Height Chandeliers",
        "collection": "Grand Double Height Chandeliers",
        "prefix": "dhc",
        "photo_col": (62.6, 245.8),
        "cols": {
            "sr": (0, 62.6),
            "photo": (62.6, 245.8),
            "size": (245.8, 373.9),
            "model": (373.9, 482.5),
            "price": (482.5, 620.0),
        },
        "header_y": 213.0,
    },
    {
        "match": "DECOON_STC_2_HANGING",
        "type": "table",
        "category": "Hanging Lights",
        "collection": "Designer Hanging Lights",
        "prefix": "hng",
        "photo_col": (86.6, 245.7),
        "cols": {
            "sr": (0, 86.6),
            "photo": (86.6, 245.7),
            "alt_model": (245.7, 334.9),
            "item": (334.9, 429.1),
            "price": (429.1, 600.0),
        },
        "header_y": 126.0,
    },
    {
        "match": "DECOON_HANGING_LIGHTS_PART-2",
        "type": "slide_single",
        "category": "Hanging Lights",
        "collection": "Contemporary Hanging Lights",
        "prefix": "hn2",
    },
    {
        "match": "DECOON_LONG_STAIR_HANGING",
        "type": "table",
        "category": "Long Stair Hangings",
        "collection": "Double Height Stair Hangings",
        "prefix": "str",
        "photo_col": (220.5, 415.5),
        "cols": {
            "sr": (0, 96.4),
            "model": (96.4, 220.5),
            "photo": (220.5, 415.5),
            "color": (415.5, 502.6),
            "size": (502.6, 617.0),
            "price": (617.0, 850.0),
        },
        "header_y": 155.5,
    },
    {
        "match": "DECOON_STC4_WALL_LIGHT(15-01-26)",
        "type": "table",
        "category": "Wall Lights",
        "collection": "Architectural Wall Lights",
        "prefix": "wl1",
        "photo_col": (92.9, 250.9),
        "cols": {
            "sr": (0, 92.9),
            "photo": (92.9, 250.9),
            "model": (250.9, 319.6),
            "type": (319.6, 429.1),
            "color": (429.1, 489.5),
            "price": (489.5, 600.0),
        },
        "header_y": 174.5,
    },
    {
        "match": "DECOON_STC_4_WALL_LIGHT_PART_2",
        "type": "table",
        "category": "Wall Lights",
        "collection": "Modern LED Wall Lights",
        "prefix": "wl2",
        "photo_col": (91.3, 242.2),
        "cols": {
            "sr": (0, 91.3),
            "photo": (91.3, 242.2),
            "model": (242.2, 329.2),
            "type": (329.2, 438.8),
            "color": (438.8, 499.8),
            "price": (499.8, 600.0),
        },
        "header_y": 150.0,
    },
    {
        "match": "DECOON_LIGHT_WALL_LIGHTS__23AUG2026",
        "type": "slide_single",
        "category": "Wall Lights",
        "collection": "Luxury Accent Wall Lights",
        "prefix": "wl3",
    },
    {
        "match": "DECOON_GATE_LIGHT_NEW",
        "type": "table",
        "category": "Gate Lights",
        "collection": "Outdoor Gate & Pillar Lights",
        "prefix": "gte",
        "photo_col": (175.2, 353.4),
        "cols": {
            "sr": (0, 100.4),
            "model": (100.4, 175.2),
            "photo": (175.2, 353.4),
            "deco_model": (353.4, 496.8),
            "color": (496.8, 604.0),
            "price": (604.0, 850.0),
        },
        "header_y": 151.2,
    },
    {
        "match": "DECOON_BOLLARD_STC_NEW",
        "type": "table",
        "category": "Bollards",
        "collection": "Outdoor Pathway Bollards",
        "prefix": "bld",
        "photo_col": (126.1, 374.4),
        "cols": {
            "sr": (0, 126.1),
            "photo": (126.1, 374.4),
            "model": (374.4, 593.6),
            "price": (593.6, 850.0),
        },
        "header_y": 204.0,
    },
]


def strip_internal_codes(text: str) -> str:
    """Remove parenthesized internal/dealer codes like (84), (10093), (G0928), (D0929)."""
    if not text:
        return ""
    # Remove parenthesized numbers or alphanumeric dealer codes like (G0928), (10093), (84)
    cleaned = re.sub(r"\(\s*[A-Za-z]?\d{2,6}[A-Za-z]?\s*\)", " ", text)
    # Remove standalone empty parentheses
    cleaned = re.sub(r"\(\s*\)", " ", cleaned)
    # Collapse whitespace
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def clean_model_text(text: str) -> str:
    text = strip_internal_codes(text)
    text = re.sub(r"^(?:MODEL\s*NO\.?\s*[:\-]*\s*)+", "", text, flags=re.I)
    text = re.sub(r"\s+", " ", text).strip(" :-,")
    return text


def clean_color(text: str) -> str:
    if not text:
        return ""
    text = strip_internal_codes(text)
    # Remove pure numeric internal codes like "35", "60", "25", "27", "150"
    tokens = []
    for tok in re.split(r"[\s,/]+", text):
        t = tok.strip(" .:-()")
        if not t:
            continue
        if re.fullmatch(r"\d+(?:\.\d+)?", t):
            continue
        tokens.append(t)
    joined = " ".join(tokens).strip()
    if not joined:
        return ""
    upper = joined.upper()
    if upper in COLOR_MAP:
        return COLOR_MAP[upper]
    # Replace common abbreviations inside phrases
    # Handle words like "GD", "BK", "CH", "RGD", "BLK"
    out_words = []
    for w in joined.split():
        wu = w.upper()
        if wu in COLOR_MAP and len(wu) <= 5:
            out_words.append(COLOR_MAP[wu])
        else:
            out_words.append(w.title() if w.isupper() else w)
    result = " ".join(out_words)
    # Fix common typos from PDFs
    result = re.sub(r"\bElectrop\s+Lating\b", "Electroplating", result, flags=re.I)
    result = re.sub(r"\bBlk\b", "Black", result, flags=re.I)
    return result.strip()


def parse_price(text: str):
    """Extract numeric INR price from price column text."""
    if not text:
        return None
    text = strip_internal_codes(text)
    # Remove "/-" suffix and currency symbols
    text = text.replace(",", "").replace("/-", "").replace("₹", "").replace("Rs.", "").replace("Rs", "")
    nums = re.findall(r"\b(\d{3,6})\b", text)
    if not nums:
        return None
    # Take the last plausible price number
    val = int(nums[-1])
    if 150 <= val <= 999999:
        return val
    return None


def extract_and_enhance_image(doc, xref: int, out_path: Path) -> str:
    """
    Extract embedded image from PyMuPDF, trim flat PDF margins,
    upscale low-res images cleanly, apply studio lighting enhancement,
    and save as crisp WebP. Returns backdrop tone: 'dark', 'light', or 'ambient'.
    """
    base = doc.extract_image(xref)
    img_bytes = base["image"]
    img = Image.open(io.BytesIO(img_bytes))

    # Handle PDF soft mask (alpha channel) if present
    smask = base.get("smask", 0)
    if smask and smask > 0:
        try:
            mask_base = doc.extract_image(smask)
            mask_img = Image.open(io.BytesIO(mask_base["image"])).convert("L")
            if mask_img.size != img.size:
                mask_img = mask_img.resize(img.size, Image.Resampling.LANCZOS)
            img = img.convert("RGBA")
            img.putalpha(mask_img)
        except Exception:
            pass

    # Convert CMYK / P / RGBA cleanly to RGB
    if img.mode == "RGBA":
        # Composite onto crisp studio white unless image itself is mostly dark
        arr_a = np.asarray(img)
        alpha = arr_a[:, :, 3]
        vis = arr_a[alpha > 32][:, :3]
        bg_color = (255, 255, 255)
        if len(vis) > 0 and vis.mean() < 75:
            bg_color = (12, 12, 14)
        bg = Image.new("RGB", img.size, bg_color)
        bg.paste(img, mask=img.split()[3])
        img = bg
    elif img.mode != "RGB":
        img = img.convert("RGB")

    # Convert to numpy for smart border trimming & backdrop tone detection
    arr = np.asarray(img, dtype=np.uint8)
    h, w, _ = arr.shape

    # Sample border pixels (outer 6% frame) to determine studio tone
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

    # Trim uniform empty outer padding (up to 14% per edge)
    if h > 60 and w > 60:
        # Check if outer margins are near-white or near-black uniform strips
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
                pad_y = max(4, int(h * 0.025))
                pad_x = max(4, int(w * 0.025))
                y0 = max(0, min(int(h * 0.14), int(ys[0]) - pad_y))
                y1 = min(h, max(int(h * 0.86), int(ys[-1]) + 1 + pad_y))
                x0 = max(0, min(int(w * 0.14), int(xs[0]) - pad_x))
                x1 = min(w, max(int(w * 0.86), int(xs[-1]) + 1 + pad_x))
                if (y1 - y0) > h * 0.65 and (x1 - x0) > w * 0.65:
                    img = img.crop((x0, y0, x1, y1))
                    arr = np.asarray(img, dtype=np.uint8)
                    h, w, _ = arr.shape

    # Re-classify studio backdrop tone
    if border_lum < 42 and border_std < 48:
        tone = "dark"
    elif border_lum > 224 and border_std < 42:
        tone = "light"
    else:
        tone = "ambient"

    # Smart resize: upscale small thumbnails smoothly; cap oversized images at 880px
    max_dim = max(w, h)
    if max_dim < 560:
        scale = min(3.0, 580.0 / max_dim)
        img = img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
    elif max_dim > 880:
        scale = 880.0 / max_dim
        img = img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)

    # Studio Lighting Enhancement per backdrop tone
    f_arr = np.asarray(img, dtype=np.float32)

    if tone == "dark":
        # Clean velvet black floor (removes murky JPEG grey blocks) + crystal highlight sparkle
        # Smoothly map 0..14 down to 0..2, keep midtones/highlights vibrant
        f_arr = np.where(f_arr < 16.0, f_arr * 0.25, (f_arr - 12.0) * (255.0 / 243.0))
        f_arr = np.clip(f_arr, 0, 255)
        img = Image.fromarray(f_arr.astype(np.uint8), mode="RGB")
        img = ImageEnhance.Contrast(img).enhance(1.09)
        img = ImageEnhance.Color(img).enhance(1.13)
        img = ImageEnhance.Brightness(img).enhance(1.03)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=115, threshold=3))

    elif tone == "light":
        # Gently lift near-white studio haze toward clean pure studio backdrop
        # Preserve warm gold/metal midtones & sharpen fixture edges
        p98 = np.percentile(f_arr, 98)
        if 225 < p98 < 253:
            gain = min(1.06, 254.0 / p98)
            f_arr = np.clip(f_arr * gain, 0, 255)
        img = Image.fromarray(f_arr.astype(np.uint8), mode="RGB")
        img = ImageEnhance.Contrast(img).enhance(1.07)
        img = ImageEnhance.Color(img).enhance(1.11)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=100, threshold=3))

    else:
        # Interior / lifestyle photography: balanced gentle auto-contrast + warm richness + clarity
        auto = ImageOps.autocontrast(img, cutoff=0.4)
        img = Image.blend(img, auto, alpha=0.45)
        img = ImageEnhance.Contrast(img).enhance(1.06)
        img = ImageEnhance.Color(img).enhance(1.10)
        img = ImageEnhance.Brightness(img).enhance(1.02)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=95, threshold=3))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="WEBP", quality=85, method=4)
    return tone


def parse_slide_multi_variant(doc, cfg, img_cache):
    """Parse slide-style PDF with multiple MODEL NO. blocks per page (e.g., CHANDELIER_STC_1_NEW)."""
    products = []
    for pno, page in enumerate(doc):
        txt = page.get_text("text").strip()
        if not txt:
            continue
        imgs = [ii for ii in page.get_image_info(xrefs=True) if ii["width"] >= 80 and ii["height"] >= 80]
        if not imgs:
            continue
        # Sort images by y then x
        imgs.sort(key=lambda i: (round(i["bbox"][1] / 40), i["bbox"][0]))

        saved_imgs = []
        primary_tone = "dark"
        for idx_i, ii in enumerate(imgs):
            xref = ii["xref"]
            fname = f"{cfg['prefix']}_p{pno+1}_{idx_i+1}.webp"
            out_path = IMG_DIR / fname
            tone = extract_and_enhance_image(doc, xref, out_path)
            if idx_i == 0:
                primary_tone = tone
            saved_imgs.append(f"images/{fname}")

        # Split text into MODEL NO. sections
        chunks = re.split(r"(?=MODEL\s+NO\.?)", txt, flags=re.I)
        variants = []
        colors = set()
        light_sources = set()
        for ch in chunks:
            ch = ch.strip()
            if not ch:
                continue
            m_mod = re.search(r"MODEL\s+NO\.?\s*[:\-]*\s*([^\n]+)", ch, flags=re.I)
            if not m_mod:
                continue
            mod = clean_model_text(m_mod.group(1))
            m_col = re.search(r"(?:BODY\s*)?COLO?U?R\s*[:\-]*\s*([^\n]+)", ch, flags=re.I)
            col = clean_color(m_col.group(1)) if m_col else ""
            if col:
                colors.add(col)
            m_ls = re.search(r"(?:LIGHT\s*SOURCE|COLOR\s*TEMP)\s*[:\-]*\s*([^\n]+)", ch, flags=re.I)
            ls = strip_internal_codes(m_ls.group(1)).strip(" :-") if m_ls else ""
            if ls:
                light_sources.add(ls)
            m_pr = re.search(r"PRI[CZ]E\s*[:\-]*\s*([^\n]+)", ch, flags=re.I)
            pr = parse_price(m_pr.group(1)) if m_pr else None

            # Infer size label from model code e.g. CH1192/400 -> 400mm
            size_label = ""
            m_sz = re.search(r"/(\d{3,4}(?:\+\d{3,4})?(?:\s*LONG)?)\b", mod, flags=re.I)
            if m_sz:
                raw_sz = m_sz.group(1)
                size_label = f"{raw_sz}mm" if raw_sz.isdigit() else raw_sz

            variants.append({
                "model": mod,
                "size": size_label or mod,
                "color": col,
                "price": pr,
            })

        if not variants:
            continue

        # Base model name (strip /400 suffix if shared across variants)
        base_model = variants[0]["model"]
        if len(variants) > 1:
            parts = [v["model"].split("/")[0] for v in variants]
            if len(set(parts)) == 1:
                base_model = parts[0]

        prices = [v["price"] for v in variants if v["price"] is not None]
        min_price = min(prices) if prices else None
        max_price = max(prices) if prices else None

        specs = []
        if light_sources:
            specs.append(f"Light Source: {', '.join(sorted(light_sources))}")
        if len(variants) > 1:
            specs.append(f"{len(variants)} size options")

        products.append({
            "id": f"{cfg['prefix']}-{pno+1:03d}",
            "model": base_model,
            "name": f"{base_model} Crystal Chandelier",
            "category": cfg["category"],
            "collection": cfg["collection"],
            "color": ", ".join(sorted(colors)) if colors else "Gold",
            "specs": " • ".join(specs),
            "price": min_price,
            "priceMax": max_price if max_price != min_price else None,
            "variants": variants,
            "image": saved_imgs[0],
            "gallery": saved_imgs,
            "tone": primary_tone,
            "sourcePage": pno + 1,
        })
    return products


def parse_slide_single(doc, cfg, img_cache):
    """Parse 1-product-per-slide PDFs (Hanging Lights Part-2, Wall Lights Aug 2026)."""
    products = []
    for pno, page in enumerate(doc):
        txt = page.get_text("text").strip()
        if not txt:
            continue
        imgs = [ii for ii in page.get_image_info(xrefs=True) if ii["width"] >= 80 and ii["height"] >= 80]
        if not imgs:
            continue
        imgs.sort(key=lambda i: i["width"] * i["height"], reverse=True)
        xref = imgs[0]["xref"]
        fname = f"{cfg['prefix']}_p{pno+1}.webp"
        out_path = IMG_DIR / fname
        tone = extract_and_enhance_image(doc, xref, out_path)

        m_mod = re.search(r"MODEL\s+NO\.?\s*[:\-]*\s*([^\n]+)", txt, flags=re.I)
        mod = clean_model_text(m_mod.group(1)) if m_mod else f"{cfg['prefix'].upper()}-{pno+1}"

        # Body color may span lines before COLOR TEMP / PRICE
        m_col = re.search(
            r"(?:BODY\s*)?COLO?U?R\s*[:\-]*\s*(.+?)(?=\n\s*(?:COLOR\s*TEMP|LIGHT\s*SOURCE|PRI[CZ]E|SIZE|$))",
            txt,
            flags=re.I | re.S,
        )
        col = clean_color(m_col.group(1).replace("\n", " ")) if m_col else ""

        m_ct = re.search(r"(?:COLOR\s*TEMP|LIGHT\s*SOURCE)\s*[:\-]*\s*([^\n]+)", txt, flags=re.I)
        ct = strip_internal_codes(m_ct.group(1)).strip(" :-") if m_ct else ""

        m_pr = re.search(r"PRI[CZ]E\s*[:\-]*\s*([^\n]+)", txt, flags=re.I)
        pr = parse_price(m_pr.group(1)) if m_pr else None

        specs = []
        if ct:
            specs.append(f"Lamp / Socket: {ct}")

        cat_singular = "Hanging Light" if "Hanging" in cfg["category"] else "Wall Light"
        products.append({
            "id": f"{cfg['prefix']}-{pno+1:03d}",
            "model": mod,
            "name": f"{mod} {cat_singular}",
            "category": cfg["category"],
            "collection": cfg["collection"],
            "color": col,
            "specs": " • ".join(specs),
            "price": pr,
            "priceMax": None,
            "variants": [{"model": mod, "size": "", "color": col, "price": pr}],
            "image": f"images/{fname}",
            "gallery": [f"images/{fname}"],
            "tone": tone,
            "sourcePage": pno + 1,
        })
    return products


def cluster_vals(vals, tol=3.0):
    if not vals:
        return []
    vals = sorted(vals)
    clusters = [[vals[0]]]
    for v in vals[1:]:
        if v - clusters[-1][-1] <= tol:
            clusters[-1].append(v)
        else:
            clusters.append([v])
    return [sum(c) / len(c) for c in clusters]


def assign_col(x_mid, cols):
    for k, (x0, x1) in cols.items():
        if x0 <= x_mid <= x1:
            return k
    # nearest column fallback
    best_k, best_d = None, 1e9
    for k, (x0, x1) in cols.items():
        d = min(abs(x_mid - x0), abs(x_mid - x1))
        if d < best_d:
            best_d, best_k = d, k
    return best_k


def parse_table_pdf(doc, cfg, img_cache):
    """
    Parse grid-table PDFs using vector horizontal row boundaries & exact column X-ranges.
    Handles multi-variant sub-rows cleanly!
    """
    products = []
    px0, px1 = cfg["photo_col"]
    cols = cfg["cols"]
    prod_counter = 0

    for pno, page in enumerate(doc):
        txt = page.get_text("text").strip()
        if not txt:
            continue
        imgs = [
            ii for ii in page.get_image_info(xrefs=True)
            if ii["width"] >= 45 and ii["height"] >= 45
        ]
        if not imgs:
            continue

        # Find horizontal lines spanning across the photo column -> major product row dividers!
        drawings = page.get_drawings()
        major_ys = []
        sub_ys = []
        for d in drawings:
            r = d["rect"]
            if r.height < 3.5 and r.width > 50:
                # Check if it crosses most of the photo column
                overlap = min(r.x1, px1) - max(r.x0, px0)
                if overlap > (px1 - px0) * 0.55:
                    major_ys.append(r.y0)
                elif r.x0 >= px1 - 15 and r.width > 80:
                    sub_ys.append(r.y0)

        major_ys = cluster_vals(major_ys, tol=3.5)
        sub_ys = cluster_vals(sub_ys, tol=3.5)

        # On page 1, ignore header area above header_y
        min_y = cfg["header_y"] - 4.0 if pno == 0 else 20.0
        major_ys = [y for y in major_ys if y >= min_y]

        # Build row bands (y_top, y_bot)
        bands = []
        if len(major_ys) >= 2:
            for i in range(len(major_ys) - 1):
                if major_ys[i + 1] - major_ys[i] > 35:
                    bands.append((major_ys[i], major_ys[i + 1]))
        else:
            # Fallback: build bands directly around sorted image Y ranges
            imgs_sorted = sorted(imgs, key=lambda i: i["bbox"][1])
            for idx_m, ii in enumerate(imgs_sorted):
                yt = ii["bbox"][1] - 12 if idx_m == 0 else (imgs_sorted[idx_m - 1]["bbox"][3] + ii["bbox"][1]) / 2
                yb = ii["bbox"][3] + 15 if idx_m == len(imgs_sorted) - 1 else (ii["bbox"][3] + imgs_sorted[idx_m + 1]["bbox"][1]) / 2
                bands.append((max(min_y, yt), yb))

        words = page.get_text("words")
        # Filter out header/title words on page 1
        words = [w for w in words if w[1] >= min_y]

        for (y_top, y_bot) in bands:
            # Find images whose vertical center falls in this row band
            row_imgs = [
                ii for ii in imgs
                if y_top - 8 <= (ii["bbox"][1] + ii["bbox"][3]) / 2 <= y_bot + 8
            ]
            if not row_imgs:
                continue
            row_imgs.sort(key=lambda i: (i["bbox"][1], i["bbox"][0]))

            # Find words in this row band
            row_words = [
                w for w in words
                if y_top - 4 <= (w[1] + w[3]) / 2 <= y_bot + 4
            ]
            if not row_words:
                continue

            # Check if there are internal sub-row dividers (for multi-size/finish variants!)
            inner_subs = [sy for sy in sub_ys if y_top + 18 < sy < y_bot - 18]
            sub_bands = []
            if inner_subs:
                edges = [y_top] + inner_subs + [y_bot]
                for i in range(len(edges) - 1):
                    sub_bands.append((edges[i], edges[i + 1]))
            else:
                sub_bands = [(y_top, y_bot)]

            # Extract text per column for each sub-band
            def get_col_texts(wlist):
                buckets = {k: [] for k in cols}
                for w in wlist:
                    xmid = (w[0] + w[2]) / 2
                    col_k = assign_col(xmid, cols)
                    if col_k:
                        buckets[col_k].append(w)
                out = {}
                for k, wl in buckets.items():
                    wl.sort(key=lambda x: (round(x[1] / 6), x[0]))
                    out[k] = " ".join(x[4] for x in wl).strip()
                return out

            full_cols = get_col_texts(row_words)

            # Skip accidental header rows
            joined_all = " ".join(full_cols.values()).upper()
            if "PHOTO" in joined_all and "MODEL NO" in joined_all:
                continue
            if "FACTORY" in joined_all and "PRODUCT NAME" in joined_all:
                continue

            variants = []
            for (sy0, sy1) in sub_bands:
                sw = [w for w in row_words if sy0 - 3 <= (w[1] + w[3]) / 2 <= sy1 + 3]
                sc = get_col_texts(sw)
                # Build variant fields depending on columns present
                v_item = clean_model_text(
                    sc.get("item") or sc.get("deco_model") or sc.get("model") or sc.get("alt_model") or ""
                )
                # Fallback to row-level model if sub-row omitted it
                if not v_item:
                    v_item = clean_model_text(
                        full_cols.get("item") or full_cols.get("deco_model") or full_cols.get("model") or full_cols.get("alt_model") or ""
                    )
                v_price = parse_price(sc.get("price", ""))
                v_color = clean_color(sc.get("color", "") or full_cols.get("color", ""))
                v_size = strip_internal_codes(sc.get("size", "") or full_cols.get("size", ""))

                # Special check for STC_1 where alt_model/item may contain size after /
                if not v_size and "/" in v_item:
                    after = v_item.split("/", 1)[1].strip()
                    if re.search(r"\d", after):
                        v_size = after

                if v_item or v_price is not None:
                    variants.append({
                        "model": v_item,
                        "size": v_size,
                        "color": v_color,
                        "price": v_price,
                    })

            # Handle multi-variant rows in STC_1 where two prices appear without sub_ys (stacked lines)
            if len(variants) == 1 and cfg["prefix"] == "ch1":
                price_words = [
                    w for w in row_words
                    if cols["price"][0] <= (w[0] + w[2]) / 2 <= cols["price"][1]
                    and re.fullmatch(r"\d{3,6}", w[4].replace(",", ""))
                ]
                if len(price_words) > 1:
                    # Cluster by Y of each price word
                    price_words.sort(key=lambda w: w[1])
                    rebuilt = []
                    for idx_pw, pw in enumerate(price_words):
                        py = (pw[1] + pw[3]) / 2
                        py_lo = y_top if idx_pw == 0 else (py + (price_words[idx_pw - 1][1] + price_words[idx_pw - 1][3]) / 2) / 2
                        py_hi = y_bot if idx_pw == len(price_words) - 1 else (py + (price_words[idx_pw + 1][1] + price_words[idx_pw + 1][3]) / 2) / 2
                        sw = [w for w in row_words if py_lo <= (w[1] + w[3]) / 2 <= py_hi]
                        sc = get_col_texts(sw)
                        vm = clean_model_text(sc.get("item") or sc.get("alt_model") or variants[0]["model"])
                        vp = parse_price(pw[4])
                        vs = vm.split("/", 1)[1].strip() if "/" in vm else ""
                        rebuilt.append({"model": vm, "size": vs, "color": "", "price": vp})
                    if rebuilt:
                        variants = rebuilt

            if not variants:
                continue

            # Save product image(s)
            prod_counter += 1
            saved_imgs = []
            primary_tone = "light"
            for idx_i, ii in enumerate(row_imgs):
                xref = ii["xref"]
                fname = f"{cfg['prefix']}_{prod_counter:03d}" + (f"_{idx_i+1}" if idx_i > 0 else "") + ".webp"
                out_path = IMG_DIR / fname
                tone = extract_and_enhance_image(doc, xref, out_path)
                if idx_i == 0:
                    primary_tone = tone
                saved_imgs.append(f"images/{fname}")

            # Pick cleanest display model
            base_model = variants[0]["model"]
            if not base_model:
                sr = full_cols.get("sr", str(prod_counter))
                base_model = f"DC-{cfg['prefix'].upper()}-{sr}"

            if len(variants) > 1:
                prefixes = [v["model"].split("/")[0].strip() for v in variants if v["model"]]
                if prefixes and len(set(prefixes)) == 1:
                    base_model = prefixes[0]

            # Clean finish/color
            color_set = []
            for v in variants:
                if v["color"] and v["color"] not in color_set:
                    color_set.append(v["color"])
            # Also infer color from model tokens in Double Height / Hanging (e.g. GD, CH, BK)
            if not color_set:
                raw_m = full_cols.get("model", "") + " " + full_cols.get("item", "")
                for code, cname in [("GD", "Gold"), ("CH", "Chrome"), ("BK", "Black"), ("RGD", "Rose Gold")]:
                    if re.search(rf"(?:^|[\s\-/]){code}(?:$|[\s\-/])", raw_m):
                        if cname not in color_set:
                            color_set.append(cname)

            # Build readable specs
            specs_parts = []
            raw_type = strip_internal_codes(full_cols.get("type", ""))
            if raw_type and raw_type.upper() not in ("LED WALL LAMP", "LED WALL LIGHT"):
                specs_parts.append(raw_type.title())
            elif raw_type:
                specs_parts.append("LED Wall Lamp")

            raw_size = strip_internal_codes(full_cols.get("size", ""))
            if raw_size:
                specs_parts.append(re.sub(r"\s+", " ", raw_size))
            elif len(variants) > 1:
                szs = [v["size"] for v in variants if v["size"]]
                if szs:
                    specs_parts.append("Sizes: " + " / ".join(dict.fromkeys(szs)))

            # Check for SOLAR keyword in bollards
            if "SOLAR" in joined_all:
                specs_parts.append("Solar Powered")

            prices = [v["price"] for v in variants if v["price"] is not None]
            min_price = min(prices) if prices else None
            max_price = max(prices) if prices else None

            cat_labels = {
                "Chandeliers": "Chandelier",
                "Double Height Chandeliers": "Double Height Chandelier",
                "Hanging Lights": "Hanging Light",
                "Long Stair Hangings": "Staircase Hanging Light",
                "Wall Lights": "Wall Light",
                "Gate Lights": "Gate Light",
                "Bollards": "Bollard Light",
            }

            # Strip trailing color abbreviation from model display if redundant
            display_model = re.sub(r"\b(?:GD|CH)\b$", "", base_model).strip(" -/") or base_model

            products.append({
                "id": f"{cfg['prefix']}-{prod_counter:03d}",
                "model": display_model,
                "name": f"{display_model} {cat_labels.get(cfg['category'], 'Light')}",
                "category": cfg["category"],
                "collection": cfg["collection"],
                "color": ", ".join(color_set),
                "specs": " • ".join(dict.fromkeys(specs_parts)),
                "price": min_price,
                "priceMax": max_price if max_price != min_price else None,
                "variants": variants,
                "image": saved_imgs[0],
                "gallery": saved_imgs,
                "tone": primary_tone,
                "sourcePage": pno + 1,
            })

    return products


def main():
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(glob.glob(f"{UPLOAD_ROOT}/*/*.pdf"))
    all_products = []
    img_cache = {}
    stats = []

    for cfg in PDF_CONFIGS:
        matched = [f for f in pdf_files if cfg["match"] in os.path.basename(f)]
        if not matched:
            print(f"WARNING: No PDF matched {cfg['match']}")
            continue
        pdf_path = matched[0]
        doc = pymupdf.open(pdf_path)
        if cfg["type"] == "slide_multi_variant":
            items = parse_slide_multi_variant(doc, cfg, img_cache)
        elif cfg["type"] == "slide_single":
            items = parse_slide_single(doc, cfg, img_cache)
        else:
            items = parse_table_pdf(doc, cfg, img_cache)

        priced = sum(1 for p in items if p["price"] is not None)
        multi = sum(1 for p in items if len(p["variants"]) > 1)
        print(f"[OK] {os.path.basename(pdf_path):52s} -> {len(items):3d} products ({priced:3d} priced, {multi:2d} multi-variant)")
        all_products.extend(items)
        stats.append({
            "file": os.path.basename(pdf_path),
            "category": cfg["category"],
            "collection": cfg["collection"],
            "count": len(items),
            "priced": priced,
        })

    # Compute category counts & metadata
    cat_order = [
        "Chandeliers",
        "Double Height Chandeliers",
        "Hanging Lights",
        "Long Stair Hangings",
        "Wall Lights",
        "Gate Lights",
        "Bollards",
    ]
    categories = []
    for c in cat_order:
        c_items = [p for p in all_products if p["category"] == c]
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

    payload = {
        "brand": {
            "name": "DECOON Lights",
            "website": "https://decoonlights.com/",
            "phone": "+91 98144 41802",
            "phoneAlt": "+91 98768 96819",
            "whatsapp": "919814441802",
            "email": "info@decoonlights.com",
            "locations": [
                "123, Opposite Siya Ram Opticals, Focal Point, Ludhiana, 141003",
                "Building Number 601, Main Road Versova, Mumbai",
                "NCN Town, Guzhen Market, China",
            ],
        },
        "summary": {
            "totalProducts": len(all_products),
            "totalCategories": len(categories),
            "pricedProducts": sum(1 for p in all_products if p["price"] is not None),
            "priceOnRequest": sum(1 for p in all_products if p["price"] is None),
        },
        "categories": categories,
        "products": all_products,
    }

    out_json = DATA_DIR / "products.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    total_img_mb = sum(p.stat().st_size for p in IMG_DIR.glob("*.webp")) / (1024 * 1024)
    print(f"\nDONE: {len(all_products)} products | {len(list(IMG_DIR.glob('*.webp')))} WebP images ({total_img_mb:.2f} MB) | JSON: {out_json.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()
