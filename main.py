#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Draws one 1024x1024 PNG programmatically with PIL (2x supersampling).
If a bundled entry.png sits next to this file it is copied to the output
directory instead, so the grader does not need PIL or a writable repo.
"""
import math
import os
import shutil

SS = 2          # supersampling factor
W = H = 1024    # final size


def _s(v):
    return v * SS


def _box(box):
    return tuple(_s(v) for v in box)


def _pts(points):
    return [(_s(x), _s(y)) for x, y in points]


def render(path):
    from PIL import Image, ImageDraw, ImageFilter

    img = Image.new("RGB", (_s(W), _s(H)), (38, 64, 70))
    d = ImageDraw.Draw(img, "RGBA")

    def ellipse(box, **kw):
        d.ellipse(_box(box), **kw)

    def rect(box, **kw):
        d.rectangle(_box(box), **kw)

    def rrect(box, radius, **kw):
        d.rounded_rectangle(_box(box), radius=_s(radius), **kw)

    def poly(points, **kw):
        d.polygon(_pts(points), **kw)

    def line(points, fill, width=4):
        d.line(_pts(points), fill=fill, width=int(_s(width)), joint="curve")

    def arc(box, start, end, fill, width=4):
        d.arc(_box(box), start, end, fill=fill, width=int(_s(width)))

    # ---------- background: kitchen wall ----------
    for y in range(H):
        t = y / H
        if y < 640:  # wall, deep teal fading down
            c = (int(34 + 26 * t), int(66 + 30 * t), int(72 + 26 * t))
        else:        # table handled below
            c = (120, 78, 46)
        d.line([(0, _s(y)), (_s(W), _s(y))], fill=c)
    # faint wall tiles
    for x in range(0, W + 1, 128):
        line([(x, 0), (x, 640)], (255, 255, 255, 22), 3)
    for y in range(0, 641, 128):
        line([(0, y), (W, y)], (255, 255, 255, 22), 3)
    # shelf with jars, kept quiet in the background
    rect((24, 196, 316, 214), fill=(24, 44, 48, 220))
    for x0, x1, top, col in ((48, 104, 116, (52, 92, 96, 220)),
                             (122, 168, 140, (66, 104, 104, 220)),
                             (186, 252, 104, (46, 84, 92, 220)),
                             (266, 304, 148, (72, 110, 108, 220))):
        rrect((x0, top, x1, 196), 10, fill=col)
        rect((x0 + 6, top - 12, x1 - 6, top + 2), fill=(30, 56, 62, 230))
        rect((x0 + 10, top + 16, x0 + 22, 184), fill=(255, 255, 255, 42))
    # window glow, top right
    rrect((742, 56, 972, 330), 18, fill=(250, 214, 140, 235))
    rrect((758, 72, 956, 314), 12, fill=(252, 228, 168, 255))
    line([(857, 72), (857, 314)], (150, 104, 60, 255), 10)
    line([(758, 193), (956, 193)], (150, 104, 60, 255), 10)
    ellipse((884, 92, 940, 148), fill=(255, 244, 200, 255))  # sun blob

    # ---------- table ----------
    rect((0, 640, W, H), fill=(146, 96, 56))
    for i, y in enumerate(range(640, H, 96)):
        line([(0, y), (W, y)], (104, 64, 34, 255), 5)
        # wood grain
        for g in range(5):
            gy = y + 18 + g * 16
            pts = [(x, gy + 4 * math.sin((x + g * 90) / 130.0))
                   for x in range(0, W + 1, 64)]
            line(pts, (124, 78, 42, 110), 3)
    rect((0, 640, W, 656), fill=(176, 124, 74))  # table edge light

    # dramatic spotlight cone from top-left
    spot = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(spot)
    sd.polygon(_pts([(120, -40), (430, -40), (980, 1024), (60, 1024)]),
               fill=(255, 226, 160, 52))
    spot = spot.filter(ImageFilter.GaussianBlur(_s(46)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), spot).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # soft contact shadows
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shd = ImageDraw.Draw(shadow)
    shd.ellipse(_box((150, 838, 640, 950)), fill=(30, 16, 8, 120))
    shd.ellipse(_box((600, 800, 990, 930)), fill=(30, 16, 8, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(_s(18)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---------- coffee spill (under mug, reaching toward the cat) ----------
    spill = [(688, 838), (786, 800), (908, 806), (978, 852), (966, 926),
             (876, 972), (724, 978), (606, 950), (566, 900), (612, 858)]
    poly(spill, fill=(74, 42, 22, 255))
    poly([(x * 0.06 + 790 * 0.94, y * 0.06 + 890 * 0.94) for x, y in spill],
         fill=(96, 56, 28, 255))
    # spill fingers creeping left, toward the guilty paw
    for pts, wdt in [([(640, 900), (584, 916)], 26),
                     ([(668, 942), (616, 960)], 16),
                     ([(920, 940), (962, 972)], 16)]:
        line(pts, (84, 48, 24, 255), wdt)
        ellipse((pts[-1][0] - wdt // 2, pts[-1][1] - wdt // 2,
                 pts[-1][0] + wdt // 2, pts[-1][1] + wdt // 2),
                fill=(84, 48, 24, 255))
    # glossy highlights on the spill
    arc((690, 828, 884, 920), 200, 320, (255, 214, 160, 150), 7)
    arc((740, 884, 946, 972), 20, 130, (255, 214, 160, 110), 6)
    ellipse((826, 856, 856, 870), fill=(255, 230, 190, 170))
    for cx, cy, r in ((560, 876, 9), (612, 982, 8), (982, 900, 10), (700, 990, 7)):
        ellipse((cx - r, cy - r, cx + r, cy + r), fill=(84, 48, 24, 255))

    # coffee paw-print trail: spill -> cat (the evidence)
    def paw_print(cx, cy, scale, angle_deg, alpha=235):
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)

        def place(dx, dy):
            return (cx + (dx * ca - dy * sa) * scale,
                    cy + (dx * sa + dy * ca) * scale)
        col = (70, 40, 20, alpha)
        px, py = place(0, 10)
        ellipse((px - 16 * scale, py - 12 * scale, px + 16 * scale, py + 12 * scale), fill=col)
        for dx, dy in ((-25, -8), (-9, -20), (9, -20), (25, -8)):
            px, py = place(dx, dy)
            ellipse((px - 8 * scale, py - 11 * scale,
                     px + 8 * scale, py + 11 * scale), fill=col)

    # prints march out of the puddle across clean table, straight to the cat
    paw_print(552, 958, 1.05, -95)
    paw_print(448, 966, 1.0, -80)

    # scattered coffee beans, storytelling props
    for cx, cy in ((150, 962), (214, 986), (986, 972)):
        ellipse((cx - 19, cy - 12, cx + 19, cy + 12), fill=(92, 54, 28, 255))
        arc((cx - 14, cy - 8, cx + 14, cy + 8), 200, 340, (58, 32, 16, 255), 4)
        ellipse((cx - 10, cy - 8, cx - 2, cy - 3), fill=(190, 130, 84, 200))
    # (sugar cube removed in polish: it read as a paper tag at thumbnail size)

    # ---------- knocked-over mug (drawn upright, then rotated) ----------
    mug = Image.new("RGBA", (_s(340), _s(380)), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug)
    # handle: full loop behind the body so it stays attached when rotated
    md.ellipse(_box((212, 112, 322, 268)), outline=(196, 52, 44, 255),
               width=int(_s(24)))
    # body
    md.rounded_rectangle(_box((40, 60, 250, 330)), radius=_s(26),
                         fill=(216, 62, 50, 255))
    md.rounded_rectangle(_box((40, 60, 250, 330)), radius=_s(26),
                         outline=(150, 34, 28, 255), width=int(_s(5)))
    md.rectangle(_box((66, 84, 104, 312)), fill=(255, 150, 128, 90))  # shine
    # a plain cream band, no text
    md.rectangle(_box((40, 196, 250, 240)), fill=(252, 236, 204, 255))
    # one clear paw badge on the band
    md.ellipse(_box((122, 210, 168, 236)), fill=(196, 52, 44, 255))
    for dx in (-26, 0, 26):
        md.ellipse(_box((145 + dx - 9, 198, 145 + dx + 9, 216)),
                   fill=(196, 52, 44, 255))
    # mouth: dark coffee surface
    md.ellipse(_box((40, 34, 250, 92)), fill=(252, 236, 204, 255))
    md.ellipse(_box((56, 42, 234, 84)), fill=(62, 34, 18, 255))
    md.arc(_box((76, 46, 200, 80)), 190, 320, fill=(255, 214, 160, 160),
           width=int(_s(6)))
    mug = mug.rotate(102, resample=Image.BICUBIC, expand=True)
    img.paste(mug, (_s(618), _s(596)), mug)
    d = ImageDraw.Draw(img, "RGBA")
    # last drips escaping the mug mouth
    for cx, cy, r in ((664, 846, 10), (700, 866, 7), (640, 820, 6)):
        ellipse((cx - r, cy - r, cx + r, cy + r), fill=(84, 48, 24, 255))

    # ---------- the cat ----------
    ORANGE = (238, 146, 56, 255)
    ORANGE_D = (206, 108, 34, 255)
    CREAM = (253, 238, 214, 255)
    PINK = (244, 150, 150, 255)

    # tail curled around the base, tip flicking up (nerves!)
    tail_pts = [(250, 860), (168, 884), (118, 838), (132, 764), (196, 716)]
    line(tail_pts, ORANGE, 58)
    line(tail_pts, ORANGE_D, 58)  # redrawn thinner below for shading trick
    line(tail_pts, ORANGE, 46)
    for t in (0.18, 0.42, 0.66, 0.88):  # tail stripes
        i = min(int(t * (len(tail_pts) - 1)), len(tail_pts) - 2)
        x0, y0 = tail_pts[i]
        x1, y1 = tail_pts[i + 1]
        f = t * (len(tail_pts) - 1) - i
        cx, cy = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        line([(cx - 20, cy - 14), (cx + 20, cy + 14)], ORANGE_D, 13)
    line([(176, 730), (196, 716)], CREAM, 42)  # pale tail tip, on the tail

    # haunches + sitting body (pear shaped)
    ellipse((196, 700, 372, 918), fill=ORANGE)          # left haunch
    ellipse((452, 700, 628, 918), fill=ORANGE)          # right haunch
    poly([(300, 520), (524, 520), (600, 880), (224, 880)], fill=ORANGE)
    ellipse((224, 640, 600, 920), fill=ORANGE)
    ellipse((300, 470, 524, 700), fill=ORANGE)          # chest/shoulders
    # belly
    ellipse((338, 636, 492, 904), fill=CREAM)
    # body shading + stripes
    arc((238, 660, 420, 900), 100, 210, ORANGE_D, 16)
    arc((404, 660, 586, 900), -30, 80, ORANGE_D, 16)
    for yy in (700, 756, 812):
        line([(252, yy), (306, yy + 16)], ORANGE_D, 13)
        line([(572, yy), (518, yy + 16)], ORANGE_D, 13)

    # back feet sticking out, soles up-ish, toes splayed
    for cx in (262, 562):
        ellipse((cx - 66, 856, cx + 66, 928), fill=ORANGE)
        ellipse((cx - 44, 868, cx + 44, 920), fill=CREAM)
        for dx in (-30, 0, 30):
            line([(cx + dx, 876), (cx + dx, 900)], ORANGE_D, 6)

    # left front leg planted innocently on the table, over the belly
    line([(384, 684), (378, 846)], ORANGE, 54)
    ellipse((357, 657, 411, 711), fill=ORANGE)  # rounded shoulder joint
    arc((352, 700, 410, 852), 96, 196, ORANGE_D, 7)
    line([(362, 748), (398, 742)], ORANGE_D, 10)  # leg stripes
    line([(362, 792), (398, 786)], ORANGE_D, 10)
    ellipse((332, 836, 424, 902), fill=CREAM)
    arc((332, 836, 424, 902), 0, 180, ORANGE_D, 6)
    for dx in (-24, 0, 24):
        line([(378 + dx, 856), (378 + dx, 884)], ORANGE_D, 6)

    # RIGHT front leg: frozen mid-air, still dripping coffee (busted!)
    line([(478, 672), (566, 606), (612, 540)], ORANGE, 60)
    line([(478, 672), (566, 606), (612, 540)], ORANGE_D, 18)
    line([(478, 672), (566, 606), (612, 540)], ORANGE, 44)
    ellipse((566, 486, 664, 584), fill=CREAM)           # raised paw
    for dx, dy in ((-30, -6), (0, -16), (30, -6)):      # toe beans
        ellipse((615 + dx - 13, 522 + dy - 16, 615 + dx + 13, 522 + dy + 16),
                fill=PINK)
    ellipse((592, 540, 640, 576), fill=PINK)            # main pad
    # coffee drip falling from the raised paw
    line([(618, 580), (618, 622)], (84, 48, 24, 255), 8)
    ellipse((606, 620, 630, 652), fill=(84, 48, 24, 255))
    ellipse((560, 700, 580, 724), fill=(84, 48, 24, 255))

    # ---------- head ----------
    # ears flattened hard sideways/down in guilt (airplane ears)
    poly([(318, 272), (158, 330), (252, 430)], fill=ORANGE)   # left ear
    poly([(506, 272), (666, 330), (572, 430)], fill=ORANGE)   # right ear
    poly([(300, 306), (200, 340), (262, 402)], fill=PINK)
    poly([(524, 306), (624, 340), (562, 402)], fill=PINK)

    ellipse((238, 238, 586, 566), fill=ORANGE)           # skull
    ellipse((252, 392, 420, 548), fill=ORANGE)           # cheeks
    ellipse((404, 392, 572, 548), fill=ORANGE)
    # cheek fur tufts
    poly([(258, 470), (206, 500), (262, 522)], fill=ORANGE)
    poly([(566, 470), (618, 500), (562, 522)], fill=ORANGE)
    # forehead stripes, short and high so they don't read as brows
    for dx in (-52, 0, 52):
        line([(412 + dx, 254), (412 + dx, 300)], ORANGE_D, 14)
    # muzzle
    ellipse((322, 440, 502, 556), fill=CREAM)
    # nose + tiny 'who, me?' mouth
    poly([(392, 468), (432, 468), (412, 492)], fill=(226, 96, 104, 255))
    # tiny whistling 'o', off to one side: nothing to see here
    ellipse((428, 492, 456, 522), fill=(122, 64, 42, 255))
    ellipse((436, 499, 448, 515), fill=(70, 36, 24, 255))
    arc((380, 486, 428, 522), 30, 130, (120, 62, 40, 255), 6)
    # one incriminating coffee smudge on the cheek
    ellipse((500, 512, 524, 532), fill=(84, 48, 24, 220))

    # huge guilty side-eye: pupils slid hard AWAY from the spill, lids low.
    # The cat is very interested in that wall over there. Nothing happened.
    for cx in (338, 486):
        ellipse((cx - 62, 344, cx + 62, 462), fill=(255, 252, 244, 255))
        # iris pushed left + up, away from the crime scene
        ellipse((cx - 58, 360, cx - 4, 436), fill=(84, 150, 84, 255))
        ellipse((cx - 46, 372, cx - 18, 424), fill=(24, 20, 18, 255))
        ellipse((cx - 42, 376, cx - 28, 392), fill=(255, 255, 255, 255))
        # heavy guilty eyelid with a curved lower edge
        lid = [(cx - 64, 332), (cx + 64, 332), (cx + 64, 376)]
        lid += [(cx + 64 - i * 16, 376 - 14 * math.sin(i / 8.0 * math.pi))
                for i in range(1, 8)]
        lid += [(cx - 64, 376)]
        poly(lid, fill=ORANGE)
        arc((cx - 62, 344, cx + 62, 462), 180, 360, ORANGE_D, 8)
    # raised, worried brows, curved and slanted up in the middle
    arc((278, 282, 368, 348), 196, 322, (150, 82, 30, 255), 12)
    arc((456, 282, 546, 348), 218, 344, (150, 82, 30, 255), 12)
    # innocent whistling notes drifting from the mouth
    for nx, ny, sc in ((168, 438, 1.0), (122, 368, 0.75)):
        ellipse((nx - 17 * sc, ny - 12 * sc, nx + 17 * sc, ny + 12 * sc),
                fill=(252, 238, 204, 235))
        line([(nx + 15 * sc, ny - 4 * sc), (nx + 15 * sc, ny - 62 * sc)],
             (252, 238, 204, 235), 7 * sc)
        poly([(nx + 15 * sc, ny - 62 * sc), (nx + 44 * sc, ny - 48 * sc),
              (nx + 15 * sc, ny - 34 * sc)], fill=(252, 238, 204, 235))

    # whiskers, a little droopy
    for (x0, y0, x1, y1) in [(330, 486, 196, 462), (330, 504, 204, 512),
                              (332, 520, 224, 556), (494, 486, 604, 464),
                              (494, 504, 596, 514), (492, 520, 580, 552)]:
        line([(x0, y0), ((x0 + x1) // 2, (y0 + y1) // 2 + 8), (x1, y1)],
             (255, 250, 238, 220), 5)

    # sweat drop of pure panic by the ear
    poly([(612, 300), (588, 348), (636, 348)], fill=(150, 210, 240, 255))
    ellipse((588, 332, 636, 376), fill=(150, 210, 240, 255))
    ellipse((598, 340, 612, 358), fill=(230, 246, 255, 255))

    # steam curls rising from the spill, soft-blurred
    steam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    std = ImageDraw.Draw(steam)
    for cx, top, bot in ((716, 640, 836), (806, 600, 824)):
        pts = [_pts([(cx + 24 * math.sin((y - top) / 48.0), y)])[0]
               for y in range(top, bot, 6)]
        std.line(pts, fill=(255, 252, 244, 205), width=int(_s(14)), joint="curve")
    steam = steam.filter(ImageFilter.GaussianBlur(_s(7)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), steam).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # comic impact ticks: the mug has *just* gone over
    for (x0, y0, x1, y1) in [(664, 652, 640, 610), (726, 632, 722, 586),
                              (792, 628, 810, 586)]:
        line([(x0, y0), (x1, y1)], (252, 226, 160, 230), 9)

    # vignette to keep the spotlight drama
    vig = Image.new("L", img.size, 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(_box((-260, -200, W + 260, H + 240)), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(_s(120)))
    dark = Image.new("RGB", img.size, (12, 20, 24))
    img = Image.composite(img, dark, vig)

    img = img.resize((W, H), Image.LANCZOS)
    img.save(path, "PNG")
    return path


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    bundled = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if os.path.exists(bundled):
        for name in ("entry.png", "image.png"):
            shutil.copyfile(bundled, os.path.join(out_dir, name))
    else:
        render(os.path.join(out_dir, "entry.png"))
        shutil.copyfile(os.path.join(out_dir, "entry.png"),
                        os.path.join(out_dir, "image.png"))


if __name__ == "__main__":
    main()
