#!/usr/bin/env python3
"""
Generate static, crawlable SEO landing pages for all 11 DECOON Lights categories
plus an updated image-enriched sitemap.xml.

Usage:
    python3 scripts/generate_seo_pages.py
"""

from __future__ import annotations

import datetime
import html
import json
import os
import urllib.parse
from typing import Any

BASE_URL = "https://rahuljava89.github.io/decoon-lights-catalogue"
TODAY = datetime.date.today().isoformat()

# Curated, high-intent SEO metadata, copy, buying guides & FAQs for each category
CATEGORY_SEO: dict[str, dict[str, Any]] = {
    "chandeliers": {
        "title": "Luxury Crystal Chandeliers & Jhoomars in Ludhiana, India | DECOON Lights",
        "h1": "Luxury Crystal Chandeliers & Modern Jhoomars",
        "kicker": "Signature Ceiling Centerpieces · Ludhiana & Pan-India",
        "meta_desc": "Explore {count} luxury crystal chandeliers, LED ring jhoomars & gold ceiling fixtures from {price_range}. Retail showroom in Ludhiana, Mumbai & wholesale OEM across India.",
        "keywords": "luxury chandeliers India, crystal chandelier Ludhiana, modern jhoomar price India, LED ring chandelier, gold crystal jhoomar, chandelier showroom Ludhiana, wholesale chandeliers India, DECOON Lights chandeliers",
        "lead": "Discover {count} curated crystal chandeliers, contemporary LED rings, floral glass jhoomars, and tiered statement fixtures crafted for Indian living rooms, dining halls, villas, and hotel lobbies. Available for retail purchase at our Ludhiana showroom and bulk wholesale or private-label OEM supply across India.",
        "priority": "0.95",
        "guide": [
            (
                "Sizing for Indian Ceilings",
                "For standard 9–10 ft living and dining rooms, choose 500mm–600mm flush or short-drop crystal chandeliers. Larger drawing rooms and banquet halls pair best with 800mm–1200mm multi-tier gold or K9 crystal fixtures."
            ),
            (
                "3-Colour LED & Remote Dimming",
                "Most DECOON chandeliers include warm white (3000K), neutral white (4000K), and cool daylight (6000K) modes so you can shift effortlessly from evening hospitality warmth to bright daytime clarity."
            ),
            (
                "Ludhiana Showroom & Wholesale OEM",
                "Inspect finishes and crystal cuts at our Focal Point, Ludhiana showroom or request dealer pricing and private-label OEM sourcing directly via our Mumbai and Guzhen offices."
            ),
        ],
        "faqs": [
            (
                "What is the price range of DECOON Lights chandeliers in India?",
                "Our 2026 Chandeliers collection features {count} designs ranging from {price_range}, covering compact modern LED jhoomars to grand 1200mm luxury crystal centerpieces."
            ),
            (
                "Do you supply chandeliers in Ludhiana, Punjab, and across India?",
                "Yes. You can visit our Focal Point, Ludhiana showroom or order with pan-India dispatch. We serve retail homeowners, interior designers, dealers, and hospitality projects nationwide."
            ),
            (
                "Are custom sizes and bulk wholesale rates available for chandeliers?",
                "Yes. Many chandelier models offer multiple diameter options (400mm, 500mm, 600mm, 800mm, and larger), and we offer dedicated wholesale and private-label OEM pricing on project orders."
            ),
        ],
    },
    "double-height-chandeliers": {
        "title": "Double Height Chandeliers & Duplex Villa Jhoomars India | DECOON Lights",
        "h1": "Double Height Chandeliers & Duplex Villa Jhoomars",
        "kicker": "Grand Vertical Statement Fixtures · 1.5m to 3m+ Drops",
        "meta_desc": "Shop {count} double height chandeliers & duplex foyer crystal jhoomars ({price_range}) with 3-colour LED & remote control. Ludhiana showroom & Pan-India supply.",
        "keywords": "double height chandelier India, duplex chandelier Ludhiana, double height jhoomar price, foyer crystal chandelier, staircase chandelier India, luxury villa chandelier Punjab, DECOON Lights double height",
        "lead": "Engineered to anchor 16 ft to 30 ft duplex foyers, grand villa living rooms, and hotel atriums, our {count} double-height chandeliers combine K9 clear crystals, brushed gold metalwork, and remote-controlled 3-colour LED illumination.",
        "priority": "0.95",
        "guide": [
            (
                "Ceiling Height & Drop Ratio",
                "For 16–20 ft duplex living rooms, select 1500mm–1800mm height drops; for 22–30 ft triple-height atriums and hotel lobbies, choose 2100mm–3000mm cascading crystal pillars."
            ),
            (
                "Reinforced Canopy & Dual-Side LED",
                "DECOON double-height chandeliers feature heavy-duty ceiling plates, steel suspension cables, and dual-side LED or GU10/G9 illumination with remote dimmers for effortless evening drama."
            ),
            (
                "Project & Architect Consultation",
                "Share your foyer dimensions or staircase drawings on WhatsApp for tailored chandelier sizing, drop calculations, and wholesale project quotes from our Ludhiana & Mumbai teams."
            ),
        ],
        "faqs": [
            (
                "How much do double height chandeliers cost at DECOON Lights?",
                "Our {count} double height chandelier models span {price_range}, depending on diameter (600mm to 1400mm), vertical drop height (up to 3000mm), and K9 crystal density."
            ),
            (
                "What ceiling height is required for a double height chandelier?",
                "Double height chandeliers are ideal for ceilings of 15 feet and above. Keep at least 7.5 to 8.5 feet of clearance below the lowest crystal tip in walkable foyers."
            ),
            (
                "Do these duplex chandeliers include remote control and 3-colour LED?",
                "Yes. Most models include built-in 3-colour LED (warm, natural, cool) with remote control and dimming, alongside GU10, G9, or E14 warm architectural lamping."
            ),
        ],
    },
    "hanging-lights": {
        "title": "Designer Hanging Lights & Pendant Lamps Online India | DECOON Lights",
        "h1": "Designer Hanging Lights & Modern Pendant Lamps",
        "kicker": "Dining Island · Bedside Drops · Cafe & Villa Pendants",
        "meta_desc": "Browse {count} designer hanging lights, glass pendants, linear dining lamps & crystal drops from {price_range}. Luxury showroom in Ludhiana & wholesale across India.",
        "keywords": "hanging lights India, pendant lights Ludhiana, dining table hanging light, bedside hanging pendant, modern kitchen island lights India, wholesale hanging lights, DECOON Lights hanging lights",
        "lead": "Explore {count} architectural hanging lights and sculpted glass pendants crafted for dining tables, kitchen islands, bedside drops, bars, and boutique hospitality spaces—every fixture showcased in full luxury room-view photography.",
        "priority": "0.90",
        "guide": [
            (
                "Dining Table & Island Placement",
                "Hang linear dining pendants or a trio of glass drops 30 to 36 inches above the tabletop to cast warm, glare-free pools of 2700K–3000K light across the dining surface."
            ),
            (
                "Bedside Hanging Drops",
                "Free up nightstand space with slender brass, amber glass, or bubble-crystal single pendants suspended 18–24 inches above each bedside table."
            ),
            (
                "Adjustable Cable Lengths",
                "All DECOON hanging lights come with adjustable suspension cords or rods, making them effortless to tailor for apartments, villas, cafes, and showrooms."
            ),
        ],
        "faqs": [
            (
                "What types of hanging lights are in the DECOON 2026 catalogue?",
                "We offer {count} designs spanning amber and smoked glass pendants, crystal clusters, linear dining table lights, bedside drops, and modern gold LED rings priced from {price_range}."
            ),
            (
                "Can I order matching sets of 3 or 5 hanging lights for a dining table or cafe?",
                "Yes. Single pendants can be ordered in matched multiples or paired with multi-drop canopies, with wholesale discounts available for cafes, restaurants, and interior projects."
            ),
            (
                "Are warm white LED bulbs or integrated LEDs included?",
                "Integrated LED pendants include warm or 3-colour drivers, while E27/G9 glass pendants pair cleanly with warm 2700K–3000K LED filament lamps."
            ),
        ],
    },
    "long-stair-hangings": {
        "title": "Long Staircase Hanging Lights & Spiral Stair Chandeliers | DECOON Lights",
        "h1": "Long Staircase Hanging Lights & Spiral Cascading Chandeliers",
        "kicker": "Helical & Duplex Stairwell Lighting · 9 to 38 Drops",
        "meta_desc": "Discover {count} long staircase hanging lights & spiral cascading crystal chandeliers ({price_range}). Staged in double-height stairwells. Ludhiana showroom & Pan-India.",
        "keywords": "staircase hanging lights India, long stair chandelier Ludhiana, spiral staircase chandelier, duplex stairwell lights, cascading crystal hanging light, villa staircase jhoomar, DECOON Lights",
        "lead": "Transform duplex and triple-height stairwells with {count} dramatic cascading staircase hanging lights—from 16-drop to 38-drop crystal pillars, glowing LED rings, and porcelain floral clusters engineered for vertical architectural beauty.",
        "priority": "0.90",
        "guide": [
            (
                "Matching Stairwell Geometry",
                "Round spiral cascades complement helical and curved marble staircases, while linear or staggered rectangular canopies fit U-shaped and L-shaped modern timber stairwells."
            ),
            (
                "Customisable Wire Drop Lengths",
                "Every pendant cable can be adjusted on-site during installation to follow the exact pitch and landing clearance of your duplex or triplex staircase."
            ),
            (
                "Glare-Free Viewing From Every Floor",
                "Our bubble-crystal rods, frosted opal globes, and faceted glass shades look luminous from ground-floor foyers, mid-landings, and upper-floor galleries alike."
            ),
        ],
        "faqs": [
            (
                "What is the price of long staircase hanging lights at DECOON Lights?",
                "Our {count} long staircase hanging lights range from {price_range}, covering 9-light rose gold cascades up to grand 38-light statement staircase chandeliers."
            ),
            (
                "Can the cable height be adjusted for my staircase?",
                "Yes. Suspension wires can be tailored during installation to match 15 ft, 20 ft, or 25+ ft stairwell heights while keeping every landing clear."
            ),
            (
                "Do you deliver staircase chandeliers outside Ludhiana?",
                "Yes. All staircase fixtures are packed in protective export-grade foam cartons for safe pan-India delivery to Delhi NCR, Chandigarh, Mumbai, Bengaluru, and beyond."
            ),
        ],
    },
    "wall-lights": {
        "title": "Luxury Wall Lights, Designer Sconces & Mirror Lamps India | DECOON Lights",
        "h1": "Luxury Wall Lights, Crystal Sconces & Architectural Wall Lamps",
        "kicker": "302 Room-View Designs · Bedroom · Living · Mirror & Corridor",
        "meta_desc": "Shop {count} luxury wall lights, crystal sconces, LED feather lamps & brass bedside wall fixtures from {price_range}. Ludhiana showroom & wholesale across India.",
        "keywords": "luxury wall lights India, designer wall sconces Ludhiana, bedroom wall lamps, crystal wall light price, modern LED wall light India, mirror light, decorative wall lights wholesale, DECOON Lights",
        "lead": "Browse India's most comprehensive digital wall-lighting collection: {count} decorative sconces, crystal glass wall lamps, sculptural LED feathers, antique brass corridor lanterns, and backlit devotional art plaques—100% presented with realistic interior room views.",
        "priority": "0.90",
        "guide": [
            (
                "Ideal Mounting Height",
                "Install living room and corridor wall sconces at 60–66 inches (eye level) from the finished floor, and bedside reading sconces 42–48 inches high flanking the headboard."
            ),
            (
                "Layered Warm Ambience",
                "Pair fluted amber glass, crystal prism, or brushed champagne-gold sconces with wall-wash plaster or walnut panelling to create five-star hotel warmth at 2700K."
            ),
            (
                "Complete Project Matching",
                "With 302 wall light SKUs spanning ₹400 to ₹10,400, interior designers can coordinate bedrooms, dining walls, mirrors, corridors, and hotel suites from a single supplier."
            ),
        ],
        "faqs": [
            (
                "How many wall light designs does DECOON Lights offer?",
                "Our 2026 Wall Lights collection features {count} distinct models priced from {price_range}, every single one viewable in a luxury interior room setting."
            ),
            (
                "Are DECOON wall lights suitable for hotels, bedrooms, and living rooms?",
                "Yes. We stock modern brass & crystal sconces for living rooms, warm bedside lamps for master bedrooms and hotels, sculptural LED art lights, and mirror vanity fixtures."
            ),
            (
                "Do you offer dealer and interior designer pricing on wall lights?",
                "Yes. Add your preferred wall light SKUs to the Quote List and send via WhatsApp for instant retail, architect, or bulk wholesale pricing."
            ),
        ],
    },
    "decorative-fans": {
        "title": "Luxury Decorative Ceiling Fans with LED Light & Remote | DECOON Lights",
        "h1": "Luxury Decorative Ceiling Fans with LED Light & Remote",
        "kicker": "48 Designer Fandeliers · Retractable & Wooden Blades",
        "meta_desc": "Explore {count} luxury decorative ceiling fans, crystal fandeliers & walnut wooden blade LED fans ({price_range}) with remote control. Ludhiana & Pan-India.",
        "keywords": "decorative ceiling fans India, chandelier fan Ludhiana, fandelier price India, luxury wooden blade fan, retractable crystal ceiling fan, designer LED fan with remote, DECOON Lights fans",
        "lead": "Combine silent high-airflow comfort with chandelier elegance across {count} luxury decorative ceiling fans—featuring retractable crystal fandeliers, carved walnut and teak blades, antique brass motors, and remote-controlled 3-colour LED lights.",
        "priority": "0.85",
        "guide": [
            (
                "Choosing Sweep Size (42\"–52\")",
                "Select 42\"–48\" decorative fans for bedrooms and study rooms (up to 140 sq ft), and 50\"–52\" wooden-blade or fandelier models for spacious living and dining areas."
            ),
            (
                "Retractable Crystal Fandeliers",
                "Retractable-blade crystal fandeliers fold their transparent blades neatly out of sight when switched off, giving your ceiling the full look of a luxury crystal chandelier."
            ),
            (
                "Remote Control & 3-Colour LED",
                "Every DECOON decorative fan includes multi-speed wireless remote control and integrated warm/neutral/cool LED lighting for effortless year-round comfort."
            ),
        ],
        "faqs": [
            (
                "What is the price of decorative chandelier fans at DECOON Lights?",
                "Our {count} luxury decorative ceiling fans are priced between {price_range}, including antique brass wooden-blade fans and retractable crystal fandeliers."
            ),
            (
                "Do DECOON decorative fans come with a remote control and LED light?",
                "Yes. Our decorative fans include remote-controlled speed adjustment and built-in LED lighting, engineered for quiet operation on Indian 220–240V supply."
            ),
            (
                "Can I inspect the decorative fan finishes in Ludhiana?",
                "Yes. Visit our Focal Point, Ludhiana showroom or message our sales desk on WhatsApp for live videos, blade dimensions, and bulk project quotes."
            ),
        ],
    },
    "table-lamps": {
        "title": "Luxury Table Lamps, Bedside Crystal & Ceramic Lamps India | DECOON Lights",
        "h1": "Luxury Table Lamps, Bedside & Console Accent Lamps",
        "kicker": "31 Curated Lamps · Marble · Crystal · Sculpted Brass",
        "meta_desc": "Shop {count} luxury table lamps, bedside crystal lamps, marble base & brass console lamps ({price_range}) from DECOON Lights Ludhiana. Retail & Pan-India delivery.",
        "keywords": "luxury table lamps India, designer bedside lamps Ludhiana, crystal table lamp, marble base table lamp, living room console lamp India, hotel bedside lamps wholesale, DECOON Lights",
        "lead": "Elevate nightstands, living room consoles, and executive study desks with {count} luxury table lamps crafted in veined marble, fluted crystal, antique brass, glazed ceramic, and pleated linen shades.",
        "priority": "0.85",
        "guide": [
            (
                "Proportional Nightstand Pairing",
                "Choose a bedside table lamp whose base width is roughly one-third the width of your nightstand, with the bottom of the shade sitting near eye level when seated in bed."
            ),
            (
                "Warm Console & Reading Glow",
                "Use 2700K warm LED lamps inside fabric or alabaster-style diffusers to cast a soft, inviting glow across marble consoles, sideboards, and reading corners."
            ),
            (
                "Hospitality & Villa Bulk Supply",
                "All 31 table lamp models are available in paired sets for master bedrooms as well as bulk hotel and resort procurement across India."
            ),
        ],
        "faqs": [
            (
                "What is the price range for DECOON Lights table lamps?",
                "Our {count} designer table lamps range from {price_range}, spanning compact bedside crystal lamps to sculptural marble and brass console statement pieces."
            ),
            (
                "Do you supply matched pairs of bedside table lamps?",
                "Yes. All table lamps can be ordered individually, in matched bedroom pairs, or in bulk quantities for boutique hotels and serviced apartments."
            ),
            (
                "Are table lamps safe for shipping across India?",
                "Yes. Every lamp base, crystal body, and shade is individually cushioned in double-walled foam packaging for secure pan-India delivery."
            ),
        ],
    },
    "elevation-lights": {
        "title": "Outdoor Elevation Lights, LED Up-Down Facade Wall Washers | DECOON Lights",
        "h1": "Outdoor Elevation Lights & Architectural Facade Wall Washers",
        "kicker": "55 Exterior LED Fixtures · IP65 Weatherproof Up-Down Beams",
        "meta_desc": "Browse {count} outdoor elevation lights, IP65 LED up-down wall washers & villa facade lights from {price_range}. Wholesale & retail in Ludhiana & across India.",
        "keywords": "elevation lights India, outdoor facade lights Ludhiana, LED up down wall light, exterior house elevation light price, IP65 waterproof wall light, architectural facade lighting India, DECOON Lights",
        "lead": "Sculpt contemporary home exteriors, villa columns, and commercial facades at night with {count} weatherproof LED elevation lights—featuring razor-sharp up-down beams, multi-way architectural wall washers, and warm 3000K exterior accents.",
        "priority": "0.85",
        "guide": [
            (
                "Highlight Architectural Texture",
                "Mount narrow-beam up-down elevation lights on travertine pillars, stone cladding, or concrete louvers to create crisp hourglass light cones along your villa facade."
            ),
            (
                "Built for Indian Weather",
                "Our exterior elevation fixtures use die-cast aluminium housings with weather-sealed optical lenses engineered to withstand Punjab summers and heavy monsoon rains."
            ),
            (
                "Uniform Warm 3000K Facade Palette",
                "Pair 3000K warm-white elevation lights across boundary walls, balcony columns, and entry porticos for a cohesive luxury residential elevation."
            ),
        ],
        "faqs": [
            (
                "What is the starting price of outdoor elevation lights at DECOON Lights?",
                "Our {count} exterior LED elevation lights are affordably priced from {price_range}, ideal for complete villa elevations, apartments, and commercial facades."
            ),
            (
                "Are DECOON elevation lights waterproof for outdoor monsoon use?",
                "Yes. Our outdoor elevation fixtures feature weatherproof sealed aluminium bodies designed for open exterior facades, pillars, balconies, and compound walls."
            ),
            (
                "Do you supply elevation lights in bulk for builders and architects?",
                "Yes. We supply builders, electrical contractors, and architects across Ludhiana, Punjab, and India with wholesale pricing and consistent batch colour temperatures."
            ),
        ],
    },
    "gate-lights": {
        "title": "Outdoor Gate Lights, Pillar Lamps & Compound Wall Fixtures | DECOON Lights",
        "h1": "Outdoor Gate Lights, Pillar Lamps & Entrance Lanterns",
        "kicker": "31 Weatherproof Gate Pillar Fixtures · Classic & Modern",
        "meta_desc": "Shop {count} outdoor gate lights, waterproof pillar lamps & solar/LED boundary wall lanterns ({price_range}) in Ludhiana & across India. Retail & wholesale.",
        "keywords": "gate lights India, pillar lights Ludhiana, outdoor main gate lamp price, waterproof compound wall light, modern gate pillar light India, villa entrance lights, DECOON Lights gate lights",
        "lead": "Welcome guests with timeless architectural authority using our {count} outdoor gate and pillar lights—featuring matte black die-cast aluminium lanterns, warm seeded glass globes, and modern minimalist LED pillar lamps built for Indian driveways and villa entrances.",
        "priority": "0.85",
        "guide": [
            (
                "Sizing for Main Gate Pillars",
                "For standard 15–18 inch boundary pillars, choose 200mm–250mm gate lamps; grand 24-inch main entrance columns look best topped with tall 350mm–450mm architectural lanterns."
            ),
            (
                "Corrosion-Resistant Exterior Finish",
                "Powder-coated matte black, antique bronze, and UV-stabilised glass diffusers resist rust, dust, and monsoon moisture year after year."
            ),
            (
                "Coordinate Gate, Elevation & Bollards",
                "Match your main gate pillar lights with DECOON elevation wall washers and pathway bollards for a unified luxury driveway lighting plan."
            ),
        ],
        "faqs": [
            (
                "How much do outdoor gate pillar lights cost?",
                "Our {count} gate and pillar lights range from {price_range}, covering compact boundary wall lamps to grand villa entrance pillar lanterns."
            ),
            (
                "Are these gate lights suitable for open rain and outdoor heat?",
                "Yes. All DECOON gate lights are constructed for outdoor pillar installation with weather-protected housings and durable glass or polycarbonate diffusers."
            ),
            (
                "Can I order matching sets for all compound wall pillars?",
                "Yes. We keep strong ready stock for residential boundary walls, farmhouses, and housing society projects with wholesale rates on multi-piece orders."
            ),
        ],
    },
    "bollards": {
        "title": "Outdoor Garden Bollard Lights & Landscape Pathway Lamps | DECOON Lights",
        "h1": "Outdoor Garden Bollard Lights & Landscape Pathway Lamps",
        "kicker": "11 Architectural Landscape Bollards · Driveway & Lawn",
        "meta_desc": "Explore {count} outdoor garden bollard lights & waterproof LED pathway lamps ({price_range}) for villas, lawns & resorts. DECOON Lights Ludhiana & Pan-India.",
        "keywords": "garden bollard lights India, outdoor pathway lights Ludhiana, LED bollard lamp price, landscape lighting India, driveway bollard lights, villa garden lights Punjab, DECOON Lights bollards",
        "lead": "Guide driveways, manicured lawns, and resort walkways with {count} architectural LED garden bollards—crafted with glare-shielded warm downlight optics, textured black aluminium columns, and weatherproof outdoor durability.",
        "priority": "0.80",
        "guide": [
            (
                "Ideal Pathway Spacing",
                "Space 600mm–800mm tall bollards 6 to 8 feet apart along garden pathways and alternating sides of villa driveways for even, glare-free pools of warm ground light."
            ),
            (
                "Anti-Glare Louver & Hood Optics",
                "Downward-directed warm LED optics illuminate pavers and foliage without blinding drivers or pedestrians walking along the driveway."
            ),
            (
                "Farmhouse & Hospitality Landscaping",
                "DECOON bollards pair seamlessly with our garden spike spotlights and gate lights for farmhouses, resorts, and luxury residential estates."
            ),
        ],
        "faqs": [
            (
                "What is the price of outdoor LED bollard lights in India?",
                "Our {count} architectural garden bollard models are priced from {price_range}, engineered for residential lawns, villa driveways, and commercial landscapes."
            ),
            (
                "Are DECOON bollard lights waterproof for lawns with sprinklers?",
                "Yes. Our bollards feature weather-sealed die-cast aluminium bodies designed to handle rain, garden irrigation, and outdoor dust."
            ),
            (
                "Do you supply landscape bollard lights for large farmhouse or resort projects?",
                "Yes. Contact our Ludhiana or Mumbai team via WhatsApp for bulk project pricing, specification sheets, and pan-India dispatch."
            ),
        ],
    },
    "outdoor-step-lights": {
        "title": "Outdoor Step Lights, Solar Pillar & Garden Spike Lights | DECOON Lights",
        "h1": "Outdoor Step Lights, Solar Pillar & Garden Spike Lights",
        "kicker": "2026 New Arrivals · Recessed Stair Step & Landscape LEDs",
        "meta_desc": "Discover {count} architectural outdoor step lights, solar crystal pillar lights & 12W garden spike spotlights from DECOON Lights Ludhiana. Retail & wholesale India.",
        "keywords": "outdoor step lights India, staircase step light LED, garden spike spotlight 12W, solar crystal pillar light, landscape spotlight Ludhiana, recessed stair lights India, DECOON Lights",
        "lead": "Complete your architectural exterior and staircase detailing with our 2026 New Arrivals: {count} precision recessed step lights, 12W warm-white garden spike spotlights, and solar crystal pillar fixtures for pathways, trees, and modern steps.",
        "priority": "0.80",
        "guide": [
            (
                "Recessed Staircase Safety & Drama",
                "Install low-glare recessed LED step lights 6–8 inches above every second or third stair tread to create floating architectural depth and safe nighttime footing."
            ),
            (
                "Tree & Foliage Uplighting",
                "Position 12W warm-white garden spike spotlights at the base of palms, sculptural trees, and compound hedges to add rich vertical drama to your landscape."
            ),
            (
                "Zero-Wiring Solar Pillar Accents",
                "Our solar crystal pillar lights charge automatically by day and cast sparkling warm illumination across garden columns and terraces after dusk."
            ),
        ],
        "faqs": [
            (
                "What fixtures are included in Outdoor & Step Lights?",
                "This curated 2026 collection features {count} architectural exterior fixtures including 12W warm-white garden spike spotlights, recessed staircase step lights, and solar crystal pillar lamps."
            ),
            (
                "How do I get pricing for Outdoor & Step Lights?",
                "Click Enquire on WhatsApp or add any fixture to your Quote List for immediate retail or bulk project pricing from our Ludhiana sales desk."
            ),
            (
                "Can recessed step lights be used both indoors and outdoors?",
                "Yes. Our low-glare warm LED step lights work seamlessly on interior marble or wooden staircases as well as covered exterior villa entry steps."
            ),
        ],
    },
}


def format_inr(amount: int | float | None) -> str:
    if amount is None:
        return "Price on Request"
    n = int(round(amount))
    s = str(n)
    if len(s) <= 3:
        return f"₹{s}"
    last3 = s[-3:]
    rest = s[:-3]
    parts = []
    while len(rest) > 2:
        parts.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.append(rest)
    parts.reverse()
    return f"₹{','.join(parts)},{last3}"


def build_price_range(items: list[dict[str, Any]]) -> tuple[str, int | None, int | None]:
    prices = [
        int(round(p["price"]))
        for p in items
        if isinstance(p.get("price"), (int, float)) and p["price"] > 0
    ]
    if not prices:
        return "Price on Request", None, None
    lo, hi = min(prices), max(prices)
    if lo == hi:
        return format_inr(lo), lo, hi
    return f"{format_inr(lo)} – {format_inr(hi)}", lo, hi


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def render_category_page(
    cat_meta: dict[str, Any],
    items: list[dict[str, Any]],
    all_categories: list[dict[str, Any]],
    total_catalogue_count: int,
) -> str:
    slug = cat_meta["slug"]
    cat_name = cat_meta["name"]
    cfg = CATEGORY_SEO[slug]
    count = len(items)
    room_view_count = sum(1 for p in items if p.get("hasRoomView"))
    price_range_str, min_price, max_price = build_price_range(items)

    page_url = f"{BASE_URL}/{slug}/"
    interactive_cat_url = f"../?category={urllib.parse.quote_plus(cat_name)}#catalogue"
    cover_img_rel = cat_meta.get("coverImage") or (items[0]["image"] if items else "assets/hero-banner.webp")
    # Prefer an AI room view from this category if coverImage isn't ai_staged
    if not os.path.exists(cover_img_rel) and items:
        cover_img_rel = items[0]["image"]
    og_image_url = f"{BASE_URL}/{cover_img_rel}"

    meta_desc = cfg["meta_desc"].format(count=count, price_range=price_range_str)
    lead_copy = cfg["lead"].format(count=count, price_range=price_range_str)
    wa_text = urllib.parse.quote(
        f"Hello DECOON Lights, I am interested in your {cat_name} collection ({count} designs) from the 2026 Digital Showroom. Please share details and pricing."
    )
    wa_url = f"https://wa.me/919814441802?text={wa_text}"

    # Sort so AI room views appear first, preserving catalogue order within each group
    sorted_items = sorted(items, key=lambda p: (0 if p.get("hasRoomView") else 1))
    max_static_cards = 48 if count > 55 else count
    featured_items = sorted_items[:max_static_cards]

    # Build Schema.org JSON-LD @graph
    schema_products = []
    for idx, p in enumerate(sorted_items[:24], start=1):
        prod_url = f"{BASE_URL}/?product={urllib.parse.quote(p['id'])}"
        prod_img = f"{BASE_URL}/{p['image']}"
        prod_obj: dict[str, Any] = {
            "@type": "Product",
            "name": p.get("name") or p.get("model") or cat_name,
            "sku": p.get("model") or p["id"],
            "category": cat_name,
            "image": prod_img,
            "url": prod_url,
            "brand": {"@type": "Brand", "name": "DECOON Lights"},
        }
        if p.get("specs"):
            prod_obj["description"] = f"{p['name']} — {p['specs']} by DECOON Lights."
        if isinstance(p.get("price"), (int, float)) and p["price"] > 0:
            prod_obj["offers"] = {
                "@type": "Offer",
                "priceCurrency": "INR",
                "price": int(round(p["price"])),
                "availability": "https://schema.org/InStock",
                "url": prod_url,
                "seller": {"@id": f"{BASE_URL}/#organization"},
            }
        schema_products.append(
            {
                "@type": "ListItem",
                "position": idx,
                "item": prod_obj,
            }
        )

    faq_entities = [
        {
            "@type": "Question",
            "name": q,
            "acceptedAnswer": {
                "@type": "Answer",
                "text": a.format(count=count, price_range=price_range_str),
            },
        }
        for q, a in cfg["faqs"]
    ]

    ld_graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "@id": f"{page_url}#webpage",
                "url": page_url,
                "name": cfg["title"],
                "description": meta_desc,
                "inLanguage": "en-IN",
                "isPartOf": {"@id": f"{BASE_URL}/#website"},
                "about": {"@id": f"{BASE_URL}/#organization"},
                "primaryImageOfPage": {"@type": "ImageObject", "url": og_image_url},
                "breadcrumb": {"@id": f"{page_url}#breadcrumb"},
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{page_url}#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "DECOON Lights Showroom", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": cat_name, "item": page_url},
                ],
            },
            {
                "@type": "LightingStore",
                "@id": f"{BASE_URL}/#organization",
                "name": "DECOON Lights",
                "alternateName": "Deco-on Led Lights",
                "url": "https://decoonlights.com/",
                "image": f"{BASE_URL}/assets/about-showroom.webp",
                "telephone": "+91-98144-41802",
                "email": "info@decoonlights.com",
                "priceRange": "₹₹-₹₹₹₹",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "123, Opposite Siya Ram Opticals, Focal Point",
                    "addressLocality": "Ludhiana",
                    "addressRegion": "Punjab",
                    "postalCode": "141003",
                    "addressCountry": "IN",
                },
                "areaServed": [
                    {"@type": "Country", "name": "India"},
                    {"@type": "City", "name": "Ludhiana"},
                    {"@type": "City", "name": "Mumbai"},
                ],
                "sameAs": [
                    "https://decoonlights.com/",
                    "https://www.instagram.com/deco_onled/",
                    "https://www.facebook.com/people/Deco-on-Led-Lights/100054612392135/",
                ],
            },
            {
                "@type": "ItemList",
                "name": f"DECOON Lights {cat_name} Collection ({count} Designs)",
                "numberOfItems": count,
                "itemListElement": schema_products,
            },
            {
                "@type": "FAQPage",
                "mainEntity": faq_entities,
            },
        ],
    }

    # Pre-rendered static product cards
    cards_html_parts = []
    for p in featured_items:
        pid = p["id"]
        model = p.get("model") or pid.upper()
        name = p.get("name") or f"{model} {cat_name}"
        specs = p.get("specs") or (p.get("color") or f"DECOON Lights {cat_name}")
        price_val = p.get("price")
        price_max = p.get("priceMax")
        if isinstance(price_val, (int, float)) and price_val > 0:
            if isinstance(price_max, (int, float)) and price_max > price_val:
                price_label = f"{format_inr(price_val)} – {format_inr(price_max)}"
            else:
                price_label = format_inr(price_val)
        else:
            price_label = "Price on Request"

        deep_link = f"../?product={urllib.parse.quote(pid)}"
        img_src = f"../{p['image']}"
        alt_text = f"{name} ({model}) — {cat_name} by DECOON Lights Ludhiana India"
        badge_html = '<span class="seo-room-badge">Room View</span>' if p.get("hasRoomView") else ""

        cards_html_parts.append(
            f"""          <article class="seo-card">
            <a class="seo-card-media" href="{esc(deep_link)}">
              <img src="{esc(img_src)}" alt="{esc(alt_text)}" loading="lazy" decoding="async" />
              {badge_html}
            </a>
            <div class="seo-card-body">
              <div class="seo-card-model">{esc(model)}</div>
              <h3 class="seo-card-title"><a href="{esc(deep_link)}">{esc(name)}</a></h3>
              <p class="seo-card-specs">{esc(specs)}</p>
              <div class="seo-card-footer">
                <span class="seo-card-price">{esc(price_label)}</span>
                <a class="seo-card-link" href="{esc(deep_link)}">View Details &rarr;</a>
              </div>
            </div>
          </article>"""
        )
    cards_html = "\n".join(cards_html_parts)

    more_banner_html = ""
    if count > len(featured_items):
        more_banner_html = f"""
        <div class="seo-more-banner">
          <div>
            <h3>Explore All {count} {esc(cat_name)} in the Interactive Showroom</h3>
            <p>Filter by price range, finish, room view, or visual similarity, and build a WhatsApp quote list in seconds.</p>
          </div>
          <a href="{esc(interactive_cat_url)}" class="seo-btn-primary">View All {count} {esc(cat_name)} &rarr;</a>
        </div>"""

    guide_cards_html = "\n".join(
        f"""          <div class="seo-guide-card">
            <h3>{esc(title)}</h3>
            <p>{esc(body)}</p>
          </div>"""
        for title, body in cfg["guide"]
    )

    faq_html = "\n".join(
        f"""          <details class="faq-item">
            <summary>{esc(q)}</summary>
            <p>{esc(a.format(count=count, price_range=price_range_str))}</p>
          </details>"""
        for q, a in cfg["faqs"]
    )

    cat_chips_html = "\n".join(
        f'          <a href="../{esc(c["slug"])}/" class="seo-cat-chip{" is-current" if c["slug"] == slug else ""}"{" aria-current=\"page\"" if c["slug"] == slug else ""}>{esc(c["name"])} ({c["count"]})</a>'
        for c in all_categories
    )

    footer_cat_links_html = "\n".join(
        f'            <li><a href="../{esc(c["slug"])}/">{esc(c["name"])} ({c["count"]})</a></li>'
        for c in all_categories
    )

    room_view_stat = (
        f'<span class="seo-stat-pill"><strong>{room_view_count}/{count}</strong> Luxury Room Views</span>'
        if room_view_count > 0
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(cfg["title"])}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="keywords" content="{esc(cfg["keywords"])}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <meta name="author" content="DECOON Lights" />
  <meta name="theme-color" content="#0E0D0C" />
  <link rel="canonical" href="{esc(page_url)}" />

  <!-- Open Graph / Facebook -->
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="en_IN" />
  <meta property="og:site_name" content="DECOON Lights" />
  <meta property="og:url" content="{esc(page_url)}" />
  <meta property="og:title" content="{esc(cfg["title"])}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:image" content="{esc(og_image_url)}" />
  <meta property="og:image:alt" content="DECOON Lights {esc(cat_name)} luxury lighting showcase" />

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(cfg["title"])}" />
  <meta name="twitter:description" content="{esc(meta_desc)}" />
  <meta name="twitter:image" content="{esc(og_image_url)}" />

  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230E0D0C'/%3E%3Ccircle cx='32' cy='32' r='22' fill='none' stroke='%23CCA969' stroke-width='2.2'/%3E%3Ctext x='32' y='41' text-anchor='middle' font-family='Georgia,serif' font-size='27' font-weight='700' fill='%23CCA969'%3ED%3C/text%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../styles.css" />
  <link rel="stylesheet" href="../seo-category.css" />

  <!-- Schema.org Structured Data -->
  <script type="application/ld+json">
{json.dumps(ld_graph, indent=2, ensure_ascii=False)}
  </script>
</head>
<body>
  <!-- Quiet Atelier Ribbon -->
  <div class="top-ribbon">
    <div class="container top-ribbon-inner">
      <span><span class="ribbon-accent">DECOON Lights</span> &nbsp;&middot;&nbsp; Retail &middot; Wholesale &middot; Private-Label OEM</span>
      <span class="ribbon-right">
        <span>Ludhiana &middot; Mumbai &middot; Guzhen</span>
        <span aria-hidden="true">&middot;</span>
        <a href="tel:+919814441802">+91 98144 41802</a>
        <span aria-hidden="true">&middot;</span>
        <a href="https://www.instagram.com/deco_onled/" target="_blank" rel="noopener noreferrer">Instagram</a>
        <span aria-hidden="true">&middot;</span>
        <a href="https://www.facebook.com/people/Deco-on-Led-Lights/100054612392135/" target="_blank" rel="noopener noreferrer">Facebook</a>
      </span>
    </div>
  </div>

  <!-- Sticky Luxury Header -->
  <header class="site-header" id="top">
    <div class="container header-inner">
      <a href="../" class="brand-mark" aria-label="DECOON Lights Home">
        <span class="brand-emblem" aria-hidden="true">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 2v4" />
            <path d="M7 10a5 5 0 0 1 10 0c0 2.5-1.5 4.2-2.5 5.5-.4.5-.5 1-.5 1.5h-4c0-.5-.1-1-.5-1.5C8.5 14.2 7 12.5 7 10Z" />
            <path d="M10 20h4" />
            <path d="M4.5 10H2.5" />
            <path d="M21.5 10h-2" />
            <path d="m6.5 4.5 1.4 1.4" />
            <path d="m17.5 4.5-1.4 1.4" />
          </svg>
        </span>
        <span class="brand-text">
          <span class="brand-name">DECOON</span>
          <span class="brand-sub">Lights Showroom</span>
        </span>
      </a>

      <nav class="header-nav" aria-label="Primary sections">
        <a href="../#new-arrivals" class="nav-link">New Arrivals</a>
        <a href="../#collections" class="nav-link">All 11 Collections</a>
        <a href="{esc(interactive_cat_url)}" class="nav-link">Interactive Filter</a>
        <a href="../#about-us" class="nav-link">About Us</a>
        <a href="../#contact-us" class="nav-link">Contact Us</a>
      </nav>

      <div class="header-actions">
        <a href="{esc(interactive_cat_url)}" class="seo-btn-primary" style="padding: 9px 16px; font-size: 0.84rem;">Open Showroom &rarr;</a>
      </div>
    </div>
  </header>

  <main class="seo-page-main">
    <!-- Breadcrumbs -->
    <nav class="seo-breadcrumbs-bar" aria-label="Breadcrumb">
      <div class="container">
        <ol class="seo-breadcrumbs">
          <li><a href="../">DECOON Lights Showroom ({total_catalogue_count}+ Designs)</a></li>
          <li class="crumb-sep" aria-hidden="true">/</li>
          <li class="crumb-current" aria-current="page">{esc(cat_name)}</li>
        </ol>
      </div>
    </nav>

    <!-- Category Hero -->
    <section class="seo-hero">
      <div class="container">
        <div class="seo-hero-grid">
          <div>
            <span class="seo-kicker">{esc(cfg["kicker"])}</span>
            <h1>{esc(cfg["h1"])}</h1>
            <p class="seo-hero-lead">{esc(lead_copy)}</p>

            <div class="seo-stats-row">
              <span class="seo-stat-pill"><strong>{count}</strong> Curated Designs</span>
              <span class="seo-stat-pill"><strong>{esc(price_range_str)}</strong></span>
              {room_view_stat}
              <span class="seo-stat-pill"><strong>Ludhiana · Mumbai · Pan-India</strong></span>
            </div>

            <div class="seo-cta-row">
              <a href="{esc(interactive_cat_url)}" class="seo-btn-primary">
                Filter &amp; Build Quote List ({count}) &rarr;
              </a>
              <a href="{esc(wa_url)}" target="_blank" rel="noopener noreferrer" class="seo-btn-secondary">
                Enquire on WhatsApp (+91 98144 41802)
              </a>
            </div>
          </div>

          <div class="seo-hero-visual">
            <img src="../{esc(cover_img_rel)}" alt="DECOON Lights {esc(cat_name)} featured luxury interior fixture" fetchpriority="high" />
          </div>
        </div>
      </div>
    </section>

    <!-- Static Crawlable Product Showcase -->
    <section class="seo-catalog-section" aria-labelledby="catalogGridHeading">
      <div class="container">
        <div class="seo-section-head">
          <div>
            <h2 id="catalogGridHeading">2026 {esc(cat_name)} Collection</h2>
            <p class="seo-section-sub">
              Showing {len(featured_items)} of {count} {esc(cat_name.lower())} with live INR pricing. Click any fixture to inspect close-ups, sizes, and add to your WhatsApp quote list.
            </p>
          </div>
          <a href="{esc(interactive_cat_url)}" class="seo-btn-secondary">Open Interactive Filters &rarr;</a>
        </div>

        <div class="seo-grid">
{cards_html}
        </div>
{more_banner_html}
      </div>
    </section>

    <!-- Buying Guide & Showroom Authority -->
    <section class="seo-guide-section" aria-labelledby="buyingGuideHeading">
      <div class="container">
        <span class="seo-kicker">Architectural Lighting Guide · DECOON Lights India</span>
        <h2 id="buyingGuideHeading" style="font-family: var(--font-display); font-size: clamp(1.7rem, 3vw, 2.3rem); font-weight: 500; margin: 0;">
          Choosing the Right {esc(cat_name)} for Your Space
        </h2>
        <div class="seo-guide-grid">
{guide_cards_html}
        </div>
      </div>
    </section>

    <!-- Category FAQ -->
    <section class="seo-faq-section" aria-labelledby="catFaqHeading">
      <div class="container">
        <span class="seo-kicker">Frequently Asked Questions</span>
        <h2 id="catFaqHeading" style="font-family: var(--font-display); font-size: clamp(1.65rem, 3vw, 2.2rem); font-weight: 500; margin: 0;">
          {esc(cat_name)} — Pricing, Sizing &amp; Wholesale Supply
        </h2>
        <div class="seo-faq-list">
{faq_html}
        </div>
      </div>
    </section>

    <!-- Internal Linking Mesh Across All 11 Collections -->
    <section class="seo-collections-bar" aria-labelledby="otherCollectionsHeading">
      <div class="container">
        <h2 id="otherCollectionsHeading" style="font-family: var(--font-display); font-size: 1.55rem; font-weight: 500; margin: 0;">
          Browse All 11 DECOON Lights Collections ({total_catalogue_count}+ Designs)
        </h2>
        <div class="seo-collections-pills">
{cat_chips_html}
        </div>
      </div>
    </section>
  </main>

  <!-- Site Footer -->
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-about">
          <div class="brand-mark">
            <span class="brand-text">
              <span class="brand-name">DECOON</span>
              <span class="brand-sub">Lights</span>
            </span>
          </div>
          <p>
            Lighting for every space, every business, and every brand. Explore our 2026 portfolio of {total_catalogue_count}+ residential, architectural, commercial, and outdoor lighting designs for retail, wholesale, and private-label OEM supply.
          </p>
          <div class="footer-socials" aria-label="DECOON Lights Social Media">
            <a href="https://www.instagram.com/deco_onled/" target="_blank" rel="noopener noreferrer" class="social-pill">Instagram</a>
            <a href="https://www.facebook.com/people/Deco-on-Led-Lights/100054612392135/" target="_blank" rel="noopener noreferrer" class="social-pill">Facebook</a>
          </div>
        </div>

        <div class="footer-col">
          <h3>Explore</h3>
          <ul class="footer-links">
            <li><a href="../">Full Showroom ({total_catalogue_count}+ Designs)</a></li>
            <li><a href="../#new-arrivals">2026 New Arrivals</a></li>
            <li><a href="../#about-us">About DECOON Lights</a></li>
            <li><a href="../#contact-us">Contact Us &amp; Offices</a></li>
            <li><a href="https://decoonlights.com/" target="_blank" rel="noopener noreferrer">decoonlights.com &#8599;</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h3>Collections</h3>
          <ul class="footer-links">
{footer_cat_links_html}
          </ul>
        </div>

        <div class="footer-col">
          <h3>Reach DECOON Lights</h3>
          <ul class="footer-links">
            <li><a href="tel:+919814441802">Phone / WhatsApp: +91 98144 41802</a></li>
            <li><a href="tel:+919876896819">Sales Desk: +91 98768 96819</a></li>
            <li><a href="mailto:info@decoonlights.com">Email: info@decoonlights.com</a></li>
            <li>123, Opposite Siya Ram Opticals, Focal Point, Ludhiana, 141003</li>
            <li>Building No. 601, Main Road Versova, Mumbai</li>
            <li>NCN Town, Guzhen Market, China</li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <span>&copy; 2026 DECOON Lights. All Rights Reserved.</span>
        <span>All listed prices are in Indian Rupees (&#8377;) and subject to confirmation on order.</span>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def build_sitemap(categories: list[dict[str, Any]], by_cat: dict[str, list[dict[str, Any]]]) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
        "  <url>",
        f"    <loc>{BASE_URL}/</loc>",
        f"    <lastmod>{TODAY}</lastmod>",
        "    <changefreq>weekly</changefreq>",
        "    <priority>1.0</priority>",
        "    <image:image>",
        f"      <image:loc>{BASE_URL}/assets/hero-banner.webp</image:loc>",
        "      <image:title>DECOON Lights Luxury Double-Height Crystal Chandelier</image:title>",
        "    </image:image>",
        "    <image:image>",
        f"      <image:loc>{BASE_URL}/assets/about-showroom.webp</image:loc>",
        "      <image:title>DECOON Lights Architectural Lighting Showroom Ludhiana</image:title>",
        "    </image:image>",
        "  </url>",
    ]

    for c in categories:
        slug = c["slug"]
        name = c["name"]
        cfg = CATEGORY_SEO[slug]
        cover_img = c.get("coverImage") or ""
        items = by_cat.get(name, [])
        # Include cover image + up to 4 room-view product images per category for Google Images SEO
        seen_imgs: list[tuple[str, str]] = []
        if cover_img and os.path.exists(cover_img):
            seen_imgs.append((cover_img, f"DECOON Lights {name} Luxury Showroom"))
        for p in items:
            if len(seen_imgs) >= 5:
                break
            img = p.get("image")
            if img and os.path.exists(img) and all(img != s[0] for s in seen_imgs):
                seen_imgs.append((img, f"{p.get('name', name)} — DECOON Lights"))

        lines.append("  <url>")
        lines.append(f"    <loc>{BASE_URL}/{slug}/</loc>")
        lines.append(f"    <lastmod>{TODAY}</lastmod>")
        lines.append("    <changefreq>weekly</changefreq>")
        lines.append(f"    <priority>{cfg['priority']}</priority>")
        for img_rel, img_title in seen_imgs:
            lines.append("    <image:image>")
            lines.append(f"      <image:loc>{BASE_URL}/{esc(img_rel)}</image:loc>")
            lines.append(f"      <image:title>{esc(img_title)}</image:title>")
            lines.append("    </image:image>")
        lines.append("  </url>")

    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def main() -> None:
    with open("data/products.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    products = data["products"]
    categories = data["categories"]
    total_count = len(products)

    by_cat: dict[str, list[dict[str, Any]]] = {}
    for p in products:
        by_cat.setdefault(p["category"], []).append(p)

    # Sync accurate counts on category metadata
    for c in categories:
        c["count"] = len(by_cat.get(c["name"], []))

    generated_paths = []
    for c in categories:
        slug = c["slug"]
        assert slug in CATEGORY_SEO, f"Missing SEO config for category slug: {slug}"
        items = by_cat.get(c["name"], [])
        out_dir = slug
        os.makedirs(out_dir, exist_ok=True)
        out_file = os.path.join(out_dir, "index.html")
        page_html = render_category_page(c, items, categories, total_count)
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(page_html)
        generated_paths.append((out_file, len(items), len(page_html)))

    sitemap_xml = build_sitemap(categories, by_cat)
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(sitemap_xml)

    print(f"Generated {len(generated_paths)} static SEO category landing pages ({total_count} total products):")
    for path, cnt, size in generated_paths:
        print(f"  - {path:38s} | {cnt:3d} items | {size/1024:5.1f} KB")
    print(f"Updated sitemap.xml ({len(sitemap_xml)/1024:.1f} KB, {len(categories) + 1} canonical URLs)")


if __name__ == "__main__":
    main()
