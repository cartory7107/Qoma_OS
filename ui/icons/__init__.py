"""Qoma OS — Application Icon Generator.

Creates SVG-based icons for the application window and taskbar.
Run once to generate icons, or call generate_icons() programmatically.
"""

import subprocess
from pathlib import Path


ICON_DIR = Path(__file__).parent
ICON_DIR.mkdir(parents=True, exist_ok=True)

APP_ICON_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#2a2a5a;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#1a1a3e;stop-opacity:1" />
    </linearGradient>
    <linearGradient id="accent" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#7b7bff;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#5a5add;stop-opacity:1" />
    </linearGradient>
  </defs>
  <!-- Background rounded rect -->
  <rect x="16" y="16" width="480" height="480" rx="96" ry="96" fill="url(#bg)" />
  <!-- Outer ring -->
  <circle cx="256" cy="256" r="140" fill="none" stroke="url(#accent)" stroke-width="12" opacity="0.6" />
  <!-- Inner gear shape (simplified hexagon) -->
  <polygon points="256,150 330,200 330,312 256,362 182,312 182,200" fill="url(#accent)" opacity="0.9" />
  <!-- Center "Q" -->
  <text x="256" y="285" text-anchor="middle" font-family="Arial, sans-serif" font-weight="bold" font-size="120" fill="#ffffff">Q</text>
  <!-- Small dot -->
  <circle cx="330" cy="180" r="20" fill="#4ade80" />
</svg>"""


def generate_icons():
    """Generate icon files from SVG."""
    svg_path = ICON_DIR / "app_icon.svg"
    svg_path.write_text(APP_ICON_SVG)

    # Try to convert to PNG using various tools
    png_path = ICON_DIR / "app_icon.png"
    ico_path = ICON_DIR / "app_icon.ico"

    # Try rsvg-convert, then convert (ImageMagick), then cairosvg
    converted = False
    for cmd in [
        ["rsvg-convert", "-w", "256", "-h", "256", "-o", str(png_path), str(svg_path)],
        ["convert", str(svg_path), "-resize", "256x256", str(png_path)],
    ]:
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=10)
            if result.returncode == 0 and png_path.exists():
                converted = True
                break
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue

    # Try cairosvg (Python)
    if not converted:
        try:
            import cairosvg
            cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=256, output_height=256)
            converted = True
        except ImportError:
            pass

    if not converted and not png_path.exists():
        # Fallback: create a simple PNG with Pillow
        try:
            from PIL import Image, ImageDraw, ImageFont
            img = Image.new("RGBA", (256, 256), (26, 26, 62, 255))
            draw = ImageDraw.Draw(img)
            # Draw hexagon
            cx, cy, r = 128, 128, 80
            points = []
            import math
            for i in range(6):
                angle = math.pi / 6 + i * math.pi / 3
                points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
            draw.polygon(points, fill=(123, 123, 255, 230))
            # Draw "Q"
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 72)
            except Exception:
                font = ImageFont.load_default()
            draw.text((108, 88), "Q", fill=(255, 255, 255, 255), font=font)
            img.save(str(png_path))
        except Exception:
            pass  # Icons are optional, app works without them

    # Try to create ICO from PNG
    if png_path.exists():
        try:
            from PIL import Image
            img = Image.open(str(png_path))
            img.save(str(ico_path), sizes=[(48, 48), (32, 32), (16, 16)])
        except Exception:
            pass

    return svg_path, png_path if png_path.exists() else None, ico_path if ico_path.exists() else None


if __name__ == "__main__":
    svg, png, ico = generate_icons()
    print(f"SVG: {svg}")
    print(f"PNG: {png}")
    print(f"ICO: {ico}")