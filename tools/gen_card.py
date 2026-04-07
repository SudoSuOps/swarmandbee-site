#!/usr/bin/env python3
"""Generate dark-themed data card images for X posts and OG images.

Usage:
    python3 gen_card.py dimensions         → dimension scoring card
    python3 gen_card.py deed <deed_id>     → single deed card
    python3 gen_card.py og-eval            → OG image for /eval page
    python3 gen_card.py og-deed            → OG image for /deed page
    python3 gen_card.py og-home            → OG image for homepage
    python3 gen_card.py stats              → live stats card
"""
import sys
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

# Brand colors
BG = "#04040a"
CARD = "#090912"
BORDER = "#141420"
TEXT = "#c8c8d0"
MUTED = "#7a7a90"
DIM = "#505068"
ACCENT = "#d4a017"
GREEN = "#22c55e"

OUT_DIR = Path("/home/swarm/swarmandbee-site/cards")
OUT_DIR.mkdir(exist_ok=True)

# Try to load JetBrains Mono, fall back to default
def get_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()

FONT_SM = get_font(18)
FONT_MD = get_font(24)
FONT_LG = get_font(32, bold=True)
FONT_XL = get_font(48, bold=True)
FONT_LABEL = get_font(14)


def draw_bar(draw, x, y, width, fill_pct, color=ACCENT, height=12):
    """Draw a progress bar."""
    draw.rectangle([x, y, x + width, y + height], fill=BORDER)
    fill_w = int(width * fill_pct)
    if fill_w > 0:
        draw.rectangle([x, y, x + fill_w, y + height], fill=color)


def card_dimensions(output=None):
    """Generate the 5-dimension scoring card."""
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Border
    draw.rectangle([0, 0, W-1, H-1], outline=BORDER, width=2)

    # Header
    draw.text((60, 40), "SWARM & BEE", fill=ACCENT, font=FONT_LG)
    draw.text((60, 85), "EVALUATION METHODOLOGY", fill=DIM, font=FONT_LABEL)

    # Title
    draw.text((60, 130), "The Five Coordinates", fill=TEXT, font=FONT_XL)
    draw.text((60, 190), "Every deed carries a property inspection, not just an appraisal.", fill=MUTED, font=FONT_SM)

    # Dimension bars
    dims = [
        ("structure", 0.968, "strongest"),
        ("domain_expertise", 0.940, ""),
        ("accuracy", 0.930, ""),
        ("completeness", 0.899, ""),
        ("specificity", 0.849, "quality gap"),
    ]

    y = 250
    for name, score, note in dims:
        color = MUTED if note == "quality gap" else ACCENT
        draw.text((60, y), name, fill=DIM, font=FONT_MD)
        draw.text((340, y), f"{score:.3f}", fill=color, font=FONT_MD)
        draw_bar(draw, 440, y + 6, 500, score, color=color)
        if note:
            draw.text((960, y), note, fill=DIM, font=FONT_LABEL)
        y += 55

    # Footer
    draw.line([(60, H - 100), (W - 60, H - 100)], fill=BORDER, width=1)
    draw.text((60, H - 80), "n=500 Royal Jelly pairs  |  dual-judge validated  |  April 2026", fill=DIM, font=FONT_LABEL)
    draw.text((60, H - 55), "swarmandbee.ai/eval", fill=ACCENT, font=FONT_SM)

    # Stats right side
    draw.text((W - 300, H - 80), "99% agreement", fill=GREEN, font=FONT_SM)
    draw.text((W - 300, H - 55), "10 data points per deed", fill=TEXT, font=FONT_LABEL)

    out = output or OUT_DIR / "dimensions.png"
    img.save(out)
    print(f"Saved: {out}")
    return out


def card_stats(deeds=19996, rj=18584, agreement=99, dimensions=5, output=None):
    """Generate live stats card."""
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W-1, H-1], outline=BORDER, width=2)

    draw.text((60, 40), "SWARM & BEE", fill=ACCENT, font=FONT_LG)
    draw.text((60, 85), "AI TRAINING DATA REFINERY", fill=DIM, font=FONT_LABEL)

    # Big number
    draw.text((60, 150), f"{deeds:,}", fill=ACCENT, font=get_font(96, bold=True))
    draw.text((60, 260), "DEEDS SCORED", fill=DIM, font=FONT_MD)

    # Stats grid
    stats = [
        (f"{rj:,}", "ROYAL JELLY"),
        (f"{agreement}%", "JUDGE AGREEMENT"),
        (f"{dimensions}", "DIMENSIONS"),
        ("3", "INDEPENDENT JUDGES"),
    ]
    x = 60
    for val, label in stats:
        draw.text((x, 340), val, fill=TEXT, font=FONT_LG)
        draw.text((x, 380), label, fill=DIM, font=FONT_LABEL)
        x += 280

    # Footer
    draw.line([(60, H - 100), (W - 60, H - 100)], fill=BORDER, width=1)
    draw.text((60, H - 70), "dual-judge scored  |  blockchain anchored  |  deed certified", fill=DIM, font=FONT_LABEL)
    draw.text((60, H - 45), "swarmandbee.ai", fill=ACCENT, font=FONT_SM)

    out = output or OUT_DIR / "stats.png"
    img.save(out)
    print(f"Saved: {out}")
    return out


def card_og(page, title, subtitle, output=None):
    """Generate an OG image for a specific page."""
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W-1, H-1], outline=BORDER, width=2)

    # Accent line at top
    draw.rectangle([0, 0, W, 4], fill=ACCENT)

    draw.text((60, 50), "SWARM & BEE", fill=ACCENT, font=FONT_LG)
    draw.text((60, 95), page.upper(), fill=DIM, font=FONT_LABEL)

    # Title — wrap if long
    words = title.split()
    lines = []
    line = ""
    for w in words:
        test = f"{line} {w}".strip()
        if len(test) > 28:
            lines.append(line)
            line = w
        else:
            line = test
    if line:
        lines.append(line)

    y = 180
    for l in lines:
        draw.text((60, y), l, fill=TEXT, font=get_font(64, bold=True))
        y += 80

    draw.text((60, y + 20), subtitle, fill=MUTED, font=FONT_MD)

    # Footer
    draw.text((60, H - 55), f"swarmandbee.ai/{page.lower().replace(' ', '')}/", fill=ACCENT, font=FONT_SM)

    out = output or OUT_DIR / f"og-{page.lower().replace(' ', '-')}.png"
    img.save(out)
    print(f"Saved: {out}")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dimensions"

    if cmd == "dimensions":
        card_dimensions()
    elif cmd == "stats":
        card_stats()
    elif cmd == "og-eval":
        card_og("eval", "We prove the score.", "Three judges. Five dimensions. Every improvement tested against ground truth.")
    elif cmd == "og-deed":
        card_og("deed", "Search any deed.", "19,000+ deeds scored by two independent judges. Blockchain anchored.")
    elif cmd == "og-home":
        card_og("home", "Proof of Location for AI.", "Dual-judge scored. Deed certified. Blockchain anchored.")
    elif cmd == "og-blog":
        card_og("blog", "Building in public.", "From the refinery floor. What we're scoring, shipping, and proving.")
    elif cmd == "og-shop":
        card_og("shop", "Buy scored datasets.", "Royal Jelly quality. Dual-judge certified. Instant delivery.")
    elif cmd == "all":
        card_dimensions()
        card_stats()
        for page in ["eval", "deed", "home", "blog", "shop"]:
            globals()[f"card_og"](
                *{"eval": ("eval", "We prove the score.", "Three judges. Five dimensions. Every improvement tested against ground truth."),
                  "deed": ("deed", "Search any deed.", "19,000+ deeds scored by two independent judges. Blockchain anchored."),
                  "home": ("home", "Proof of Location for AI.", "Dual-judge scored. Deed certified. Blockchain anchored."),
                  "blog": ("blog", "Building in public.", "From the refinery floor. What we're scoring, shipping, and proving."),
                  "shop": ("shop", "Buy scored datasets.", "Royal Jelly quality. Dual-judge certified. Instant delivery."),
                 }[page]
            )
    else:
        print(f"Unknown command: {cmd}")
        print("Usage: gen_card.py [dimensions|stats|og-eval|og-deed|og-home|og-blog|og-shop|all]")
