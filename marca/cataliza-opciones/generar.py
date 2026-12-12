"""Cataliza Lab: 3 logo options, palette sheet and mascot (Kata). PIL renders + simple SVGs."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)
FONTS = "/home/claude/fonts"
SS = 4

CREMA = "#FBF6EC"
ARENA = "#EFE3CC"
CARBON = "#1D2130"
CHISPA = "#FF5A2C"
MENTA = "#1FB58F"
GRIS = "#6B6F7B"

def hexrgb(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def brico(size, wght=800, wdth=100, opsz=96):
    f = ImageFont.truetype(f"{FONTS}/BricolageGrotesque.ttf", size)
    f.set_variation_by_axes([opsz, wght, wdth]); return f

def fraun(size, wght=600, soft=100, wonk=0, opsz=72):
    f = ImageFont.truetype(f"{FONTS}/Fraunces.ttf", size)
    f.set_variation_by_axes([opsz, wght, soft, wonk]); return f

def inter(size, weight="Medium"):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf", size)

# ---------- icons, drawn on a 512 grid, scaled by s ----------
def arc_stroke(d, cx, cy, r, w, a0, a1, color, s):
    """thick arc with round caps (angles in degrees, PIL convention: 0 = east, clockwise)."""
    R = r + w / 2
    bb = [(cx - R) * s, (cy - R) * s, (cx + R) * s, (cy + R) * s]
    d.arc(bb, a0, a1, fill=color, width=int(w * s))
    for a in (a0, a1):
        x = cx + r * math.cos(math.radians(a)); y = cy + r * math.sin(math.radians(a))
        d.ellipse([(x - w / 2) * s, (y - w / 2) * s, (x + w / 2) * s, (y + w / 2) * s], fill=color)

def icon_chispa(d, s, ink=CARBON, accent=CHISPA, ox=0, oy=0):
    # open C with a spark dot sitting in its mouth
    cx, cy, r, w = 236 + ox, 256 + oy, 150, 78
    arc_stroke(d, cx, cy, r, w, 42, 318, ink, s)
    sx, sy, sr = cx + 150, cy - 2, 44
    d.ellipse([(sx - sr) * s, (sy - sr) * s, (sx + sr) * s, (sy + sr) * s], fill=accent)

def icon_reaccion(img, s, ink=CARBON, a=MENTA, accent=CHISPA, ox=0, oy=0):
    # two drops of matter meeting; the overlap (the reaction) is the spark colour
    W = img.size[0]
    r = 128
    c1 = (190 + ox, 256 + oy); c2 = (322 + ox, 256 + oy)
    m1 = Image.new("L", img.size, 0); ImageDraw.Draw(m1).ellipse([(c1[0]-r)*s, (c1[1]-r)*s, (c1[0]+r)*s, (c1[1]+r)*s], fill=255)
    m2 = Image.new("L", img.size, 0); ImageDraw.Draw(m2).ellipse([(c2[0]-r)*s, (c2[1]-r)*s, (c2[0]+r)*s, (c2[1]+r)*s], fill=255)
    from PIL import ImageChops
    both = ImageChops.multiply(m1, m2)
    img.paste(Image.new("RGBA", img.size, hexrgb(a)), (0, 0), m1)
    img.paste(Image.new("RGBA", img.size, hexrgb(ink)), (0, 0), m2)
    img.paste(Image.new("RGBA", img.size, hexrgb(accent)), (0, 0), both)

def icon_tubo(d, s, ink=CARBON, accent=CHISPA, ox=0, oy=0):
    # lowercase "c" + an "l" that is a test tube with spark-coloured liquid
    cx, cy, r, w = 200 + ox, 300 + oy, 112, 62
    arc_stroke(d, cx, cy, r, w, 40, 320, ink, s)
    # tube
    tx, top, bot, tw = 372 + ox, 96 + oy, 412 + oy, 74
    lw = 22
    # liquid first
    liq = 250 + oy
    d.rounded_rectangle([(tx - tw/2 + lw/2) * s, liq * s, (tx + tw/2 - lw/2) * s, (bot - lw/2) * s], radius=int((tw/2 - lw/2) * s), fill=accent)
    d.rectangle([(tx - tw/2 + lw/2) * s, liq * s, (tx + tw/2 - lw/2) * s, (liq + 30) * s], fill=accent)
    # glass outline: two sides + round bottom
    d.rounded_rectangle([(tx - tw/2) * s, top * s, (tx + tw/2) * s, bot * s], radius=int(tw/2 * s), outline=ink, width=int(lw * s))
    # open the top: cover the top edge with background later by lip
    d.rectangle([(tx - tw/2 + lw) * s, (top - 2) * s, (tx + tw/2 - lw) * s, (top + lw + 2) * s], fill=(0, 0, 0, 0))
    # lip
    d.rounded_rectangle([(tx - tw/2 - 16) * s, (top - 8) * s, (tx + tw/2 + 16) * s, (top + 16) * s], radius=int(12 * s), fill=ink)
    # one bubble
    d.ellipse([(tx - 8) * s, 300 * s + oy * s, (tx + 10) * s, 318 * s + oy * s], fill=CREMA)

def render_icon(kind, size=512, bg=None, ink=CARBON):
    s = SS * size / 512
    img = Image.new("RGBA", (int(512 * s), int(512 * s)), hexrgb(bg) if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "chispa": icon_chispa(d, s, ink=ink)
    elif kind == "reaccion": icon_reaccion(img, s, ink=ink)
    elif kind == "tubo":
        # tube needs a transparent "cut" -> draw on its own layer
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); icon_tubo(ImageDraw.Draw(layer), s, ink=ink)
        img.alpha_composite(layer)
    return img.resize((size, size), Image.LANCZOS)

# ---------- lockups ----------
OPTS = {
    "chispa": dict(title="1 · Chispa", why="Una C abierta y la chispa que arranca la reacción. Simple, se lee chico."),
    "reaccion": dict(title="2 · Reacción", why="Dos cosas se juntan y en medio nace algo nuevo: tu negocio + tecnología."),
    "tubo": dict(title="3 · Tubo", why="Las iniciales c + l, donde la l es un tubo de ensayo. Lo más 'lab'."),
}

def wordmark_width(kind, h):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    if kind == "chispa":
        return d.textlength("cataliza", font=brico(int(h*1.55), 800, 92)) + h*0.22 + d.textlength("lab", font=brico(int(h*1.55), 400, 92))
    if kind == "reaccion":
        return d.textlength("Cataliza", font=fraun(int(h*1.5), 620, 100, opsz=96)) + h*0.3 + d.textlength("L A B", font=inter(int(h*0.42), "SemiBold"))
    return d.textlength("cataliza lab", font=brico(int(h*1.5), 600, 80))

def wordmark(d, kind, x, y, h, ink, accent):
    """draws wordmark with left at x, vertical centre y, cap-ish height h (px, final scale)."""
    if kind == "chispa":
        f = brico(int(h * 1.55), wght=800, wdth=92)
        d.text((x, y), "cataliza", font=f, fill=ink, anchor="lm")
        w = d.textlength("cataliza", font=f)
        f2 = brico(int(h * 1.55), wght=400, wdth=92)
        d.text((x + w + h * 0.22, y), "lab", font=f2, fill=accent, anchor="lm")
    elif kind == "reaccion":
        f = fraun(int(h * 1.5), wght=620, soft=100, opsz=96)
        d.text((x, y - h * 0.08), "Cataliza", font=f, fill=ink, anchor="lm")
        w = d.textlength("Cataliza", font=f)
        f2 = inter(int(h * 0.42), "SemiBold")
        lab = "L A B"
        d.text((x + w + h * 0.3, y + h * 0.18), lab, font=f2, fill=accent, anchor="lm")
    else:
        f = brico(int(h * 1.5), wght=600, wdth=80)
        d.text((x, y), "cataliza lab", font=f, fill=ink, anchor="lm")

def lockup(kind, bg, ink, accent, W=1400, H=460):
    img = Image.new("RGBA", (W, H), hexrgb(bg))
    isz = int(H * 0.62)
    ic = render_icon(kind, isz, ink=ink)
    pad = int(H * 0.16)
    img.alpha_composite(ic, (pad, (H - isz) // 2))
    d = ImageDraw.Draw(img)
    x0 = pad + isz + int(H * 0.05)
    h = H * 0.2
    while x0 + wordmark_width(kind, h) > W - pad and h > 10:
        h *= 0.96
    wordmark(d, kind, x0, H // 2 + 4, h, ink, accent)
    return img

def sheet():
    W, H = 2400, 1880
    img = Image.new("RGBA", (W, H), hexrgb(CREMA))
    d = ImageDraw.Draw(img)
    d.text((90, 80), "Cataliza Lab · 3 opciones de logo", font=brico(64, 800, 95), fill=hexrgb(CARBON))
    d.text((90, 160), "Cada opción en fondo claro, en fondo oscuro y como ícono de app.", font=inter(32), fill=hexrgb(GRIS))
    y = 250
    for kind, o in OPTS.items():
        d.text((90, y), o["title"], font=brico(46, 700, 95), fill=hexrgb(CARBON))
        d.text((90, y + 62), o["why"], font=inter(30), fill=hexrgb(GRIS))
        y2 = y + 120
        light = lockup(kind, "#FFFFFF", CARBON, CHISPA, 1000, 330)
        dark = lockup(kind, CARBON, CREMA, CHISPA, 1000, 330)
        for im, x in ((light, 90), (dark, 1110)):
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, *im.size], 28, fill=255)
            img.paste(im, (x, y2), m)
        # app icon
        app = Image.new("RGBA", (200, 200), hexrgb(CHISPA if kind != "chispa" else CARBON))
        a = render_icon(kind, 170, ink=CREMA if kind != "reaccion" else CARBON)
        if kind == "reaccion":
            app = Image.new("RGBA", (200, 200), hexrgb("#FFFFFF")); a = render_icon(kind, 170)
        app.alpha_composite(a, (15, 15))
        m = Image.new("L", (200, 200), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 200, 200], 46, fill=255)
        img.paste(app, (2130, y2 + 65), m)
        y = y2 + 330 + 90
    return img

# ---------- palette ----------
PAL = [
    (CREMA, "Crema", "Fondo", "Cálido, como papel. Se aleja del fondo negro con morado que usan casi todas las páginas hechas con IA."),
    (CARBON, "Carbón", "Textos y logo", "Casi negro con un toque azul: serio y fácil de leer, sin verse frío."),
    (CHISPA, "Chispa", "Botones y acentos", "El color del catalizador: energía y acción. Solo para lo que quieres que toquen."),
    (MENTA, "Menta", "Resultados, 'listo'", "Dice 'ya quedó, funciona'. Para checks, ahorros y datos buenos."),
    (ARENA, "Arena", "Tarjetas y secciones", "Separa bloques sin meter líneas ni sombras."),
]

def palette():
    W, H = 2400, 1250
    img = Image.new("RGBA", (W, H), hexrgb(CREMA))
    d = ImageDraw.Draw(img)
    d.text((90, 80), "Paleta de Cataliza Lab", font=brico(64, 800, 95), fill=hexrgb(CARBON))
    d.text((90, 160), "Regla simple: 70% crema, 20% carbón, 10% chispa. Menta y arena solo de apoyo.", font=inter(32), fill=hexrgb(GRIS))
    x = 90; w = 420; gap = 23
    for hx, name, use, why in PAL:
        d.rounded_rectangle([x, 250, x + w, 650], 36, fill=hexrgb(hx), outline=hexrgb("#E2D6C0") if hx in (CREMA, ARENA) else None, width=3)
        tc = CREMA if hx in (CARBON, CHISPA, MENTA) else CARBON
        d.text((x + 32, 590), hx, font=inter(32, "SemiBold"), fill=hexrgb(tc), anchor="ls")
        d.text((x, 700), name, font=brico(48, 700, 95), fill=hexrgb(CARBON))
        d.text((x, 765), use, font=inter(28, "SemiBold"), fill=hexrgb(CHISPA if hx != CHISPA else CARBON))
        # wrap why
        words = why.split(); line = ""; yy = 820
        for wd in words:
            t = (line + " " + wd).strip()
            if d.textlength(t, font=inter(27)) > w:
                d.text((x, yy), line, font=inter(27), fill=hexrgb(GRIS)); yy += 40; line = wd
            else: line = t
        d.text((x, yy), line, font=inter(27), fill=hexrgb(GRIS))
        x += w + gap
    # sample button row
    y = 1080
    d.rounded_rectangle([90, y, 520, y + 100], 50, fill=hexrgb(CHISPA))
    d.text((305, y + 50), "Quiero automatizar", font=inter(32, "SemiBold"), fill=hexrgb("#FFFFFF"), anchor="mm")
    d.rounded_rectangle([560, y, 920, y + 100], 50, outline=hexrgb(CARBON), width=4)
    d.text((740, y + 50), "Ver ejemplos", font=inter(32, "SemiBold"), fill=hexrgb(CARBON), anchor="mm")
    d.rounded_rectangle([960, y + 14, 1340, y + 86], 36, fill=hexrgb("#DDF4EC"))
    d.text((1150, y + 50), "✓ 12 horas ahorradas", font=inter(28, "SemiBold"), fill=hexrgb("#127A60"), anchor="mm")
    return img

# ---------- mascot: Kata, a little flask robot ----------
def kata(size=900, pose="hola", bg=None, line=CARBON):
    s = SS * size / 900
    img = Image.new("RGBA", (int(900 * s), int(900 * s)), hexrgb(bg) if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    S = lambda *v: [x * s for x in v]
    lw = 16
    ink = hexrgb(line)
    # shadow
    d.ellipse(S(300, 800, 600, 840), fill=hexrgb("#000000", 28))
    # feet
    for fx in (365, 535):
        d.rounded_rectangle(S(fx - 50, 735, fx + 50, 805), radius=int(30 * s), fill=ink)
    # arms (behind body)
    if pose == "hola":
        # right arm up, waving
        d.line(S(640, 520, 760, 360), fill=ink, width=int(34 * s))
        d.ellipse(S(728, 318, 800, 390), fill=hexrgb(CREMA), outline=ink, width=int(lw * s))
        d.line(S(260, 540, 175, 640), fill=ink, width=int(34 * s))
        d.ellipse(S(140, 610, 212, 682), fill=hexrgb(CREMA), outline=ink, width=int(lw * s))
    else:
        for (x0, y0, x1, y1, hx, hy) in ((260, 540, 175, 640, 176, 646), (640, 540, 725, 640, 724, 646)):
            d.line(S(x0, y0, x1, y1), fill=ink, width=int(34 * s))
            d.ellipse(S(hx - 36, hy - 36, hx + 36, hy + 36), fill=hexrgb(CREMA), outline=ink, width=int(lw * s))
    # flask neck
    d.rounded_rectangle(S(395, 170, 505, 330), radius=int(20 * s), fill=hexrgb(CREMA), outline=ink, width=int(lw * s))
    d.rounded_rectangle(S(372, 150, 528, 200), radius=int(22 * s), fill=ink)
    # bulb body
    d.ellipse(S(220, 290, 680, 770), fill=hexrgb(CREMA), outline=ink, width=int(lw * s))
    # liquid: lower part of bulb in Chispa (mask with inner ellipse)
    inner = Image.new("L", img.size, 0); ImageDraw.Draw(inner).ellipse(S(236, 306, 664, 754), fill=255)
    cut = Image.new("L", img.size, 0); ImageDraw.Draw(cut).rectangle(S(0, 600, 900, 900), fill=255)
    from PIL import ImageChops
    liq = ImageChops.multiply(inner, cut)
    img.paste(Image.new("RGBA", img.size, hexrgb(CHISPA)), (0, 0), liq)
    d = ImageDraw.Draw(img)
    # wavy liquid line
    pts = []
    for i in range(0, 61):
        x = 236 + i * (428 / 60); y = 600 + 10 * math.sin(i / 60 * math.pi * 4)
        pts.append((x * s, y * s))
    d.line(pts, fill=ink, width=int(10 * s))
    # re-draw outline over liquid
    d.ellipse(S(220, 290, 680, 770), outline=ink, width=int(lw * s))
    # face visor
    d.rounded_rectangle(S(305, 385, 595, 545), radius=int(70 * s), fill=hexrgb(CARBON))
    # eyes
    if pose == "feliz":
        for ex in (395, 505):
            d.arc(S(ex - 32, 440, ex + 32, 500), 200, 340, fill=hexrgb(MENTA), width=int(14 * s))
    else:
        for ex in (395, 505):
            d.rounded_rectangle(S(ex - 20, 430, ex + 20, 492), radius=int(20 * s), fill=hexrgb(MENTA))
            d.ellipse(S(ex - 4, 440, ex + 10, 454), fill=hexrgb("#E9FFF8"))
    # smile
    d.arc(S(420, 470, 480, 525), 20, 160, fill=hexrgb(MENTA), width=int(9 * s))
    # cheek dots
    d.ellipse(S(330, 505, 350, 525), fill=hexrgb(CHISPA, 200)); d.ellipse(S(550, 505, 570, 525), fill=hexrgb(CHISPA, 200))
    # bubbles in liquid
    for bx, by, br in ((330, 680, 14), (560, 650, 10), (470, 705, 8)):
        d.ellipse(S(bx - br, by - br, bx + br, by + br), fill=hexrgb(CREMA))
    # spark above neck: a bubble + small rays
    d.ellipse(S(420, 62, 480, 122), fill=hexrgb(CHISPA))
    for ang in (-150, -90, -30):
        a = math.radians(ang); r0, r1 = 46, 74
        d.line(S(450 + r0 * math.cos(a), 92 + r0 * math.sin(a), 450 + r1 * math.cos(a), 92 + r1 * math.sin(a)), fill=hexrgb(CHISPA), width=int(12 * s))
    return img.resize((size, size), Image.LANCZOS)

def mascot_sheet():
    W, H = 2400, 1300
    img = Image.new("RGBA", (W, H), hexrgb(CREMA))
    d = ImageDraw.Draw(img)
    d.text((90, 80), "Kata, la mascota de Cataliza Lab", font=brico(64, 800, 95), fill=hexrgb(CARBON))
    d.text((90, 160), "Un robotito con forma de matraz. La chispa de arriba es la idea; el líquido naranja, la energía que pone a trabajar.", font=inter(32), fill=hexrgb(GRIS))
    d.rounded_rectangle([90, 250, 1130, 1210], 40, fill=hexrgb(ARENA))
    img.alpha_composite(kata(900, "hola"), (160, 280))
    d.rounded_rectangle([1190, 250, 1760, 720], 40, fill=hexrgb("#FFFFFF"))
    img.alpha_composite(kata(400, "feliz"), (1275, 262))
    d.text((1475, 700), "Feliz: 'ya quedó'", font=inter(28, "SemiBold"), fill=hexrgb(GRIS), anchor="ms")
    d.rounded_rectangle([1800, 250, 2310, 720], 40, fill=hexrgb(CARBON))
    img.alpha_composite(kata(400, "normal", line="#E9E1D2"), (1855, 262))
    d.text((2055, 700), "En fondo oscuro", font=inter(28, "SemiBold"), fill=hexrgb(CREMA), anchor="ms")
    tips = [
        "• Sale en el sitio, en WhatsApp como sticker y en las propuestas.",
        "• Se puede volver peluche o botarga para eventos del estadio.",
        "• Diseño propio: no copia a ningún personaje existente.",
    ]
    yy = 800
    for t in tips:
        d.text((1190, yy), t, font=inter(32), fill=hexrgb(CARBON)); yy += 70
    return img

if __name__ == "__main__":
    sheet().convert("RGB").save(f"{OUT}/logos-cataliza.png")
    palette().convert("RGB").save(f"{OUT}/paleta-cataliza.png")
    mascot_sheet().convert("RGB").save(f"{OUT}/kata-mascota.png")
    for k in OPTS:
        render_icon(k, 512).save(f"{OUT}/icono-{k}.png")
        lockup(k, CREMA, CARBON, CHISPA).convert("RGB").save(f"{OUT}/logo-{k}-claro.png")
        lockup(k, CARBON, CREMA, CHISPA).convert("RGB").save(f"{OUT}/logo-{k}-oscuro.png")
    kata(900, "hola").save(f"{OUT}/kata.png")
    print("ok")
