#!/usr/bin/env python3
"""Export data/products.json into a compact, Gemini-Gem-friendly Markdown index.

Every product entry includes its exact live deep-link URL (`?product=<id>`),
model code, finish/color, specs, price (or Price on Request), and variant info
so a custom Gemini Gem can recommend real DECOON Lights fixtures from a user's
uploaded room photo and description without inventing URLs.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlencode

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = REPO_ROOT / "data" / "products.json"
DEFAULT_OUTPUT = REPO_ROOT / "data" / "gemini_catalog_index.md"
DEFAULT_BASE_URL = "https://rahuljava89.github.io/decoon-lights-catalogue/"


def format_inr(value: int | float | None) -> str:
    """Format a numeric rupee amount with Indian-style grouping."""
    if value is None:
        return "Price on Request"
    amount = int(round(value))
    s = str(amount)
    if len(s) <= 3:
        return f"₹{s}"
    last3 = s[-3:]
    rest = s[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    return "₹" + ",".join(reversed(groups)) + "," + last3


def format_price(product: dict) -> str:
    price = product.get("price")
    price_max = product.get("priceMax")
    if price is None:
        return "Price on Request"
    if price_max is not None and price_max > price:
        return f"{format_inr(price)}–{format_inr(price_max)}"
    return format_inr(price)


def clean_text(value: object) -> str:
    if not value:
        return ""
    return " ".join(str(value).replace("|", "/").split())


def format_variants(variants: list[dict]) -> str:
    if not variants or len(variants) <= 1:
        return ""
    parts = []
    for v in variants:
        size = clean_text(v.get("size"))
        color = clean_text(v.get("color"))
        model = clean_text(v.get("model"))
        label = size or color or model
        if not label:
            continue
        p = v.get("price")
        if p is not None:
            parts.append(f"{label}: {format_inr(p)}")
        else:
            parts.append(label)
    return "; ".join(parts)


def build_product_url(base_url: str, product_id: str) -> str:
    base = base_url.rstrip("/") + "/"
    return f"{base}?{urlencode({'product': product_id})}"


def build_category_url(base_url: str, category_name: str) -> str:
    base = base_url.rstrip("/") + "/"
    return f"{base}?{urlencode({'category': category_name})}"


def build_markdown(data: dict, base_url: str) -> str:
    brand = data.get("brand", {})
    summary = data.get("summary", {})
    categories = data.get("categories", [])
    products = data.get("products", [])

    by_category: dict[str, list[dict]] = defaultdict(list)
    for p in products:
        by_category[p.get("category", "Other")].append(p)

    # Preserve canonical category ordering from data["categories"]
    ordered_cat_names = [c["name"] for c in categories if c.get("name") in by_category]
    for name in by_category:
        if name not in ordered_cat_names:
            ordered_cat_names.append(name)

    lines: list[str] = []
    lines.append("# DECOON Lights — Catalogue Index for AI Space Advisor")
    lines.append("")
    lines.append(
        "Use ONLY products, model codes, prices, and exact URLs listed in this document. "
        "Do NOT invent product IDs, models, prices, or links."
    )
    lines.append("")
    lines.append("## Brand & Contact")
    lines.append(f"- **Brand:** {clean_text(brand.get('name', 'DECOON Lights'))}")
    lines.append(f"- **Live Catalogue URL:** {base_url.rstrip('/')}/")
    if brand.get("website"):
        lines.append(f"- **Main Website:** {brand['website']}")
    if brand.get("phone"):
        lines.append(f"- **Phone / WhatsApp:** {brand['phone']} (https://wa.me/{brand.get('whatsapp', '')})")
    if brand.get("email"):
        lines.append(f"- **Email:** {brand['email']}")
    lines.append(
        f"- **Totals:** {summary.get('totalProducts', len(products))} products across "
        f"{len(ordered_cat_names)} categories "
        f"({summary.get('newArrivals', 0)} new arrivals, "
        f"{summary.get('priceOnRequest', 0)} price on request)"
    )
    lines.append("")

    lines.append("## Category Browse Links")
    for cat in categories:
        name = cat.get("name", "")
        if not name:
            continue
        url = build_category_url(base_url, name)
        min_p = cat.get("minPrice")
        max_p = cat.get("maxPrice")
        price_range = (
            f"{format_inr(min_p)}–{format_inr(max_p)}"
            if min_p is not None and max_p is not None
            else "Price on Request"
        )
        lines.append(f"- [{name}]({url}) — {cat.get('count', len(by_category[name]))} items ({price_range})")
    lines.append("")

    lines.append("## Products by Category")
    lines.append("")
    lines.append(
        "Format: `ID` | **Model** — Name | Price | Finish | Collection | Specs | Variants | Tags | Link"
    )
    lines.append("")

    for cat_name in ordered_cat_names:
        items = by_category[cat_name]
        cat_url = build_category_url(base_url, cat_name)
        lines.append(f"### {cat_name} ({len(items)} items)")
        lines.append(f"Browse all: {cat_url}")
        lines.append("")
        lines.append("| ID | Model & Name | Price | Finish | Collection | Specs | Variants | Tags | Link |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")

        for p in items:
            pid = clean_text(p.get("id"))
            model = clean_text(p.get("model"))
            name = clean_text(p.get("name"))
            title = f"**{model}**" if not name or name == model else f"**{model}** — {name}"
            price = format_price(p)
            finish = clean_text(p.get("color")) or "—"
            collection = clean_text(p.get("collection")) or "—"
            specs = clean_text(p.get("specs")) or "—"
            variants = format_variants(p.get("variants") or []) or "—"
            tags_list = []
            if p.get("isNew"):
                tags_list.append("New")
            if p.get("hasRoomView"):
                tags_list.append("Room View")
            tags = ", ".join(tags_list) or "—"
            url = build_product_url(base_url, pid)
            lines.append(
                f"| `{pid}` | {title} | {price} | {finish} | {collection} | {specs} | {variants} | {tags} | {url} |"
            )

        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export data/products.json to a compact Markdown index for a Gemini Gem."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to products.json")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output Markdown path")
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help="Live catalogue base URL for deep links (default: GitHub Pages URL)",
    )
    args = parser.parse_args()

    with args.input.open("r", encoding="utf-8") as f:
        data = json.load(f)

    markdown = build_markdown(data, args.base_url)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(markdown, encoding="utf-8")

    product_count = len(data.get("products", []))
    size_kb = args.output.stat().st_size / 1024
    print(f"Exported {product_count} products to {args.output} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
