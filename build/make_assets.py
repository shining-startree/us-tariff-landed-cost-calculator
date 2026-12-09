"""Regenerate the icon set and the OG card.  python3 build/make_assets.py"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
L = "/usr/share/fonts/truetype/liberation/"
SER = L + "LiberationSerif-Regular.ttf"
SERB = L + "LiberationSerif-Bold.ttf"
SAN = L + "LiberationSans-Regular.ttf"
SANB = L + "LiberationSans-Bold.ttf"
MONO = L + "LiberationMono-Regular.ttf"
MONOB = L + "LiberationMono-Bold.ttf"

INK = (23, 19, 15)
INK2 = (34, 28, 22)
PAPER = (246, 241, 230)
PAPER50 = (252, 249, 242)
RED = (178, 51, 39)
RED_DARK = (126, 31, 23)
RED_LIGHT = (201, 85, 63)
GREY = (110, 97, 82)
TAN = (201, 190, 169)
MUTED = (110, 97, 82)


def f(path, size):
    return ImageFont.truetype(path, size)


def rounded(draw, box, r, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def icon(size, bg):
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rounded(d, (0, 0, s - 1, s - 1), int(s * 0.22), bg)
    # stamp body
    m = s * 0.24
    top = s * 0.32
    body_h = s * 0.30
    d.rounded_rectangle((m, top, s - m, top + body_h), radius=int(s * 0.03),
                        outline=PAPER, width=max(2, int(s * 0.035)))
    # red lines inside the stamp face
    lw = max(3, int(s * 0.055))
    d.rounded_rectangle((m + s * 0.08, top + s * 0.09, s * 0.55, top + s * 0.09 + lw), radius=lw // 2, fill=RED)
    d.rounded_rectangle((m + s * 0.08, top + s * 0.19, s * 0.43, top + s * 0.19 + lw), radius=lw // 2, fill=RED)
    # base
    d.rounded_rectangle((s * 0.30, top + body_h + s * 0.02, s * 0.70, top + body_h + s * 0.11), radius=int(s * 0.02),
                        outline=PAPER, width=max(2, int(s * 0.035)))
    # handle
    d.rounded_rectangle((s * 0.40, s * 0.13, s * 0.60, s * 0.24), radius=int(s * 0.02), fill=PAPER)
    # spark
    d.rounded_rectangle((s * 0.74, s * 0.20, s * 0.795, s * 0.215), radius=2, fill=RED)
    d.rounded_rectangle((s * 0.760, s * 0.175, s * 0.775, s * 0.24), radius=2, fill=RED)
    return img.resize((size, size), Image.LANCZOS)


def og():
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # ruled ledger lines
    for y in range(0, H, 34):
        d.line([(0, y), (W, y)], fill=(237, 229, 213), width=1)
    # warm corner wash
    glow = Image.new("RGB", (W, H), PAPER)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W - 620, -420, W + 180, 260), fill=(238, 219, 209))
    img = Image.blend(img, glow, 0.35)
    d = ImageDraw.Draw(img)

    # header
    d.rounded_rectangle((72, 66, 112, 106), radius=10, fill=INK)
    d.rectangle((83, 80, 101, 91), outline=PAPER, width=2)
    d.rectangle((83, 86, 92, 88), fill=RED)
    d.text((126, 72), "TARIFF DESK", font=f(SANB, 22), fill=INK)
    d.text((126, 98), "US DUTY & LANDED COST", font=f(MONO, 13), fill=MUTED)

    # headline
    d.text((72, 168), "What does one unit", font=f(SERB, 66), fill=INK)
    d.text((72, 238), "actually land at?", font=f(SERB, 66), fill=RED)

    d.text((72, 332), "MFN + Section 301 + 232 + MPF + HMF", font=f(MONO, 18), fill=INK2)
    d.text((72, 364), "Landed cost per unit and the retail price you need,", font=f(SAN, 19), fill=(61, 52, 42))
    d.text((72, 390), "from a supplier price and a country of origin.", font=f(SAN, 19), fill=(61, 52, 42))

    # rules / chips
    chips = ["15 verified presets", "no signup", "runs in your browser"]
    x = 72
    for c in chips:
        tw = d.textlength(c, font=f(SAN, 15))
        rounded(d, (x, 424, x + tw + 26, 456), 16, (237, 229, 213))
        d.text((x + 13, 431), c, font=f(SAN, 15), fill=INK2)
        x += tw + 34

    # right: dark receipt card
    cx0, cy0, cx1, cy1 = 742, 118, 1128, 540
    d.rounded_rectangle((cx0 + 10, cy0 + 14, cx1 + 10, cy1 + 14), radius=18, fill=(214, 204, 186))
    d.rounded_rectangle((cx0, cy0, cx1, cy1), radius=18, fill=INK2)
    d.text((cx0 + 30, cy0 + 26), "LANDED COST / UNIT", font=f(MONO, 13), fill=(150, 138, 120))
    d.text((cx0 + 300, cy0 + 26), "ESTIMATE", font=f(MONO, 11), fill=(230, 167, 158))

    d.text((cx0 + 28, cy0 + 56), "$7.07", font=f(MONOB, 74), fill=PAPER50)
    d.text((cx0 + 268, cy0 + 104), "/unit", font=f(SAN, 20), fill=(170, 158, 140))

    d.text((cx0 + 30, cy0 + 158), "500 T-shirts from China, 36.5% duty", font=f(SAN, 15), fill=(190, 178, 160))

    # stack bar
    segs = [(0.42, GREY), (0.10, TAN), (0.18, RED), (0.14, RED_LIGHT), (0.11, (167, 154, 135)), (0.05, (189, 178, 160))]
    bw = cx1 - cx0 - 60
    bx = cx0 + 30
    by = cy0 + 192
    for frac, col in segs:
        w = int(bw * frac)
        d.rectangle((bx, by, bx + w - 3, by + 20), fill=col)
        bx += w
    d.text((cx0 + 30, by + 30), "goods", font=f(MONO, 11), fill=(150, 138, 120))
    d.text((cx0 + 190, by + 30), "tariffs", font=f(MONO, 11), fill=(201, 85, 63))
    d.text((cx0 + 300, by + 30), "fees", font=f(MONO, 11), fill=(150, 138, 120))

    # line items
    rows = [("MFN duty", "16.5%"), ("Section 301 · List 4A", "7.5%"), ("Forced labour 301", "12.5%"),
            ("MPF · informal", "$2.77"), ("HMF · ocean", "0.125%")]
    ry = cy0 + 262
    for label, val in rows:
        d.text((cx0 + 30, ry), label, font=f(SAN, 14), fill=(196, 184, 166))
        tw = d.textlength(val, font=f(MONO, 14))
        d.text((cx1 - 30 - tw, ry), val, font=f(MONO, 14), fill=PAPER50)
        d.line([(cx0 + 30, ry + 24), (cx1 - 30, ry + 24)], fill=(58, 50, 41), width=1)
        ry += 33

    # footer
    d.line([(72, 556), (W - 72, 556)], fill=(211, 197, 171), width=1)
    d.text((72, 574), "HTSUS 2026 Rev 23  ·  USTR 91 FR 47318  ·  CBP FY2027 fees  ·  estimates only",
           font=f(MONO, 13), fill=MUTED)
    d.text((W - 72 - d.textlength("shining-startree.github.io", font=f(MONO, 13)), 574),
           "shining-startree.github.io", font=f(MONO, 13), fill=MUTED)

    img.save(ROOT / "og-image.png", optimize=True)
    print("og-image.png", (ROOT / "og-image.png").stat().st_size // 1024, "KB")


def main():
    icon(32, INK).save(ROOT / "favicon-32.png")
    icon(192, INK).save(ROOT / "favicon-192.png")
    icon(180, INK).save(ROOT / "apple-touch-icon.png")
    og()


if __name__ == "__main__":
    main()
