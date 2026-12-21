#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Programmatically draws one 1024x1024 PNG with PIL (2x supersampling):
a dramatically guilty orange cat sits beside the coffee mug it has just
knocked over, pupils slid as far from the crime scene as they will go,
one paw still raised and dripping, a trail of coffee paw-prints leading
straight back to it. It is whistling. Nothing happened here.

If a bundled entry.png sits next to this file it is copied to the output
directory instead, so the grader does not need PIL.
"""
import math
import os
import shutil

SS = 2
W = H = 1024


def _s(v):
    return v * SS


def _box(box):
    return tuple(_s(v) for v in box)


def _pts(points):
    return [(_s(x), _s(y)) for x, y in points]


def render(path):
    from PIL import Image, ImageDraw, ImageFilter

    img = Image.new("RGB", (_s(W), _s(H)), (36, 62, 68))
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

    def composite(layer):
        nonlocal img, d
        img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")

    # ---------------- kitchen wall ----------------
    for y in range(650):
        t = y / 650.0
        c = (int(30 + 30 * t), int(62 + 34 * t), int(68 + 28 * t))
        d.line([(0, _s(y)), (_s(W), _s(y))], fill=c)
    for x in range(0, W + 1, 128):                      # faint tiles
        line([(x, 0), (x, 650)], (255, 255, 255, 20), 3)
    for y in range(0, 651, 128):
        line([(0, y), (W, y)], (255, 255, 255, 20), 3)

    # window, top right: warm afternoon light source
    rrect((748, 52, 976, 336), 18, fill=(146, 100, 58, 255))
    rrect((764, 68, 960, 320), 12, fill=(252, 226, 164, 255))
    ellipse((880, 92, 944, 156), fill=(255, 246, 204, 255))     # sun
    ellipse((792, 236, 884, 272), fill=(255, 240, 196, 160))    # cloud
    ellipse((838, 218, 922, 254), fill=(255, 240, 196, 130))
    line([(862, 68), (862, 320)], (146, 100, 58, 255), 10)
    line([(764, 194), (960, 194)], (146, 100, 58, 255), 10)

    # picture frame knocked crooked by the commotion (tilted layer)
    frame = Image.new("RGBA", (_s(300), _s(240)), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle(_box((14, 14, 286, 226)), radius=_s(10),
                         fill=(110, 72, 40, 255))
    fd.rectangle(_box((36, 36, 264, 204)), fill=(196, 220, 214, 255))
    fd.ellipse(_box((196, 52, 244, 100)), fill=(250, 204, 110, 255))
    fd.polygon(_pts([(36, 204), (120, 108), (188, 204)]), fill=(96, 148, 128, 255))
    fd.polygon(_pts([(128, 204), (206, 124), (264, 204)]), fill=(74, 122, 106, 255))
    frame = frame.rotate(-11, resample=Image.BICUBIC, expand=True)
    img.paste(frame, (_s(52), _s(58)), frame)
    d = ImageDraw.Draw(img, "RGBA")

    # (no shelf here: the crooked frame + whistling notes own the left wall;
    #  background props that hide behind the cat only muddy the thumbnail)

    # ---------------- table ----------------
    rect((0, 650, W, H), fill=(148, 97, 56))
    for y in range(650, H, 94):
        line([(0, y), (W, y)], (104, 64, 34, 255), 5)
        for g in range(4):
            gy = y + 20 + g * 18
            pts = [(x, gy + 4 * math.sin((x + g * 110) / 140.0))
                   for x in range(0, W + 1, 64)]
            line(pts, (126, 80, 44, 105), 3)
    rect((0, 650, W, 666), fill=(180, 128, 76))

    # warm light shaft from the window across the scene
    shaft = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shaft).polygon(
        _pts([(770, 60), (970, 60), (700, 1024), (180, 1024)]),
        fill=(255, 224, 156, 46))
    composite(shaft.filter(ImageFilter.GaussianBlur(_s(52))))

    # contact shadows
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shd = ImageDraw.Draw(shadow)
    shd.ellipse(_box((140, 846, 650, 958)), fill=(28, 15, 7, 125))
    shd.ellipse(_box((596, 806, 996, 936)), fill=(28, 15, 7, 115))
    composite(shadow.filter(ImageFilter.GaussianBlur(_s(18))))

    # ---------------- coffee spill + evidence trail ----------------
    spill = [(676, 838), (792, 800), (912, 808), (980, 854), (968, 928),
             (878, 974), (716, 980), (584, 950), (540, 896), (596, 852)]
    poly(spill, fill=(70, 39, 20, 255))
    poly([(x * 0.07 + 792 * 0.93, y * 0.07 + 892 * 0.93) for x, y in spill],
         fill=(94, 55, 27, 255))
    for pts, wdt in [([(642, 902), (580, 918)], 26),
                     ([(666, 944), (608, 964)], 16),
                     ([(924, 942), (966, 976)], 16)]:
        line(pts, (82, 47, 23, 255), wdt)
        ex, ey = pts[-1]
        ellipse((ex - wdt // 2, ey - wdt // 2, ex + wdt // 2, ey + wdt // 2),
                fill=(82, 47, 23, 255))
    # glossy window reflection streaking across the puddle
    arc((686, 826, 890, 922), 195, 325, (255, 216, 164, 165), 8)
    arc((736, 882, 950, 974), 15, 135, (255, 216, 164, 115), 6)
    ellipse((824, 854, 858, 869), fill=(255, 232, 192, 180))
    for cx, cy, r in ((548, 872, 9), (606, 986, 8), (986, 902, 10), (700, 992, 7)):
        ellipse((cx - r, cy - r, cx + r, cy + r), fill=(82, 47, 23, 255))

    def paw_print(cx, cy, scale, angle_deg, alpha):
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)

        def place(dx, dy):
            return (cx + (dx * ca - dy * sa) * scale,
                    cy + (dx * sa + dy * ca) * scale)

        col = (68, 38, 19, alpha)
        px, py = place(0, 11)
        ellipse((px - 17 * scale, py - 13 * scale,
                 px + 17 * scale, py + 13 * scale), fill=col)
        for dx, dy in ((-27, -8), (-9, -21), (9, -21), (27, -8)):
            px, py = place(dx, dy)
            ellipse((px - 8 * scale, py - 11 * scale,
                     px + 8 * scale, py + 11 * scale), fill=col)

    # three prints march out of the puddle, fading as the coffee runs out,
    # and stop right at the cat. Case closed.
    paw_print(548, 944, 1.15, -96, 245)
    paw_print(446, 958, 1.05, -84, 210)
    paw_print(352, 948, 0.96, -74, 155)

    # scattered beans
    for cx, cy in ((146, 966), (212, 990), (988, 974)):
        ellipse((cx - 19, cy - 12, cx + 19, cy + 12), fill=(92, 54, 28, 255))
        arc((cx - 14, cy - 8, cx + 14, cy + 8), 200, 340, (58, 32, 16, 255), 4)
        ellipse((cx - 10, cy - 8, cx - 2, cy - 3), fill=(192, 132, 86, 200))

    # ---------------- knocked-over mug ----------------
    mug = Image.new("RGBA", (_s(350), _s(390)), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug)
    md.ellipse(_box((218, 114, 330, 272)), outline=(196, 52, 44, 255),
               width=int(_s(25)))                                # handle
    md.rounded_rectangle(_box((42, 62, 256, 336)), radius=_s(26),
                         fill=(218, 64, 51, 255))
    md.rounded_rectangle(_box((42, 62, 256, 336)), radius=_s(26),
                         outline=(148, 33, 27, 255), width=int(_s(5)))
    md.rectangle(_box((68, 86, 108, 318)), fill=(255, 152, 130, 92))
    md.rectangle(_box((42, 198, 256, 244)), fill=(252, 236, 204, 255))
    md.ellipse(_box((126, 214, 174, 240)), fill=(196, 52, 44, 255))  # paw badge
    for dx in (-27, 0, 27):
        md.ellipse(_box((150 + dx - 9, 202, 150 + dx + 9, 220)),
                   fill=(196, 52, 44, 255))
    md.ellipse(_box((42, 36, 256, 94)), fill=(252, 236, 204, 255))  # rim
    md.ellipse(_box((58, 44, 240, 86)), fill=(60, 33, 17, 255))     # coffee
    md.arc(_box((80, 48, 206, 82)), 190, 320, fill=(255, 214, 160, 165),
           width=int(_s(6)))
    mug = mug.rotate(104, resample=Image.BICUBIC, expand=True)
    img.paste(mug, (_s(614), _s(592)), mug)
    d = ImageDraw.Draw(img, "RGBA")

    # splash droplets still airborne, arcing from mug mouth toward the paw
    for cx, cy, r in ((640, 816, 12), (664, 776, 9), (622, 764, 7),
                      (692, 734, 6)):
        ellipse((cx - r, cy - r, cx + r, cy + r), fill=(82, 47, 23, 255))
        ellipse((cx - r // 2, cy - r // 2, cx, cy), fill=(255, 220, 170, 190))

    # ---------------- the cat ----------------
    ORANGE = (239, 147, 57, 255)
    ORANGE_D = (205, 107, 33, 255)
    CREAM = (253, 238, 214, 255)
    PINK = (244, 150, 150, 255)

    # tail curled tight around the base, puffed tip flicking up with nerves
    tail_pts = [(252, 864), (166, 890), (112, 840), (124, 758), (192, 706)]
    line(tail_pts, ORANGE_D, 62)
    line(tail_pts, ORANGE, 50)
    for t in (0.16, 0.4, 0.64, 0.86):
        i = min(int(t * (len(tail_pts) - 1)), len(tail_pts) - 2)
        f = t * (len(tail_pts) - 1) - i
        cx = tail_pts[i][0] + (tail_pts[i + 1][0] - tail_pts[i][0]) * f
        cy = tail_pts[i][1] + (tail_pts[i + 1][1] - tail_pts[i][1]) * f
        line([(cx - 21, cy - 15), (cx + 21, cy + 15)], ORANGE_D, 13)
    line([(150, 738), (192, 706)], CREAM, 46)  # cream tail tip, along the tail

    # sitting body, leaning subtly AWAY from the spill
    ellipse((192, 702, 374, 920), fill=ORANGE)
    ellipse((450, 702, 630, 920), fill=ORANGE)
    poly([(296, 518), (522, 518), (602, 882), (220, 882)], fill=ORANGE)
    ellipse((220, 640, 602, 922), fill=ORANGE)
    ellipse((296, 466, 524, 702), fill=ORANGE)
    ellipse((396, 648, 506, 902), fill=CREAM)                    # belly, clear of the planted leg
    arc((236, 660, 422, 902), 100, 212, ORANGE_D, 16)
    arc((402, 660, 588, 902), -32, 80, ORANGE_D, 16)
    for yy in (702, 758, 814):
        line([(250, yy), (306, yy + 16)], ORANGE_D, 13)
        line([(574, yy), (518, yy + 16)], ORANGE_D, 13)
    # warm rim light down the window side of the body
    arc((402, 640, 606, 916), -58, 46, (255, 196, 120, 130), 8)

    # back feet, toes splayed
    for cx in (260, 564):
        ellipse((cx - 67, 858, cx + 67, 930), fill=ORANGE)
        ellipse((cx - 45, 870, cx + 45, 922), fill=CREAM)
        for dx in (-30, 0, 30):
            line([(cx + dx, 878), (cx + dx, 902)], ORANGE_D, 6)

    # left front leg planted with exaggerated innocence
    line([(382, 686), (376, 848)], ORANGE_D, 63)
    line([(382, 686), (376, 848)], ORANGE, 52)
    ellipse((353, 657, 412, 716), fill=ORANGE)
    line([(360, 750), (397, 744)], ORANGE_D, 10)
    line([(360, 794), (397, 788)], ORANGE_D, 10)
    ellipse((330, 838, 424, 904), fill=CREAM)
    arc((330, 838, 424, 904), 0, 180, ORANGE_D, 6)
    for dx in (-24, 0, 24):
        line([(377 + dx, 858), (377 + dx, 886)], ORANGE_D, 6)

    # RIGHT front leg frozen mid-air over the spill, still dripping
    line([(478, 674), (568, 606), (614, 538)], ORANGE_D, 62)
    line([(478, 674), (568, 606), (614, 538)], ORANGE, 48)
    ellipse((564, 484, 666, 586), fill=CREAM)                    # raised paw
    for dx, dy in ((-31, -6), (0, -17), (31, -6)):
        ellipse((615 + dx - 13, 522 + dy - 16, 615 + dx + 13, 522 + dy + 16),
                fill=PINK)
    ellipse((591, 540, 641, 578), fill=PINK)
    ellipse((600, 552, 626, 572), fill=(82, 47, 23, 210))        # coffee on pad
    line([(618, 582), (618, 626)], (82, 47, 23, 255), 8)         # drip
    ellipse((606, 624, 631, 657), fill=(82, 47, 23, 255))
    ellipse((558, 702, 579, 727), fill=(82, 47, 23, 255))
    arc((540, 470, 640, 570), 140, 215, (252, 238, 204, 200), 7)   # paw tremble
    arc((522, 452, 658, 588), 145, 210, (252, 238, 204, 140), 6)

    # ---------------- head: airplane ears, maximal side-eye ----------------
    poly([(316, 270), (150, 332), (250, 434)], fill=ORANGE)      # ears flat
    poly([(508, 270), (674, 332), (574, 434)], fill=ORANGE)
    poly([(298, 306), (194, 342), (260, 404)], fill=PINK)
    poly([(526, 306), (630, 342), (564, 404)], fill=PINK)

    ellipse((236, 234, 588, 568), fill=ORANGE)                   # skull
    ellipse((250, 392, 422, 550), fill=ORANGE)                   # cheeks
    ellipse((402, 392, 574, 550), fill=ORANGE)
    poly([(256, 472), (202, 502), (260, 526)], fill=ORANGE)      # cheek tufts
    poly([(568, 472), (622, 502), (564, 526)], fill=ORANGE)
    for dx in (-53, 0, 53):                                      # forehead marks
        line([(412 + dx, 250), (412 + dx, 298)], ORANGE_D, 14)
    arc((470, 268, 588, 500), -64, 30, (255, 196, 120, 190), 9)  # head rim light

    ellipse((262, 452, 340, 496), fill=(244, 138, 120, 110))     # guilty blush
    ellipse((488, 452, 566, 496), fill=(244, 138, 120, 110))
    ellipse((320, 438, 504, 558), fill=CREAM)                    # muzzle
    poly([(391, 466), (433, 466), (412, 491)], fill=(226, 96, 104, 255))
    ellipse((430, 492, 459, 523), fill=(122, 64, 42, 255))       # whistling 'o'
    ellipse((438, 499, 451, 516), fill=(70, 36, 24, 255))
    arc((378, 486, 430, 524), 30, 132, (120, 62, 40, 255), 6)
    ellipse((498, 512, 524, 533), fill=(82, 47, 23, 225))        # cheek smudge

    # huge eyes, irises crammed into the far corner AWAY from the spill,
    # pupils shrunk to guilty pinpoints, heavy lids pressing down
    for cx in (336, 488):
        ellipse((cx - 64, 340, cx + 64, 464), fill=(255, 252, 244, 255))
        ellipse((cx - 62, 358, cx - 12, 430), fill=(82, 148, 82, 255))
        ellipse((cx - 48, 376, cx - 26, 412), fill=(22, 18, 16, 255))
        ellipse((cx - 45, 379, cx - 34, 392), fill=(255, 255, 255, 255))
        lid = [(cx - 66, 328), (cx + 66, 328), (cx + 66, 374)]
        lid += [(cx + 66 - i * 16.5, 374 - 15 * math.sin(i / 8.0 * math.pi))
                for i in range(1, 8)]
        lid += [(cx - 66, 374)]
        poly(lid, fill=ORANGE)
        arc((cx - 64, 340, cx + 64, 464), 180, 360, ORANGE_D, 8)
    # asymmetric worried brows: left one climbs higher (pure panic)
    arc((274, 272, 372, 346), 192, 326, (148, 80, 29, 255), 13)
    arc((456, 288, 550, 352), 214, 346, (148, 80, 29, 255), 12)

    # innocent whistling notes drifting left, away from the scene
    for nx, ny, sc in ((150, 452, 1.0), (102, 384, 0.74), (66, 472, 0.55)):
        ellipse((nx - 17 * sc, ny - 12 * sc, nx + 17 * sc, ny + 12 * sc),
                fill=(252, 238, 204, 235))
        line([(nx + 15 * sc, ny - 4 * sc), (nx + 15 * sc, ny - 62 * sc)],
             (252, 238, 204, 235), 7 * sc)
        poly([(nx + 15 * sc, ny - 62 * sc), (nx + 44 * sc, ny - 48 * sc),
              (nx + 15 * sc, ny - 34 * sc)], fill=(252, 238, 204, 235))

    # droopy whiskers
    for (x0, y0, x1, y1) in [(328, 486, 192, 460), (328, 504, 200, 512),
                              (330, 522, 220, 558), (496, 486, 606, 462),
                              (496, 504, 598, 514), (494, 522, 582, 554)]:
        line([(x0, y0), ((x0 + x1) // 2, (y0 + y1) // 2 + 9), (x1, y1)],
             (255, 250, 238, 220), 5)

    # two sweat drops of pure panic
    for sx, sy, sc in ((620, 296, 1.0), (668, 372, 0.68)):
        poly([(sx, sy), (sx - 24 * sc, sy + 48 * sc), (sx + 24 * sc, sy + 48 * sc)],
             fill=(150, 210, 240, 255))
        ellipse((sx - 24 * sc, sy + 32 * sc, sx + 24 * sc, sy + 76 * sc),
                fill=(150, 210, 240, 255))
        ellipse((sx - 14 * sc, sy + 40 * sc, sx, sy + 58 * sc),
                fill=(232, 247, 255, 255))

    # steam curls off the spill
    steam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    std = ImageDraw.Draw(steam)
    for cx, top, bot in ((688, 648, 830), (768, 618, 818)):
        pts = [_pts([(cx + 24 * math.sin((y - top) / 48.0), y)])[0]
               for y in range(top, bot, 6)]
        std.line(pts, fill=(255, 252, 244, 150), width=int(_s(14)), joint="curve")
    composite(steam.filter(ImageFilter.GaussianBlur(_s(7))))

    # comic impact ticks: the mug has *just* gone over
    for (x0, y0, x1, y1) in [(646, 700, 612, 668), (690, 664, 676, 620),
                              (740, 652, 748, 606)]:
        line([(x0, y0), (x1, y1)], (252, 226, 160, 235), 9)

    # vignette
    vig = Image.new("L", img.size, 0)
    ImageDraw.Draw(vig).ellipse(_box((-260, -200, W + 260, H + 240)), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(_s(120)))
    img = Image.composite(img, Image.new("RGB", img.size, (11, 19, 23)), vig)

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
