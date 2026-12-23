#!/usr/bin/env python3
"""Wordless cat crime scene: a proud cat, an overturned flowerpot, and
the muddy paw it is holding up in a 'not me' gesture. Pure PIL drawing,
no external assets, no lettering anywhere in the picture."""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample, downscaled at the end
W = H = 1024 * S
INK = (59, 42, 32)         # warm outline brown


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, b, **kw):
    d.ellipse(box(*b), **kw)


def poly(d, seq, **kw):
    d.polygon(pts(seq), **kw)


def line(d, seq, fill, width=6, joint="curve"):
    d.line(pts(seq), fill=fill, width=int(sc(width)), joint=joint)


def arc(d, b, start, end, fill, width=6):
    d.arc(box(*b), start, end, fill=fill, width=int(sc(width)))


def rrect(d, b, r, **kw):
    d.rounded_rectangle(box(*b), radius=sc(r), **kw)


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def thick_curve(d, seq, fill, width, outline=None, ow=0):
    """A limb/tail stamped as overlapping discs: smooth, no joint spikes."""
    passes = [(outline, width + 2 * ow)] if outline else []
    passes.append((fill, width))
    for colour, w in passes:
        r = w / 2
        for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
            steps = max(1, int(math.hypot(x1 - x0, y1 - y0) / 3))
            for i in range(steps + 1):
                x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
                ellipse(d, (x - r, y - r, x + r, y + r), fill=colour)


def leaf(d, cx, cy, length, width, angle_deg, fill, vein=(46, 110, 62)):
    """A pointed leaf centred at (cx, cy), pointing along angle_deg."""
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    tip = (cx + ux * length / 2, cy + uy * length / 2)
    base = (cx - ux * length / 2, cy - uy * length / 2)
    side1 = bez(base, (cx + vx * width, cy + vy * width),
                (cx + ux * length * 0.28 + vx * width * 0.7,
                 cy + uy * length * 0.28 + vy * width * 0.7), tip)
    side2 = bez(tip, (cx + ux * length * 0.28 - vx * width * 0.7,
                      cy + uy * length * 0.28 - vy * width * 0.7),
                (cx - vx * width, cy - vy * width), base)
    poly(d, side1 + side2, fill=fill, outline=INK, width=int(sc(4)))
    line(d, [base, tip], vein, 3)


def paw_print(d, cx, cy, size, angle_deg, fill=(112, 80, 50)):
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    # main pad
    r = size
    ellipse(d, (cx - r, cy - r * 0.82, cx + r, cy + r * 0.82), fill=fill)
    for off, fwd in ((-1.25, 0.85), (-0.45, 1.35), (0.45, 1.35), (1.25, 0.85)):
        tx = cx + vx * off * size + ux * fwd * size
        ty = cy + vy * off * size + uy * fwd * size
        tr = size * 0.36
        ellipse(d, (tx - tr, ty - tr, tx + tr, ty + tr), fill=fill)


def draw():
    img = Image.new("RGB", (W, H), (168, 205, 198))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- wall: soft vertical gradient + wainscot line ----
    for y in range(0, 1024):
        t = y / 1024
        d.line([(0, sc(y)), (W, sc(y))],
               fill=(int(176 - 34 * t), int(212 - 30 * t), int(202 - 26 * t)))
    # window light shaft from upper left
    poly(d, [(60, 0), (430, 0), (760, 700), (300, 700)], fill=(255, 246, 205, 52))
    # baseboard
    d.rectangle(box(0, 648, 1024, 692), fill=(240, 232, 214))
    line(d, [(0, 648), (1024, 648)], (120, 140, 132), 4)
    line(d, [(0, 692), (1024, 692)], INK, 5)

    # ---- floor: warm planks in perspective ----
    d.rectangle(box(0, 692, 1024, 1024), fill=(196, 142, 92))
    for i, y in enumerate((742, 806, 884, 972)):
        line(d, [(0, y), (1024, y)], (160, 108, 66), 4)
    for x, y0, y1 in ((150, 692, 742), (560, 692, 742), (330, 742, 806),
                      (820, 742, 806), (90, 806, 884), (640, 806, 884),
                      (420, 884, 972), (900, 884, 972), (200, 972, 1024),
                      (720, 972, 1024)):
        line(d, [(x, y0), (x - 14, y1)], (160, 108, 66), 4)
    for y in range(692, 1024, 6):  # gentle floor shading
        t = (y - 692) / 332
        d.line([(0, sc(y)), (W, sc(y))], fill=(120, 70, 35, int(46 * t)))

    # ---- crooked picture frame on the wall (collateral damage) ----
    frame = Image.new("RGBA", (sc(300), sc(240)), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle([0, 0, sc(300), sc(240)], radius=sc(10),
                         fill=(250, 244, 224), outline=(122, 82, 48), width=int(sc(16)))
    # simple fish silhouette inside
    fd.polygon(pts([(70, 120), (150, 78), (215, 120), (150, 162)]), fill=(96, 160, 190))
    fd.polygon(pts([(215, 120), (258, 88), (258, 152)]), fill=(96, 160, 190))
    fd.ellipse(box(102, 108, 120, 126), fill=(250, 244, 224))
    frame = frame.rotate(9, resample=Image.BICUBIC, expand=True)
    img.paste(frame, (int(sc(96)), int(sc(84))), frame)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- round rug under the cat: its throne ----
    ellipse(d, (428, 792, 992, 986), fill=(178, 74, 74), outline=INK, width=int(sc(5)))
    ellipse(d, (462, 812, 956, 966), fill=(205, 104, 92))
    ellipse(d, (508, 834, 908, 944), fill=(232, 168, 130))
    ellipse(d, (560, 852, 852, 924), fill=(245, 205, 160))

    # soft contact shadows
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(box(70, 800, 470, 900), fill=(70, 40, 20, 90))     # pot
    sd.ellipse(box(470, 850, 920, 962), fill=(70, 40, 20, 80))    # cat
    shadow = shadow.filter(ImageFilter.GaussianBlur(sc(14)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    for x, y, r in ((150, 664, 10), (210, 676, 7), (96, 680, 6), (268, 668, 5)):
        ellipse(d, (x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(96, 66, 42, 200))

    # ================= overturned flowerpot (left) =================
    # spilled soil fan
    soil = [(300, 742), (404, 782), (478, 842), (452, 902), (330, 928),
            (176, 918), (92, 866), (116, 794), (208, 756)]
    poly(d, soil, fill=(96, 66, 42), outline=INK, width=int(sc(5)))
    for x, y, r in ((210, 812, 13), (286, 844, 16), (352, 806, 11), (168, 850, 9),
                    (322, 780, 8), (398, 848, 10), (250, 872, 8)):
        ellipse(d, (x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(74, 48, 30))
    for x, y in ((196, 800), (268, 820), (338, 838), (150, 832), (300, 788), (384, 822)):
        ellipse(d, (x - 4, y - 3, x + 4, y + 3), fill=(150, 112, 76))

    # pot body lying on its side, mouth facing right toward the cat
    pot_body = [(118, 640), (300, 676), (318, 830), (150, 856), (104, 748)]
    poly(d, pot_body, fill=(196, 102, 64), outline=INK, width=int(sc(6)))
    poly(d, [(118, 640), (300, 676), (306, 724), (112, 700)], fill=(214, 122, 78))
    line(d, [(112, 700), (306, 724)], INK, 4)
    # crack zigzag
    line(d, [(196, 706), (222, 742), (204, 770), (232, 806)], (110, 52, 32), 5)
    line(d, [(222, 742), (258, 752)], (110, 52, 32), 4)
    # rim + dark mouth ellipse
    ellipse(d, (252, 652, 392, 856), fill=(222, 130, 84), outline=INK, width=int(sc(6)))
    ellipse(d, (282, 678, 378, 830), fill=(70, 46, 30), outline=INK, width=int(sc(5)))
    ellipse(d, (300, 706, 366, 802), fill=(88, 60, 38))
    # broken shard in front
    poly(d, [(392, 884), (452, 862), (470, 898), (420, 916)], fill=(206, 112, 70),
         outline=INK, width=int(sc(5)))
    line(d, [(414, 880), (440, 896)], (110, 52, 32), 4)

    # sprawled plant: stems arcing out of the mouth, leaves flopped
    thick_curve(d, bez((330, 748), (420, 700), (470, 720), (512, 776)),
                (66, 138, 78), 11, outline=INK, ow=3)
    thick_curve(d, bez((322, 772), (398, 782), (436, 820), (448, 866)),
                (66, 138, 78), 10, outline=INK, ow=3)
    leaf(d, 516, 792, 118, 34, 38, (88, 172, 96))
    leaf(d, 452, 878, 104, 30, 72, (76, 158, 86))
    leaf(d, 470, 716, 96, 28, -18, (98, 184, 104))
    leaf(d, 392, 676, 84, 25, -52, (88, 172, 96))
    # the victim: one big pink flower, face down, petals splayed
    fx, fy = 486, 862
    for ang in range(0, 360, 51):
        a = math.radians(ang)
        px, py = fx + 52 * math.cos(a), fy + 36 * math.sin(a)
        ellipse(d, (px - 40, py - 26, px + 40, py + 26), fill=(244, 150, 178),
                outline=INK, width=int(sc(4)))
    ellipse(d, (fx - 26, fy - 20, fx + 26, fy + 20), fill=(250, 196, 84),
            outline=INK, width=int(sc(4)))
    for x, y in ((fx - 10, fy - 6), (fx + 8, fy + 2), (fx - 2, fy + 10)):
        ellipse(d, (x - 4, y - 4, x + 4, y + 4), fill=(214, 150, 44))
    # fallen petals
    for x, y, r in ((462, 920, 20), (606, 906, 17), (520, 940, 15)):
        ellipse(d, (x - r, y - r * 0.55, x + r, y + r * 0.55), fill=(244, 170, 192),
                outline=INK, width=int(sc(3)))

    # ================= muddy paw-print trail: pot -> cat =================
    paw_print(d, 356, 952, 17, -62)
    paw_print(d, 462, 922, 18, -54)
    paw_print(d, 566, 956, 18, -66)

    # ================= THE CAT =================
    ORANGE = (240, 148, 64)
    ORANGE_D = (214, 116, 44)
    CREAM = (253, 238, 214)
    cx = 688

    # tail curling round the right side, tip flicking up smugly
    tail = bez((806, 856), (936, 856), (962, 742), (906, 664)) + \
        bez((906, 664), (884, 622), (852, 606), (826, 618))[1:]
    thick_curve(d, tail, ORANGE, 52, outline=INK, ow=4)
    for t in (0.32, 0.52, 0.72, 0.9):
        i = int(t * (len(tail) - 1))
        x, y = tail[i]
        line(d, [(x - 14, y - 10), (x + 13, y + 12)], ORANGE_D, 12)
    ellipse(d, (796, 590, 858, 646), fill=CREAM, outline=INK, width=int(sc(4)))

    # body: proud pear, chest out
    body = bez((cx - 52, 470), (cx - 168, 560), (cx - 178, 760), (cx - 150, 884)) + \
        bez((cx - 150, 884), (cx - 60, 922), (cx + 96, 922), (cx + 152, 884))[1:] + \
        bez((cx + 152, 884), (cx + 178, 740), (cx + 164, 552), (cx + 56, 470))[1:]
    poly(d, body, fill=ORANGE, outline=INK, width=int(sc(6)))
    # cream chest/belly
    belly = bez((cx - 34, 528), (cx - 100, 620), (cx - 100, 800), (cx - 66, 886)) + \
        bez((cx - 66, 886), (cx - 10, 908), (cx + 58, 908), (cx + 84, 880))[1:] + \
        bez((cx + 84, 880), (cx + 108, 760), (cx + 96, 610), (cx + 52, 528))[1:] + \
        bez((cx + 52, 528), (cx + 30, 500), (cx - 14, 500), (cx - 34, 528))[1:]
    poly(d, belly, fill=CREAM)
    # flank stripes
    for sx, sy, ex, ey in ((cx - 146, 640, cx - 104, 654), (cx - 152, 716, cx - 108, 728),
                           (cx + 146, 640, cx + 108, 654), (cx + 152, 716, cx + 110, 728)):
        line(d, [(sx, sy), (ex, ey)], ORANGE_D, 14)

    # hind paws planted wide at the base
    for hx in (cx - 128, cx + 128):
        ellipse(d, (hx - 62, 862, hx + 62, 922), fill=ORANGE, outline=INK, width=int(sc(6)))
        for tx in (-30, 0, 30):
            line(d, [(hx + tx, 884), (hx + tx, 906)], INK, 4)
    # mud on the left hind paw
    ellipse(d, (cx - 162, 896, cx - 116, 918), fill=(96, 66, 42, 190))

    # left front leg straight down, paw neat (the 'innocent' one)
    thick_curve(d, bez((cx - 70, 566), (cx - 86, 700), (cx - 82, 820), (cx - 78, 884)),
                ORANGE, 54, outline=INK, ow=4)
    ellipse(d, (cx - 116, 862, cx - 40, 916), fill=ORANGE, outline=INK, width=int(sc(6)))
    for tx in (-22, 4):
        line(d, [(cx - 78 + tx, 882), (cx - 78 + tx, 902)], INK, 4)

    # right front leg RAISED toward viewer: the muddy evidence paw
    thick_curve(d, bez((cx + 84, 620), (cx + 168, 600), (cx + 196, 540), (cx + 188, 478)),
                ORANGE, 56, outline=INK, ow=4)
    line(d, [(cx + 150, 566), (cx + 196, 540)], ORANGE_D, 13)
    px, py = cx + 196, 428           # paw pad facing the viewer
    ellipse(d, (px - 66, py - 72, px + 66, py + 72), fill=ORANGE, outline=INK, width=int(sc(6)))
    for tx, ty in ((-40, -52), (-14, -66), (14, -66), (40, -52)):   # toes
        ellipse(d, (px + tx - 17, py + ty - 17, px + tx + 17, py + ty + 17),
                 fill=ORANGE, outline=INK, width=int(sc(5)))
    # pink pads, smeared with mud
    ellipse(d, (px - 30, py + 2, px + 30, py + 48), fill=(244, 150, 160), outline=INK, width=int(sc(4)))
    for tx, ty in ((-36, -34), (-12, -44), (12, -44), (36, -34)):
        ellipse(d, (px + tx - 11, py + ty - 11, px + tx + 11, py + ty + 11),
                 fill=(244, 150, 160), outline=INK, width=int(sc(3)))
    ellipse(d, (px - 34, py + 14, px + 6, py + 52), fill=(96, 66, 42, 215))
    ellipse(d, (px + 8, py - 52, px + 40, py - 22), fill=(96, 66, 42, 200))
    ellipse(d, (px - 52, py - 18, px - 24, py + 8), fill=(96, 66, 42, 180))

    # ---- head: chin lifted, looking away ----
    hx, hy = cx - 6, 356
    # ears
    poly(d, [(hx - 138, hy - 78), (hx - 158, hy - 196), (hx - 52, hy - 138)],
         fill=ORANGE, outline=INK, width=int(sc(6)))
    poly(d, [(hx + 138, hy - 78), (hx + 162, hy - 192), (hx + 54, hy - 140)],
         fill=ORANGE, outline=INK, width=int(sc(6)))
    poly(d, [(hx - 128, hy - 104), (hx - 138, hy - 168), (hx - 76, hy - 128)], fill=(244, 170, 170))
    poly(d, [(hx + 128, hy - 104), (hx + 140, hy - 164), (hx + 78, hy - 130)], fill=(244, 170, 170))
    ellipse(d, (hx - 158, hy - 142, hx + 158, hy + 150), fill=ORANGE, outline=INK, width=int(sc(6)))
    # forehead stripes
    for sx in (-56, 0, 56):
        line(d, [(hx + sx, hy - 138), (hx + sx, hy - 96)], ORANGE_D, 13)
    for sx, sy, ex, ey in ((-150, -20, -104, -8), (-146, 34, -102, 40),
                           (150, -20, 104, -8), (146, 34, 102, 40)):
        line(d, [(hx + sx, hy + sy), (hx + ex, hy + ey)], ORANGE_D, 12)
    # cream muzzle
    ellipse(d, (hx - 96, hy + 34, hx + 96, hy + 146), fill=CREAM)
    # eyes: half-lidded, pupils slid away from the crime (to the right)
    for ex in (hx - 66, hx + 66):
        ellipse(d, (ex - 34, hy - 44, ex + 34, hy + 26), fill=(255, 252, 244),
                 outline=INK, width=int(sc(5)))
        ellipse(d, (ex + 6, hy - 26, ex + 30, hy + 16), fill=(70, 140, 90), outline=INK, width=int(sc(3)))
        ellipse(d, (ex + 15, hy - 18, ex + 23, hy + 8), fill=(30, 26, 24))
        ellipse(d, (ex + 17, hy - 14, ex + 22, hy - 7), fill=(255, 255, 255))
        # heavy smug eyelid
        poly(d, [(ex - 36, hy - 46), (ex + 36, hy - 46), (ex + 34, hy - 18),
                 (ex, hy - 28), (ex - 34, hy - 18)], fill=ORANGE)
        line(d, [(ex - 34, hy - 20), (ex, hy - 30), (ex + 34, hy - 20)], INK, 5)
    # raised innocent brows
    arc(d, (hx - 104, hy - 96, hx - 30, hy - 52), 200, 330, INK, 6)
    arc(d, (hx + 30, hy - 96, hx + 104, hy - 52), 210, 340, INK, 6)
    # nose + smug asymmetric mouth, tiny fang of triumph
    poly(d, [(hx - 20, hy + 52), (hx + 20, hy + 52), (hx, hy + 76)],
         fill=(232, 110, 128), outline=INK, width=int(sc(4)))
    line(d, [(hx, hy + 76), (hx, hy + 90)], INK, 5)
    arc(d, (hx - 58, hy + 66, hx + 2, hy + 116), 15, 130, INK, 6)
    arc(d, (hx - 2, hy + 66, hx + 66, hy + 122), 40, 165, INK, 6)
    poly(d, [(hx + 34, hy + 104), (hx + 50, hy + 102), (hx + 42, hy + 126)],
         fill=(255, 255, 255), outline=INK, width=int(sc(3)))
    # whiskers, swept back with pride
    for wy, tilt in ((66, -8), (88, 4), (110, 16)):
        line(d, [(hx - 84, hy + wy), (hx - 196, hy + wy + tilt)], (120, 96, 80), 4)
        line(d, [(hx + 84, hy + wy), (hx + 196, hy + wy + tilt)], (120, 96, 80), 4)
    # blush of pure innocence
    ellipse(d, (hx - 138, hy + 52, hx - 84, hy + 88), fill=(244, 150, 140, 110))
    ellipse(d, (hx + 84, hy + 52, hx + 138, hy + 88), fill=(244, 150, 140, 110))
    ellipse(d, (hx - 132, hy + 78, hx - 92, hy + 106), fill=(96, 66, 42, 190))
    ellipse(d, (hx - 104, hy + 104, hx - 78, hy + 122), fill=(96, 66, 42, 170))

    # a leaf stuck on its head like a jaunty hat: it was THERE
    leaf(d, hx - 96, hy - 158, 150, 40, -128, (88, 172, 96))
    # one pink petal on the other ear
    ellipse(d, (hx + 96, hy - 176, hx + 156, hy - 138), fill=(244, 150, 178),
            outline=INK, width=int(sc(4)))

    # ================= crime-scene dressing =================
    # blank yellow evidence tents (no lettering, by design)
    for ex, ey, s_ in ((176, 950, 0.9),):
        w, h = 54 * s_, 62 * s_
        poly(d, [(ex - w, ey), (ex, ey - h), (ex + w, ey)], fill=(250, 204, 64),
             outline=INK, width=int(sc(5)))
        poly(d, [(ex, ey - h), (ex + w, ey), (ex + w * 0.34, ey)], fill=(232, 178, 44))
    # striped tape across the bottom corners, framing the scene
    for seq in ([(-30, 1010), (330, 946)], [(1054, 1010), (724, 952)]):
        line(d, seq, INK, 40)
        line(d, seq, (250, 204, 64), 30)
        (x0, y0), (x1, y1) = seq
        for t in (0.12, 0.32, 0.52, 0.72, 0.9):
            bx, by = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            line(d, [(bx - 12, by + 13), (bx + 12, by - 13)], INK, 11)

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = draw()
    img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
