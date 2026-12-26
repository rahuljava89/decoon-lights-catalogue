# DECOON Lights — Digital Product Catalogue (2026)

A fast, zero-dependency static lighting catalogue website for **[DECOON Lights](https://decoonlights.com/)**, built from 11 product catalogues (741 designs across 7 lighting categories).

## Highlights
- **741 Curated Lighting Designs** across Chandeliers, Double Height Chandeliers, Hanging Lights, Long Stair Hangings, Wall Lights, Gate Lights, and Bollards
- **Studio-Enhanced WebP Product Photos** (767 optimized images with adaptive dark/light/ambient framing)
- **Live Search & Filtering** by model code, category, body finish, price range (₹ / Price on Request), and sort order
- **Interactive Size / Variant Switcher** for multi-size chandelier and fixture models
- **Full-Screen Lightbox Zoom** and **WhatsApp Quote Shortlist** for retail, wholesale, and OEM enquiries

## Updating Products
All product records live in `data/products.json` and images live in `images/`. Edit `data/products.json` and push to `main` to automatically update the live site.

## AI Space Advisor (Gemini Gem)
Run `python3 scripts/export_gemini_index.py` to regenerate `data/gemini_catalog_index.md` whenever products change. See [GEMINI_GEM_SETUP.md](GEMINI_GEM_SETUP.md) for setup and sharing instructions.

