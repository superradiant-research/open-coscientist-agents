"""Render the saved benchmark to a new PNG. Requires Pillow 10 or later."""
import json
import statistics
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DATA = Path(__file__).with_name("proximity-results.json")
INK, MUTED, LINE = "#142D43", "#455F71", "#D4E0E5"
OLD, NEW = "#48678C", "#00786C"


def font(size, bold):
    mac = Path("/System/Library/Fonts/HelveticaNeue.ttc")
    if mac.exists():
        return ImageFont.truetype(str(mac), size, index=int(bold))
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def render(result):
    samples = result["samples_ns"]
    pairs = list(zip(samples["old"], samples["new"], strict=True))
    reduction = statistics.median(100 * (1 - new / old) for old, new in pairs)
    wins = sum(new < old for old, new in pairs)
    image = Image.new("RGB", (2400, 1240), "#FBFCFD")
    draw = ImageDraw.Draw(image)

    def label(x, y, text, size, color=INK, bold=False, anchor="lm"):
        draw.text((x * 2, y * 2), text, font=font(size * 2, bold),
                  fill=color, anchor=anchor)

    def box(x, y, width, height, color):
        draw.rectangle((2 * x, 2 * y, 2 * (x + width) - 1, 2 * (y + height) - 1),
                       fill=color)

    box(0, 0, 1200, 7, NEW)
    label(46, 48, "OPEN COSCIENTIST    /    PERFORMANCE", 17, NEW, True)
    label(46, 103, "Writing each edge once halves build time", 44, bold=True)
    label(46, 153, "Fresh graph  •  256 hypotheses  •  32,640 unique edges in both versions",
          23, MUTED)
    box(46, 190, 1108, 1, LINE)
    label(46, 223, "MEDIAN TIME TO BUILD EDGES", 17, MUTED, True)
    label(865, 223, "EDGE WRITES", 17, MUTED, True)
    box(833, 214, 1, 288, LINE)
    for tick in range(0, 41, 10):
        x = 187 + tick * 13
        box(x, 258, 1, 225, LINE)
        label(x, 504, str(tick), 17, MUTED, anchor="mm")
    for key, title, color, y in (("old", "Original", OLD, 303),
                                  ("new", "Updated", NEW, 436)):
        ms = statistics.median(samples[key]) / 1e6
        width = round(ms * 13)
        label(46, y, title, 24, bold=True)
        box(187, y - 28, width, 56, color)
        label(202 + width, y, f"{ms:.2f} ms", 23, color, True)
        # Eight illustrative rows and columns, one square per ordered pair.
        for i in range(8):
            for j in range(8):
                active = j > i or (key == "old" and j < i)
                box(865 + j * 12, y - 47 + i * 12, 10, 10,
                    color if active else "#E1E9ED")
        label(985, y - 12, f'{result["writes"][key]:,}', 27, color, True)
        label(985, y + 20, "Both orders" if key == "old" else "One per pair", 19, MUTED)

    box(0, 535, 1200, 85, "#E4F3F0")
    label(46, 577, f"{reduction:.1f}% less time", 28, NEW, True)
    label(310, 577, f"Median paired reduction  •  Faster in {wins} of {len(pairs)} trials  •  Apple M1 Pro",
          21, INK)
    return image


if __name__ == "__main__":
    results = json.loads(DATA.read_text())["results"]
    case = next(r for r in results if (r["existing"], r["added"]) == (0, 256))
    with Path(sys.argv[1]).open("xb") as file:
        render(case).save(file, format="PNG")
