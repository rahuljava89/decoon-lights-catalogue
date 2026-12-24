#!/usr/bin/env python3
"""
Extract DECOON Decorative LED Fans and Table Lamps PDFs, studio-enhance all photos
to crisp WebP, strip internal codes, and merge cleanly into data/products.json.
"""

import io
import json
import re
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

ROOT = Path("/home/antigravity/decoon-lights-catalogue")
IMG_DIR = ROOT / "images"
DATA_PATH = ROOT / "data/products.json"

FAN_PDF = "/home/antigravity/upload/bf3c3724-c34d-4d0e-bf95-704fdf5b1692/LED_FAN_NEW_LIST_8-11-25-cuuzms.pdf"
LAMP_PDF = "/home/antigravity/upload/bf3c3724-c34d-4d0e-bf95-704fdf5b1692/DECOON_STC_7_TABLE_LAMP_NEW_4-9h6cx9.pdf"


def strip_internal_codes(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"\(\s*[A-Za-z]?\d{2,6}[A-Za-z]?\s*\)", " ", text)
    text = re.sub(r"\(\s*\)", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_price(text: str):
    if not text:
        return None
    text = strip_internal_codes(text).replace(",", "").replace("/-", "").replace("₹", "")
    nums = re.findall(r"\b(\d{3,6})\b", text)
    if not nums:
        return None
    val = int(nums[-1])
    return val if 150 <= val <= 999999 else None


def cluster_vals(vals, tol=3.5):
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
    return None


def extract_and_enhance_image(doc, xref: int, out_path: Path) -> str:
    base = doc.extract_image(xref)
    img = Image.open(io.BytesIO(base["image"]))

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

    if img.mode == "RGBA":
        arr_a = np.asarray(img)
        vis = arr_a[arr_a[:, :, 3] > 32][:, :3]
        bg_color = (12, 12, 14) if (len(vis) > 0 and vis.mean() < 75) else (255, 255, 255)
        bg = Image.new("RGB", img.size, bg_color)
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
                pad_y, pad_x = max(4, int(h * 0.025)), max(4, int(w * 0.025))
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

    max_dim = max(w, h)
    if max_dim < 560:
        scale = min(3.0, 580.0 / max_dim)
        img = img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
    elif max_dim > 880:
        scale = 880.0 / max_dim
        img = img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)

    f_arr = np.asarray(img, dtype=np.float32)
    if tone == "dark":
        f_arr = np.where(f_arr < 16.0, f_arr * 0.25, (f_arr - 12.0) * (255.0 / 243.0))
        img = Image.fromarray(np.clip(f_arr, 0, 255).astype(np.uint8), mode="RGB")
        img = ImageEnhance.Contrast(img).enhance(1.09)
        img = ImageEnhance.Color(img).enhance(1.13)
        img = ImageEnhance.Brightness(img).enhance(1.03)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=115, threshold=3))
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


def clean_fan_finish(raw: str) -> str:
    raw = strip_internal_codes(raw)
    if not raw:
        return ""
    # Clean spacing & Title Case while preserving acronyms like ABS, LED, RGB, BLDC, DC
    raw = re.sub(r"\s*\+\s*", " + ", raw)
    raw = re.sub(r"\bWOODE\s+N\b", "Wooden", raw, flags=re.I)
    words = []
    acronyms = {"ABS", "LED", "RGB", "DC", "AC", "BLDC", "WW", "WH"}
    for w in raw.split():
        wu = w.upper()
        if wu in acronyms:
            words.append(wu)
        elif wu == "GOLDEN":
            words.append("Gold")
        elif wu == "BLK":
            words.append("Black")
        else:
            words.append(w.capitalize())
    return " ".join(words).strip()


def extract_fans():
    doc = pymupdf.open(FAN_PDF)
    cols = {
        "sr": (0, 77.8),
        "model": (77.8, 151.9),
        "photo": (151.9, 367.9),
        "size": (367.9, 417.8),
        "motor": (417.8, 479.0),
        "voltage": (479.0, 537.0),
        "color": (537.0, 632.0),
        "remote": (632.0, 715.1),
        "price": (715.1, 860.0),
    }
    px0, px1 = cols["photo"]
    items = []
    counter = 0

    for pno, page in enumerate(doc):
        txt = page.get_text("text").strip()
        if not txt:
            continue
        min_y = 228.0 if pno == 0 else 40.0
        imgs = [
            ii for ii in page.get_image_info(xrefs=True)
            if ii["width"] >= 60 and ii["height"] >= 60
            and (ii["bbox"][1] + ii["bbox"][3]) / 2 >= min_y
            and (ii["bbox"][0] + ii["bbox"][2]) / 2 >= px0 - 15
            and (ii["bbox"][0] + ii["bbox"][2]) / 2 <= px1 + 15
        ]
        if not imgs:
            continue

        major_ys = []
        for d in page.get_drawings():
            r = d["rect"]
            if r.height < 3.5 and r.width > 120:
                overlap = min(r.x1, px1) - max(r.x0, px0)
                if overlap > (px1 - px0) * 0.55 and r.y0 >= min_y - 4:
                    major_ys.append(r.y0)
        major_ys = cluster_vals(major_ys, tol=3.5)

        bands = []
        if len(major_ys) >= 2:
            for i in range(len(major_ys) - 1):
                if major_ys[i + 1] - major_ys[i] > 45:
                    bands.append((major_ys[i], major_ys[i + 1]))
        else:
            imgs_s = sorted(imgs, key=lambda i: i["bbox"][1])
            for idx_m, ii in enumerate(imgs_s):
                yt = max(min_y, ii["bbox"][1] - 10)
                yb = ii["bbox"][3] + 10
                bands.append((yt, yb))

        words = [w for w in page.get_text("words") if w[1] >= min_y]

        for (y_top, y_bot) in bands:
            row_imgs = [
                ii for ii in imgs
                if y_top - 8 <= (ii["bbox"][1] + ii["bbox"][3]) / 2 <= y_bot + 8
            ]
            if not row_imgs:
                continue
            row_imgs.sort(key=lambda i: i["width"] * i["height"], reverse=True)

            row_words = [w for w in words if y_top - 5 <= (w[1] + w[3]) / 2 <= y_bot + 5]
            buckets = {k: [] for k in cols}
            for w in row_words:
                ck = assign_col((w[0] + w[2]) / 2, cols)
                if ck:
                    buckets[ck].append(w)
            cvals = {}
            for k, wl in buckets.items():
                wl.sort(key=lambda x: (round(x[1] / 6), x[0]))
                cvals[k] = " ".join(x[4] for x in wl).strip()

            raw_model = strip_internal_codes(cvals.get("model", ""))
            raw_model = re.sub(r"\bWOODE\s+N\b", "WOODEN", raw_model, flags=re.I)
            if not raw_model and not cvals.get("price"):
                continue

            counter += 1
            saved_imgs = []
            primary_tone = "light"
            for idx_i, ii in enumerate(row_imgs):
                fname = f"fan_{counter:03d}" + (f"_{idx_i+1}" if idx_i > 0 else "") + ".webp"
                tone = extract_and_enhance_image(doc, ii["xref"], IMG_DIR / fname)
                if idx_i == 0:
                    primary_tone = tone
                saved_imgs.append(f"images/{fname}")

            model = raw_model or f"DF-{counter:03d}"
            price = parse_price(cvals.get("price", ""))
            finish = clean_fan_finish(cvals.get("color", ""))
            size_str = re.sub(r"(\d+)\s*INCH", r'\1"', strip_internal_codes(cvals.get("size", "")), flags=re.I)
            motor = strip_internal_codes(cvals.get("motor", "")).replace("*", "×").replace(" ", "")
            volt = strip_internal_codes(cvals.get("voltage", "")).upper()
            remote = strip_internal_codes(cvals.get("remote", ""))

            specs_parts = []
            if size_str:
                specs_parts.append(f"Sweep: {size_str}")
            if motor:
                specs_parts.append(f"Motor: {motor}")
            if volt:
                specs_parts.append(volt)
            if remote:
                specs_parts.append(remote.title())

            items.append({
                "id": f"fan-{counter:03d}",
                "model": model,
                "name": f"{model} LED Decorative Fan",
                "category": "Decorative Fans",
                "collection": "Designer LED Ceiling Fans",
                "color": finish,
                "specs": " • ".join(specs_parts),
                "price": price,
                "priceMax": None,
                "variants": [{"model": model, "size": size_str, "color": finish, "price": price}],
                "image": saved_imgs[0],
                "gallery": saved_imgs,
                "tone": primary_tone,
                "sourcePage": pno + 1,
            })

    return items


def extract_table_lamps():
    doc = pymupdf.open(LAMP_PDF)
    cols = {
        "sr": (0, 100.1),
        "model": (100.1, 187.7),
        "photo": (187.7, 341.0),
        "price": (341.0, 500.0),
    }
    px0, px1 = cols["photo"]
    items = []
    counter = 0

    for pno, page in enumerate(doc):
        txt = page.get_text("text").strip()
        if not txt:
            continue
        min_y = 180.0 if pno == 0 else 45.0
        # Filter out off-page clipped top images (y_center < min_y)
        imgs = [
            ii for ii in page.get_image_info(xrefs=True)
            if ii["width"] >= 60 and ii["height"] >= 60
            and (ii["bbox"][1] + ii["bbox"][3]) / 2 >= min_y
            and (ii["bbox"][0] + ii["bbox"][2]) / 2 >= px0 - 15
            and (ii["bbox"][0] + ii["bbox"][2]) / 2 <= px1 + 15
        ]
        if not imgs:
            continue

        major_ys = []
        for d in page.get_drawings():
            r = d["rect"]
            if r.height < 3.5 and r.width > 100:
                overlap = min(r.x1, px1) - max(r.x0, px0)
                if overlap > (px1 - px0) * 0.55 and r.y0 >= min_y - 4:
                    major_ys.append(r.y0)
        major_ys = cluster_vals(major_ys, tol=3.5)

        bands = []
        if len(major_ys) >= 2:
            for i in range(len(major_ys) - 1):
                if major_ys[i + 1] - major_ys[i] > 45:
                    bands.append((major_ys[i], major_ys[i + 1]))
        else:
            imgs_s = sorted(imgs, key=lambda i: i["bbox"][1])
            for ii in imgs_s:
                bands.append((max(min_y, ii["bbox"][1] - 10), ii["bbox"][3] + 10))

        words = [w for w in page.get_text("words") if w[1] >= min_y]

        for (y_top, y_bot) in bands:
            row_imgs = [
                ii for ii in imgs
                if y_top - 8 <= (ii["bbox"][1] + ii["bbox"][3]) / 2 <= y_bot + 8
            ]
            if not row_imgs:
                continue
            row_imgs.sort(key=lambda i: i["width"] * i["height"], reverse=True)

            row_words = [w for w in words if y_top - 5 <= (w[1] + w[3]) / 2 <= y_bot + 5]
            buckets = {k: [] for k in cols}
            for w in row_words:
                ck = assign_col((w[0] + w[2]) / 2, cols)
                if ck:
                    buckets[ck].append(w)
            cvals = {}
            for k, wl in buckets.items():
                wl.sort(key=lambda x: (round(x[1] / 6), x[0]))
                cvals[k] = " ".join(x[4] for x in wl).strip()

            model = strip_internal_codes(cvals.get("model", ""))
            price = parse_price(cvals.get("price", ""))
            if not model and price is None:
                continue

            counter += 1
            saved_imgs = []
            primary_tone = "ambient"
            for idx_i, ii in enumerate(row_imgs):
                fname = f"tlp_{counter:03d}" + (f"_{idx_i+1}" if idx_i > 0 else "") + ".webp"
                tone = extract_and_enhance_image(doc, ii["xref"], IMG_DIR / fname)
                if idx_i == 0:
                    primary_tone = tone
                saved_imgs.append(f"images/{fname}")

            model = model or f"TL-{counter:03d}"
            items.append({
                "id": f"tlp-{counter:03d}",
                "model": model,
                "name": f"{model} Designer Table Lamp",
                "category": "Table Lamps",
                "collection": "Designer Table & Bedside Lamps",
                "color": "",
                "specs": "Decorative Table Lamp",
                "price": price,
                "priceMax": None,
                "variants": [{"model": model, "size": "", "color": "", "price": price}],
                "image": saved_imgs[0],
                "gallery": saved_imgs,
                "tone": primary_tone,
                "sourcePage": pno + 1,
            })

    return items


def main():
    fans = extract_fans()
    lamps = extract_table_lamps()
    print(f"[OK] Decorative Fans: {len(fans)} extracted ({sum(1 for x in fans if x['price'])} priced)")
    print(f"[OK] Table Lamps:     {len(lamps)} extracted ({sum(1 for x in lamps if x['price'])} priced)")

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    # Idempotent: remove previous fan-* / tlp-* entries before appending
    products = [p for p in data["products"] if not (p["id"].startswith("fan-") or p["id"].startswith("tlp-"))]
    products.extend(fans)
    products.extend(lamps)

    cover_overrides = {
        "Chandeliers": ("images/chn_p1_1.webp", "dark"),
        "Double Height Chandeliers": ("images/dhc_002.webp", "ambient"),
        "Hanging Lights": ("images/hn2_p1.webp", "ambient"),
        "Long Stair Hangings": ("images/str_001.webp", "ambient"),
        "Wall Lights": ("images/xl_013.webp", "ambient"),
        "Decorative Fans": (fans[0]["image"], fans[0]["tone"]) if fans else ("images/fan_001.webp", "ambient"),
        "Table Lamps": (lamps[0]["image"], lamps[0]["tone"]) if lamps else ("images/tlp_001.webp", "ambient"),
        "Gate Lights": ("images/xl_ai_myz3007.webp", "ambient"),
        "Bollards": ("images/bld_002.webp", "ambient"),
        "Outdoor & Step Lights": ("images/xl_001.webp", "ambient"),
    }

    cat_order = [
        "Chandeliers",
        "Double Height Chandeliers",
        "Hanging Lights",
        "Long Stair Hangings",
        "Wall Lights",
        "Decorative Fans",
        "Table Lamps",
        "Gate Lights",
        "Bollards",
        "Outdoor & Step Lights",
    ]
    categories = []
    for c in cat_order:
        c_items = [p for p in products if p["category"] == c]
        if c_items:
            prices = [p["price"] for p in c_items if p["price"] is not None]
            cov_img, cov_tone = cover_overrides.get(c, (c_items[0]["image"], c_items[0]["tone"]))
            categories.append({
                "name": c,
                "slug": re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-"),
                "count": len(c_items),
                "minPrice": min(prices) if prices else None,
                "maxPrice": max(prices) if prices else None,
                "coverImage": cov_img,
                "coverTone": cov_tone,
            })

    data["products"] = products
    data["categories"] = categories
    data["summary"] = {
        "totalProducts": len(products),
        "totalCategories": len(categories),
        "pricedProducts": sum(1 for p in products if p["price"] is not None),
        "priceOnRequest": sum(1 for p in products if p["price"] is None),
        "newArrivals": sum(1 for p in products if p.get("isNew")),
    }

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"\nTOTAL CATALOGUE: {len(products)} products across {len(categories)} categories")
    print("Sample fans:", [(x["id"], x["model"], x["color"], x["price"], x["specs"]) for x in fans[:5]])
    print("Sample lamps:", [(x["id"], x["model"], x["price"]) for x in lamps[:5]])


if __name__ == "__main__":
    main()
