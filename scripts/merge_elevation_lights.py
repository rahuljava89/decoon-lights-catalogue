#!/usr/bin/env python3
"""
Extract all 55 Elevation Lights from NEW_ELEVATION_LIGHTS_12-12-25 PDF,
studio-enhance images to crisp WebP, strip all internal dealer/cost codes,
apply the DECOON LIGHTS™ v2 watermark, and merge into data/products.json.
"""

from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

ROOT = Path("/home/antigravity/decoon-lights-catalogue")
IMG_DIR = ROOT / "images"
DATA_PATH = ROOT / "data/products.json"
PDF_PATH = "/home/antigravity/upload/56c1fcc5-aa28-44ac-aa0c-1c9bd2b773b0/NEW_ELEVATION_LIGHTS_12-12-25-8so41f.pdf"

sys.path.insert(0, str(ROOT / "scripts"))
import watermark_images as wm  # noqa: E402


# Verified catalog table for all 55 unique items (S NO. 1..55) mapped to their exact PDF page (0-indexed)
# and image xref. Internal dealer/cost codes in brackets (e.g. (9), (0614), (G0928), D0929) are excluded.
ELEVATION_CATALOG = [
    # Page 1
    {"sno": 1, "page": 1, "xref": 8, "model": "MY210/2W", "name": "MY210/2W LED Elevation Light", "color": "Black", "specs": "2W LED · 3000K Warm White · Outdoor Elevation", "variants": [{"model": "MY210/2W", "size": "2W", "color": "Black · 3000K", "price": 250}]},
    {"sno": 2, "page": 1, "xref": 11, "model": "MY210 SLEEK", "name": "MY210 Sleek LED Elevation Light", "color": "Black", "specs": "Sleek Series · 3000K Warm White · Architectural Wall", "variants": [{"model": "MY210 SLEEK", "size": "Sleek LED", "color": "Black · 3000K", "price": 350}]},
    {"sno": 3, "page": 1, "xref": 9, "model": "MY210/4W", "name": "MY210/4W LED Elevation Light", "color": "Black", "specs": "4W LED · 3000K Warm White · Outdoor Elevation", "variants": [{"model": "MY210/4W", "size": "4W Warm White", "color": "Black · 3000K", "price": 350}]},
    {"sno": 4, "page": 1, "xref": 10, "model": "MY210/4W RGB", "name": "MY210/4W RGB Elevation Light", "color": "Black", "specs": "4W LED · RGB Multi-Color · Outdoor Elevation", "variants": [{"model": "MY210/4W RGB", "size": "4W RGB", "color": "Black · RGB", "price": 400}]},
    {"sno": 5, "page": 1, "xref": 12, "model": "MY1K/3W (601)", "name": "MY1K/3W Architectural Elevation Light", "color": "Black", "specs": "3W LED · 3000K Warm White · Model 601", "variants": [{"model": "MY1K/3W (601)", "size": "3W", "color": "Black · 3000K", "price": 200}]},
    # Page 2
    {"sno": 6, "page": 2, "xref": 19, "model": "MY2K/3+3W (602)", "name": "MY2K/3+3W Up-Down Elevation Light", "color": "Black", "specs": "3+3W Dual Beam · 3000K Warm White · Model 602", "variants": [{"model": "MY2K/3+3W (602)", "size": "3+3W", "color": "Black · 3000K", "price": 250}]},
    {"sno": 7, "page": 2, "xref": 15, "model": "MY732/2×1W+2W", "name": "MY732 Multi-Beam Elevation Light", "color": "Black", "specs": "2×1W + 2W LED · 3000K Warm White · Facade Accent", "variants": [{"model": "MY732/2×1W+2W", "size": "2×1W+2W", "color": "Black · 3000K", "price": 350}]},
    {"sno": 8, "page": 2, "xref": 17, "model": "MY707 2WAY", "name": "MY707 2-Way RGB Elevation Light", "color": "Black", "specs": "2-Way Beam · RGB Color · Outdoor Facade", "variants": [{"model": "MY707 2WAY", "size": "2-Way RGB", "color": "Black · RGB", "price": 400}]},
    {"sno": 9, "page": 2, "xref": 18, "model": "MY715/2W", "name": "MY715/2W Slim Elevation Light", "color": "Black", "specs": "2W LED · Warm White · Architectural Facade", "variants": [{"model": "MY715/2W", "size": "2W", "color": "Black · Warm White", "price": 300}]},
    {"sno": 10, "page": 2, "xref": 16, "model": "MY8009/2W", "name": "MY8009/2W LED Elevation Light", "color": "Black", "specs": "2W LED · 3000K Warm White · Exterior Wall", "variants": [{"model": "MY8009/2W", "size": "2W", "color": "Black · 3000K", "price": 250}]},
    # Page 3
    {"sno": 11, "page": 3, "xref": 22, "model": "MY8008/4W", "name": "MY8008/4W LED Elevation Light", "color": "Black", "specs": "4W LED · 3000K Warm White · Exterior Wall", "variants": [{"model": "MY8008/4W", "size": "4W", "color": "Black · 3000K", "price": 350}]},
    {"sno": 12, "page": 3, "xref": 23, "model": "MY729/12W", "name": "MY729/12W High-Output Elevation Light", "color": "Black", "specs": "12W LED · 3000K Warm White · Facade Washer", "variants": [{"model": "MY729/12W", "size": "12W", "color": "Black · 3000K", "price": 595}]},
    {"sno": 13, "page": 3, "xref": 24, "model": "MY241/12W", "name": "MY241/12W Architectural Elevation Light", "color": "Black", "specs": "12W LED · 3000K Warm White · Outdoor Facade", "variants": [{"model": "MY241/12W", "size": "12W", "color": "Black · 3000K", "price": 595}]},
    {"sno": 14, "page": 3, "xref": 25, "model": "MY711/1+1W", "name": "MY711/1+1W Up-Down Elevation Light", "color": "Black", "specs": "1+1W Dual Beam · 3000K Warm White · Compact Wall", "variants": [{"model": "MY711/1+1W", "size": "1+1W", "color": "Black · 3000K", "price": 300}]},
    {"sno": 15, "page": 3, "xref": 26, "model": "MY761/1+1W", "name": "MY761/1+1W Up-Down Elevation Light", "color": "Black", "specs": "1+1W Dual Beam · 3000K Warm White · Compact Wall", "variants": [{"model": "MY761/1+1W", "size": "1+1W", "color": "Black · 3000K", "price": 250}]},
    {"sno": 16, "page": 3, "xref": 27, "model": "MY12B/1+1W (854)", "name": "MY12B/1+1W Dual-Beam Elevation Light", "color": "Black", "specs": "1+1W Dual Beam · 3000K Warm White · Model 854", "variants": [{"model": "MY12B/1+1W (854)", "size": "1+1W", "color": "Black · 3000K", "price": 250}]},
    # Page 4
    {"sno": 17, "page": 4, "xref": 30, "model": "MY12B/2+2W (855)", "name": "MY12B/2+2W Dual-Beam Elevation Light", "color": "Black", "specs": "2+2W Dual Beam · 3000K Warm White · Model 855", "variants": [{"model": "MY12B/2+2W (855)", "size": "2+2W", "color": "Black · 3000K", "price": 300}]},
    {"sno": 18, "page": 4, "xref": 31, "model": "MY209/4+3W", "name": "MY209/4+3W Architectural Elevation Light", "color": "Black", "specs": "4+3W Asymmetric Beam · 3000K Warm White", "variants": [{"model": "MY209/4+3W", "size": "4+3W", "color": "Black · 3000K", "price": 450}]},
    {"sno": 19, "page": 4, "xref": 32, "model": "MY3022/2+2W", "name": "MY3022/2+2W Dual-Beam Elevation Light", "color": "Black", "specs": "2+2W Up-Down LED · Available in Warm White & RGB", "variants": [
        {"model": "MY3022/2+2W WW", "size": "Warm White", "color": "Black · Warm White", "price": 395},
        {"model": "MY3022/2+2W RGB", "size": "RGB", "color": "Black · RGB", "price": 450},
    ]},
    {"sno": 20, "page": 4, "xref": 33, "model": "MY208/1W", "name": "MY208/1W Accent Elevation Light", "color": "Black", "specs": "1W LED · Warm White · Architectural Accent", "variants": [{"model": "MY208/1W", "size": "1W", "color": "Black · Warm White", "price": 250}]},
    {"sno": 21, "page": 4, "xref": 34, "model": "MY771/2W", "name": "MY771/2W Architectural Elevation Light", "color": "Black", "specs": "2W LED · Warm White · Exterior Facade", "variants": [{"model": "MY771/2W", "size": "2W", "color": "Black · Warm White", "price": 495}]},
    {"sno": 22, "page": 4, "xref": 35, "model": "MY716/4W", "name": "MY716/4W Architectural Elevation Light", "color": "Black", "specs": "4W LED · Warm White · Exterior Facade", "variants": [{"model": "MY716/4W", "size": "4W", "color": "Black · Warm White", "price": 395}]},
    # Page 5
    {"sno": 23, "page": 5, "xref": 38, "model": "MY2032/2+1W", "name": "MY2032/2+1W Multi-Beam Elevation Light", "color": "Black", "specs": "2+1W LED · Warm White · Facade Accent", "variants": [{"model": "MY2032/2+1W", "size": "2+1W", "color": "Black · Warm White", "price": 350}]},
    {"sno": 24, "page": 5, "xref": 39, "model": "MY2032/4+1W", "name": "MY2032/4+1W Multi-Beam Elevation Light", "color": "Black", "specs": "4+1W LED · Warm White · Facade Accent", "variants": [{"model": "MY2032/4+1W", "size": "4+1W", "color": "Black · Warm White", "price": 475}]},
    {"sno": 25, "page": 5, "xref": 42, "model": "5110", "name": "5110 Sand Grey Elevation Wall Light", "color": "Sand Grey", "specs": "Sand Grey Finish · Warm White LED · Architectural Facade", "variants": [{"model": "5110", "size": "Standard", "color": "Sand Grey · Warm White", "price": 750}]},
    {"sno": 26, "page": 5, "xref": 44, "model": "7110", "name": "7110 Sand Grey Elevation Wall Light", "color": "Sand Grey", "specs": "Sand Grey Finish · Warm White LED · Architectural Facade", "variants": [{"model": "7110", "size": "Standard", "color": "Sand Grey · Warm White", "price": 750}]},
    {"sno": 27, "page": 5, "xref": 45, "model": "MY712/6+4W", "name": "MY712/6+4W Sand Grey Elevation Light", "color": "Sand Grey", "specs": "6+4W Dual Output · Sand Grey · Warm White LED", "variants": [{"model": "MY712/6+4W", "size": "6+4W", "color": "Sand Grey · Warm White", "price": 475}]},
    # Page 6
    {"sno": 28, "page": 6, "xref": 49, "model": "MOON LIGHT", "name": "Moon Light Architectural Elevation Fixture", "color": "Black", "specs": "6W / 12W LED · 3000K Warm White · Halo Glow", "variants": [
        {"model": "MOON LIGHT 6W", "size": "6W", "color": "Black · 3000K", "price": 750},
        {"model": "MOON LIGHT 12W", "size": "12W", "color": "Black · 3000K", "price": 1150},
    ]},
    {"sno": 29, "page": 6, "xref": 50, "model": "932", "name": "932 Black & Gold Elevation Light", "color": "Black & Gold", "specs": "Black & Gold Finish · Architectural Outdoor Wall", "variants": [{"model": "932", "size": "Standard", "color": "Black & Gold", "price": 795}]},
    {"sno": 30, "page": 6, "xref": 51, "model": "711/4WAY", "name": "711/4-Way Black & Gold Elevation Light", "color": "Black & Gold", "specs": "4-Way Beam · Black & Gold · Decorative Facade", "variants": [{"model": "711/4WAY", "size": "4-Way", "color": "Black & Gold", "price": 695}]},
    {"sno": 31, "page": 6, "xref": 53, "model": "711/5WAY", "name": "711/5-Way Black & Gold Elevation Light", "color": "Black & Gold", "specs": "5-Way Beam · Black & Gold · Decorative Facade", "variants": [{"model": "711/5WAY", "size": "5-Way", "color": "Black & Gold", "price": 795}]},
    {"sno": 32, "page": 6, "xref": 52, "model": "711/6WAY", "name": "711/6-Way Black & Gold Elevation Light", "color": "Black & Gold", "specs": "6-Way Beam · Black & Gold · Decorative Facade", "variants": [{"model": "711/6WAY", "size": "6-Way", "color": "Black & Gold", "price": 895}]},
    # Page 7
    {"sno": 33, "page": 7, "xref": 56, "model": "725", "name": "725 Black & Gold Elevation Light", "color": "Black & Gold", "specs": "Black & Gold Finish · Outdoor Architectural Wall", "variants": [{"model": "725", "size": "Standard", "color": "Black & Gold", "price": 545}]},
    {"sno": 34, "page": 7, "xref": 57, "model": "6060", "name": "6060 Black & Gold Elevation Light", "color": "Black & Gold", "specs": "Black & Gold Finish · Outdoor Architectural Wall", "variants": [{"model": "6060", "size": "Standard", "color": "Black & Gold", "price": 550}]},
    {"sno": 35, "page": 7, "xref": 58, "model": "MY7013/2+2W", "name": "MY7013/2+2W Up-Down Elevation Light", "color": "Black", "specs": "2+2W Dual Beam · 3000K Warm White", "variants": [{"model": "MY7013/2+2W", "size": "2+2W", "color": "Black · 3000K", "price": 375}]},
    {"sno": 36, "page": 7, "xref": 59, "model": "MY0712/2+2W C", "name": "MY0712/2+2W C Elevation Light", "color": "Black", "specs": "2+2W Dual Beam · 3000K Warm White · Compact Series", "variants": [{"model": "MY0712/2+2W C", "size": "2+2W", "color": "Black · 3000K", "price": 375}]},
    # Page 8
    {"sno": 37, "page": 8, "xref": 64, "model": "MY0769/2W", "name": "MY0769/2W Black & Gold Elevation Light", "color": "Black & Gold", "specs": "2W LED · Black & Gold · Outdoor Wall", "variants": [{"model": "MY0769/2W", "size": "2W", "color": "Black & Gold", "price": 250}]},
    {"sno": 38, "page": 8, "xref": 66, "model": "MY782/12W", "name": "MY782/12W Multi-Color Elevation Light", "color": "Black", "specs": "12W LED · Multi-Color Output · Architectural Wall", "variants": [{"model": "MY782/12W", "size": "12W Multi", "color": "Black · Multi-Color", "price": 950}]},
    {"sno": 39, "page": 8, "xref": 67, "model": "BUNKER", "name": "Bunker Outdoor Bulkhead Elevation Light", "color": "White", "specs": "White Body · Weatherproof Bulkhead / Elevation", "variants": [{"model": "BUNKER", "size": "Standard", "color": "White", "price": 200}]},
    {"sno": 40, "page": 8, "xref": 68, "model": "865", "name": "865 Architectural LED Elevation Light", "color": "Black", "specs": "3000K Warm White · Matte Black · Facade Accent", "variants": [{"model": "865", "size": "Standard", "color": "Black · 3000K", "price": 550}]},
    # Page 9
    {"sno": 41, "page": 9, "xref": 72, "model": "5WAY", "name": "5-Way Architectural Elevation Light", "color": "Black", "specs": "5-Way Radial Beam · Warm White or Multi-Color", "variants": [
        {"model": "5WAY WW", "size": "Warm White", "color": "Warm White", "price": 695},
        {"model": "5WAY MULTI", "size": "Multi-Color", "color": "Multi-Color", "price": 695},
    ]},
    {"sno": 42, "page": 9, "xref": 73, "model": "6WAY", "name": "6-Way Architectural Elevation Light", "color": "Black", "specs": "6-Way Radial Beam · Warm White or Multi-Color", "variants": [
        {"model": "6WAY WW", "size": "Warm White", "color": "Warm White", "price": 795},
        {"model": "6WAY MULTI", "size": "Multi-Color", "color": "Multi-Color", "price": 795},
    ]},
    {"sno": 43, "page": 9, "xref": 74, "model": "611", "name": "611 Architectural LED Elevation Light", "color": "Black", "specs": "3000K Warm White · Matte Black · Facade Wall", "variants": [{"model": "611", "size": "Standard", "color": "Black · 3000K", "price": 475}]},
    {"sno": 44, "page": 9, "xref": 76, "model": "469", "name": "469 Architectural LED Elevation Light", "color": "Black", "specs": "3000K Warm White · Matte Black · Facade Wall", "variants": [{"model": "469", "size": "Standard", "color": "Black · 3000K", "price": 850}]},
    {"sno": 45, "page": 9, "xref": 75, "model": "770", "name": "770 Black & Gold Elevation Light", "color": "Black & Gold", "specs": "Black & Gold Finish · Outdoor Facade Accent", "variants": [{"model": "770", "size": "Standard", "color": "Black & Gold", "price": 395}]},
    # Page 10
    {"sno": 46, "page": 10, "xref": 80, "model": "719", "name": "719 Architectural LED Elevation Light", "color": "Black", "specs": "3000K Warm White · Matte Black · Facade Wall", "variants": [{"model": "719", "size": "Standard", "color": "Black · 3000K", "price": 845}]},
    {"sno": 47, "page": 10, "xref": 81, "model": "718", "name": "718 Architectural LED Elevation Light", "color": "Black", "specs": "3000K Warm White · Matte Black · Facade Wall", "variants": [{"model": "718", "size": "Standard", "color": "Black · 3000K", "price": 790}]},
    {"sno": 48, "page": 10, "xref": 82, "model": "CURVE LIGHT 12W", "name": "Curve Light 12W Architectural Elevation Fixture", "color": "White", "specs": "12W LED · Curved White Body · Outdoor Facade", "variants": [{"model": "CURVE LIGHT 12W", "size": "12W", "color": "White", "price": 690}]},
    {"sno": 49, "page": 10, "xref": 79, "model": "612", "name": "612 Architectural LED Elevation Light", "color": "Black", "specs": "3000K Warm White · Matte Black · Facade Wall", "variants": [{"model": "612", "size": "Standard", "color": "Black · 3000K", "price": 575}]},
    # Page 11
    {"sno": 50, "page": 11, "xref": 85, "model": "STEP MARKER", "name": "LED Step Marker Elevation & Stair Light", "color": "Black", "specs": "Available in Motion Sensor, 3×3 & 5×3 Sizes · Matte Black", "variants": [
        {"model": "STEP MARKER 3×3", "size": "3×3", "color": "Black", "price": 250},
        {"model": "STEP MARKER 5×3", "size": "5×3", "color": "Black", "price": 350},
        {"model": "STEP MARKER SENSOR", "size": "Sensor", "color": "Black", "price": 350},
    ]},
    {"sno": 51, "page": 11, "xref": 86, "model": "DMS", "name": "DMS Architectural Flood & Elevation Light", "color": "Black", "specs": "Available in 10W & 30W · Matte Black Outdoor Body", "variants": [
        {"model": "DMS 10W", "size": "10W", "color": "Black", "price": 450},
        {"model": "DMS 30W", "size": "30W", "color": "Black", "price": 850},
    ]},
    {"sno": 52, "page": 11, "xref": 87, "model": "GROUND BURIAL", "name": "LED In-Ground Burial Uplighter", "color": "Black & Chrome", "specs": "Available in 3W, 6W & 12W · Weatherproof In-Ground Uplight", "variants": [
        {"model": "GROUND BURIAL 3W", "size": "3W", "color": "Black & Chrome", "price": 450},
        {"model": "GROUND BURIAL 6W", "size": "6W", "color": "Black & Chrome", "price": 650},
        {"model": "GROUND BURIAL 12W", "size": "12W", "color": "Black & Chrome", "price": 950},
    ]},
    {"sno": 53, "page": 11, "xref": 88, "model": "MYS808", "name": "MYS808 Pillar Wall Washer", "color": "Black", "specs": "Architectural Pillar Wall Washer · Exterior Facade Grazing", "variants": [{"model": "MYS808", "size": "Pillar Washer", "color": "Black", "price": 950}]},
    # Page 12
    {"sno": 54, "page": 12, "xref": 91, "model": "MYD810", "name": "MYD810 Garden Spike & Elevation Spot", "color": "Black", "specs": "Available in 3W, 6W & 12W · Landscape & Facade Spotlight", "variants": [
        {"model": "MYD810/3W", "size": "3W", "color": "Black", "price": 450},
        {"model": "MYD810/6W", "size": "6W", "color": "Black", "price": 650},
        {"model": "MYD810/12W", "size": "12W", "color": "Black", "price": 950},
    ]},
    {"sno": 55, "page": 12, "xref": 92, "model": "WALL WASHER 12W", "name": "Linear LED Wall Washer 12W", "color": "Black", "specs": "Available in Half Metre & 1 Metre · Linear Architectural Grazing", "variants": [
        {"model": "WALL WASHER 12W (0.5M)", "size": "Half Metre", "color": "Black", "price": 1650},
        {"model": "WALL WASHER 12W (1M)", "size": "1 Metre", "color": "Black", "price": 1950},
    ]},
]


def extract_enhance_and_watermark(doc: pymupdf.Document, xref: int, out_path: Path) -> str:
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

    # Gentle border trim if uniform solid studio border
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

    # Upscale compact PDF thumbnails crisply to 640-840px so watermark and modal look sharp
    max_dim = max(w, h)
    if max_dim < 640:
        scale = min(4.0, 680.0 / max_dim)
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
        img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=105, threshold=3))

    # Apply the DECOON LIGHTS™ v2 watermark and EXIF idempotency tag
    watermarked = wm.apply_watermark(img)
    exif = Image.Exif()
    exif[wm.EXIF_SOFTWARE_TAG] = wm.WATERMARK_TAG
    watermarked.save(out_path, "WEBP", quality=86, method=4, exif=exif.tobytes())
    return tone


def main() -> None:
    doc = pymupdf.open(PDF_PATH)
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    # Remove any previous elv-* entries so script is cleanly idempotent
    existing_products = [p for p in data["products"] if not p["id"].startswith("elv-")]

    new_products = []
    for item in ELEVATION_CATALOG:
        sno = item["sno"]
        pid = f"elv-{sno:03d}"
        img_rel = f"images/elv_{sno:03d}.webp"
        tone = extract_enhance_and_watermark(doc, item["xref"], ROOT / img_rel)

        variants = item["variants"]
        prices = [v["price"] for v in variants if v.get("price") is not None]
        min_p = min(prices) if prices else None
        max_p = max(prices) if prices else None

        prod = {
            "id": pid,
            "model": item["model"],
            "name": item["name"],
            "category": "Elevation Lights",
            "collection": "New Elevation Lights",
            "color": item["color"],
            "specs": item["specs"],
            "price": min_p,
            "priceMax": max_p,
            "variants": variants,
            "image": img_rel,
            "gallery": [{"src": img_rel, "label": "Catalogue"}],
            "tone": tone,
            "sourcePage": item["page"],
            "similar": [],
            "hasRoomView": False,
        }
        new_products.append(prod)

    all_products = existing_products + new_products
    data["products"] = all_products

    # Build/update Elevation Lights category entry
    elv_prices = [p["price"] for p in new_products if p["price"] is not None]
    elv_max_prices = [p["priceMax"] for p in new_products if p["priceMax"] is not None]
    cover_img = "images/cover_elevation_ai.webp" if (ROOT / "images/cover_elevation_ai.webp").exists() else new_products[0]["image"]

    elv_cat = {
        "name": "Elevation Lights",
        "slug": "elevation-lights",
        "count": len(new_products),
        "minPrice": min(elv_prices) if elv_prices else None,
        "maxPrice": max(elv_max_prices) if elv_max_prices else None,
        "coverImage": cover_img,
        "coverTone": "ambient",
    }

    # Insert Elevation Lights right before Gate Lights (or replace if already present)
    cats = [c for c in data["categories"] if c["name"] != "Elevation Lights"]
    insert_idx = next((i for i, c in enumerate(cats) if c["name"] == "Gate Lights"), len(cats))
    cats.insert(insert_idx, elv_cat)
    data["categories"] = cats

    # Refresh summary block
    priced_vals = [p["price"] for p in all_products if p.get("price") is not None]
    priced_max = [p["priceMax"] for p in all_products if p.get("priceMax") is not None]
    data["summary"] = {
        "totalProducts": len(all_products),
        "totalCategories": len(cats),
        "pricedProducts": sum(1 for p in all_products if p.get("price") is not None),
        "minPrice": min(priced_vals) if priced_vals else None,
        "maxPrice": max(priced_max) if priced_max else None,
    }

    DATA_PATH.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"Merged {len(new_products)} Elevation Lights! Total products: {len(all_products)}, categories: {len(cats)}")


if __name__ == "__main__":
    main()
