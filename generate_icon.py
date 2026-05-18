"""
generate_icon.py
----------------
Generates the CodePath app icon as PNG and ICO files
in all sizes needed for Windows, macOS, Linux, and Tkinter.

Design concept:
- Dark background (#0F1419) — minimal, premium
- Gold accent (#C8A951) — matches FAR BEYOND brand
- A diagonal "path" made of bit-like squares
- Suggests both a learning journey AND digital bits
"""

from PIL import Image, ImageDraw
from pathlib import Path

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

# Brand colors
BG = "#0F1419"          # near-black background
GOLD = "#C8A951"        # brand gold
GOLD_DIM = "#8A7338"    # darker gold for depth
WHITE = "#F5F1E6"       # warm off-white


def draw_icon(size: int) -> Image.Image:
    """Draw the CodePath icon at the given size."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Rounded square background
    radius = int(size * 0.22)
    d.rounded_rectangle(
        [(0, 0), (size - 1, size - 1)],
        radius=radius,
        fill=BG,
    )

    # Inner padding
    pad = int(size * 0.18)
    inner = size - (pad * 2)

    # Build the "path" — a diagonal trail of bit squares
    # from bottom-left to top-right. Larger squares at the end
    # = the learner growing as they progress.
    steps = 5
    base_box = inner / (steps * 1.6)

    for i in range(steps):
        # Position on diagonal
        t = i / (steps - 1)  # 0 → 1
        cx = pad + (inner * 0.18) + (inner * 0.7) * t
        cy = pad + inner - (inner * 0.18) - (inner * 0.7) * t

        # Square grows along the path
        box_size = base_box * (0.7 + 0.55 * t)
        half = box_size / 2

        # Color: dim gold → bright gold
        if i == steps - 1:
            color = GOLD              # final = bright gold
        elif i == 0:
            color = GOLD_DIM          # first = dim
        else:
            color = GOLD_DIM if i < 2 else GOLD

        # Slight rounded corners on each "bit"
        bit_radius = max(1, int(box_size * 0.18))
        d.rounded_rectangle(
            [(cx - half, cy - half), (cx + half, cy + half)],
            radius=bit_radius,
            fill=color,
        )

    return img


# ---- 1. Generate all PNG sizes ----
sizes = [16, 24, 32, 48, 64, 128, 256, 512, 1024]
png_paths = {}
for s in sizes:
    img = draw_icon(s)
    path = OUT / f"icon_{s}.png"
    img.save(path, "PNG")
    png_paths[s] = path
    print(f"  ✓ {path.name}")

# ---- 2. Generate Windows .ico (multi-resolution) ----
ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
base = draw_icon(256)
ico_path = OUT / "icon.ico"
base.save(ico_path, format="ICO", sizes=ico_sizes)
print(f"  ✓ {ico_path.name} (Windows)")

# ---- 3. Main PNG used by Tkinter / Linux ----
main_png = OUT / "icon.png"
draw_icon(256).save(main_png, "PNG")
print(f"  ✓ {main_png.name} (Tkinter / Linux)")

print("\n✅ All icons generated in ./assets/")
