"""Render a TikTok-style caption (white text, dark stroke, color emoji) to a transparent PNG.
usage: python3 caption.py "line1|line2" out.png [fontsize] [width]
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

TEXT_FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


APPLE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apple_emoji")


def apple_emoji(cluster):
    """Apple (iPhone) emoji PNG from emoji-datasource-apple, named by codepoints."""
    cps = [f"{ord(c):x}" for c in cluster]
    for name in ("-".join(cps), "-".join(c for c in cps if c != "fe0f"), "-".join(cps + ["fe0f"])):
        p = os.path.join(APPLE_DIR, name + ".png")
        if os.path.exists(p):
            return Image.open(p).convert("RGBA")
    return None


def is_emoji(ch):
    cp = ord(ch)
    return cp >= 0x1F000 or 0x2600 <= cp <= 0x27BF or cp in (0xFE0F, 0x200D)


def segments(line):
    segs, cur, cur_emoji = [], "", None
    for ch in line:
        e = is_emoji(ch)
        if cur and e != cur_emoji:
            segs.append((cur, cur_emoji))
            cur = ""
        cur += ch
        cur_emoji = e
    if cur:
        segs.append((cur, cur_emoji))
    return segs


def render(text, out, size=46, width=720):
    font = ImageFont.truetype(TEXT_FONT, size)
    efont = ImageFont.truetype(EMOJI_FONT, 109)
    stroke = max(2, size // 14)
    lines = text.split("|")
    line_h = int(size * 1.25)
    canvas = Image.new("RGBA", (width, line_h * len(lines) + 2 * stroke + 10), (0, 0, 0, 0))
    for i, line in enumerate(lines):
        parts = []
        for seg, emo in segments(line):
            if emo:
                # group into clusters: ZWJ / VS16 attach to the previous glyph
                clusters = []
                for ch in seg:
                    if clusters and (ch in "️‍" or clusters[-1].endswith("‍")):
                        clusters[-1] += ch
                    else:
                        clusters.append(ch)
                for ch in clusters:
                    im = apple_emoji(ch)
                    if im is None:  # fall back to Noto if no Apple image
                        im = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
                        ImageDraw.Draw(im).text((0, 0), ch, font=efont, embedded_color=True)
                    im = im.crop(im.getbbox() or (0, 0, 1, 1))
                    h = int(size * 1.0)
                    im = im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS)
                    parts.append(("img", im))
            else:
                parts.append(("txt", seg))
        total = 0
        for kind, p in parts:
            total += p.width + 4 if kind == "img" else int(font.getlength(p))
        x = (width - total) // 2
        y = 5 + i * line_h
        d = ImageDraw.Draw(canvas)
        for kind, p in parts:
            if kind == "txt":
                d.text((x, y), p, font=font, fill="white", stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
                x += int(font.getlength(p))
            else:
                canvas.alpha_composite(p, (x + 2, y + int(size * 0.12)))
                x += p.width + 4
    canvas.save(out)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 46,
           int(sys.argv[4]) if len(sys.argv) > 4 else 720)
