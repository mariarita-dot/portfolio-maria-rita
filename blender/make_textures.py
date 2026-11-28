"""
Gera as texturas originais usadas no quarto (pôsteres, cobertor, papel de parede estilo XP).
Tudo é desenhado por código, sem arte de terceiros. Troque qualquer PNG em ./textures
por uma imagem sua (mesmo nome) e rode build_room.py de novo.

Uso:  python make_textures.py
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT, exist_ok=True)
FONT_B = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def save(img, name):
    img.save(os.path.join(OUT, name))
    print("ok", name)


def vgrad(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def centered(d, w, y, text, f, fill):
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, y), text, font=f, fill=fill)


# 1. Synthwave "NEON CITY"
def poster_synthwave():
    w, h = 600, 840
    img = vgrad(w, h, (20, 4, 40), (120, 20, 90))
    d = ImageDraw.Draw(img)
    cx, cy, r = w // 2, 430, 190
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        half = int(math.sqrt(max(0, r * r - (cy - y) ** 2)))
        if int((y - (cy - r)) / 14) % 2 == 1 and t > 0.45:
            continue
        col = (255, int(220 - 160 * t), int(80 + 60 * t))
        d.line([(cx - half, y), (cx + half, y)], fill=col)
    random.seed(4)
    x = 0
    while x < w:
        bw = random.randint(30, 70); bh = random.randint(60, 220)
        d.rectangle([x, cy - bh, x + bw, cy], fill=(12, 2, 24))
        for wy in range(cy - bh + 10, cy - 8, 18):
            for wx in range(x + 6, x + bw - 8, 14):
                if random.random() < 0.35:
                    d.rectangle([wx, wy, wx + 5, wy + 8], fill=(255, 90, 200))
        x += bw + random.randint(2, 10)
    d.rectangle([0, cy, w, h], fill=(18, 0, 34))
    for i in range(1, 16):
        y = cy + int((i / 15) ** 2 * (h - cy))
        d.line([(0, y), (w, y)], fill=(0, 255, 210), width=2)
    for i in range(-12, 13):
        d.line([(cx + i * 18, cy), (cx + i * 110, h)], fill=(0, 255, 210), width=2)
    centered(d, w, 50, "NEON", font(FONT_B, 110), (0, 255, 220))
    centered(d, w, 160, "CITY", font(FONT_B, 110), (255, 60, 200))
    img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(6)), 0.25)
    save(img, "poster_synthwave.png")


# 2. Pixel hero (sprite simétrico aleatório)
def poster_pixel():
    w, h = 600, 840
    img = Image.new("RGB", (w, h), (200, 20, 40))
    d = ImageDraw.Draw(img)
    random.seed(11)
    n, cell = 10, 42
    ox, oy = (w - n * cell) // 2, 150
    palette = [(255, 230, 230), (30, 10, 20), (255, 200, 60)]
    for yy in range(12):
        for xx in range(n // 2):
            if random.random() < 0.55 or (xx == n // 2 - 1 and yy < 10):
                c = random.choice(palette)
                for X in (xx, n - 1 - xx):
                    d.rectangle([ox + X * cell, oy + yy * cell, ox + X * cell + cell - 2, oy + yy * cell + cell - 2], fill=c)
    centered(d, w, 40, "PIXEL HERO", font(FONT_B, 70), (255, 240, 240))
    centered(d, w, 700, "PRESS START", font(FONT_M, 44), (255, 220, 80))
    save(img, "poster_pixel.png")


# 3. Órbitas "STAY CURIOUS"
def poster_orbit():
    w, h = 600, 840
    img = Image.new("RGB", (w, h), (12, 12, 18))
    d = ImageDraw.Draw(img)
    cx, cy = w // 2, 380
    for i, r in enumerate((60, 120, 180, 240)):
        d.ellipse([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], outline=(140, 80, 255), width=3)
        a = i * 1.7
        px, py = cx + r * math.cos(a), cy + r * 0.45 * math.sin(a)
        d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(0, 230, 160))
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(255, 255, 255))
    centered(d, w, 620, "STAY", font(FONT_B, 80), (255, 255, 255))
    centered(d, w, 710, "CURIOUS", font(FONT_B, 80), (140, 80, 255))
    save(img, "poster_orbit.png")


# 4. Montanhas e lua
def poster_moon():
    w, h = 840, 600
    img = vgrad(w, h, (10, 0, 0), (70, 0, 10))
    d = ImageDraw.Draw(img)
    d.ellipse([480, 70, 700, 290], fill=(220, 30, 40))
    random.seed(7)
    for layer, col in enumerate([(50, 0, 10), (30, 0, 6), (12, 0, 2)]):
        pts = [(0, h)]
        x = 0
        while x <= w:
            pts.append((x, 260 + layer * 90 + random.randint(-60, 60)))
            x += random.randint(40, 90)
        pts += [(w, h)]
        d.polygon(pts, fill=col)
    d.text((40, 40), "NIGHT RUN", font=font(FONT_B, 64), fill=(255, 220, 220))
    save(img, "poster_moon.png")


# 5. Código
def poster_code():
    w, h = 600, 840
    img = Image.new("RGB", (w, h), (8, 10, 14))
    d = ImageDraw.Draw(img)
    f = font(FONT_M, 26)
    lines = ["const dev = {", "  coffee: Infinity,", "  bugs: 0, // talvez", "  build() {", "    return ideas", "      .map(create)", "  }", "};", "", "while (alive) {", "  learn();", "  ship();", "}"]
    for i, l in enumerate(lines):
        d.text((40, 60 + i * 40), l, font=f, fill=(0, 255, 150) if i % 3 else (190, 120, 255))
    centered(d, w, 640, "CODE //", font(FONT_B, 80), (255, 255, 255))
    centered(d, w, 730, "CREATE", font(FONT_B, 80), (0, 255, 150))
    save(img, "poster_code.png")


# 6. Fotos pequenas (polaroids genéricas)
def photos():
    random.seed(3)
    for k in range(4):
        w, h = 300, 360
        img = Image.new("RGB", (w, h), (235, 235, 235))
        d = ImageDraw.Draw(img)
        top = tuple(random.randint(20, 120) for _ in range(3))
        bot = tuple(random.randint(80, 255) for _ in range(3))
        inner = vgrad(260, 260, top, bot)
        di = ImageDraw.Draw(inner)
        for _ in range(5):
            x, y, r = random.randint(0, 260), random.randint(0, 260), random.randint(10, 60)
            di.ellipse([x - r, y - r, x + r, y + r], fill=tuple(random.randint(0, 255) for _ in range(3)))
        img.paste(inner, (20, 20))
        save(img, f"photo_{k}.png")


# 7. Estampa do cobertor (manchas)
def blanket():
    w = h = 512
    img = Image.new("RGB", (w, h), (245, 245, 245))
    d = ImageDraw.Draw(img)
    random.seed(5)
    for _ in range(40):
        x, y = random.randint(0, w), random.randint(0, h)
        pts = []
        r0 = random.randint(12, 34)
        for a in range(0, 360, 30):
            r = r0 * random.uniform(0.6, 1.3)
            pts.append((x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))))
        d.polygon(pts, fill=(25, 25, 30))
    save(img, "blanket.png")


# 8. Papel de parede estilo XP (original: colina verde + céu azul + nuvens)
def wallpaper():
    w, h = 1600, 1000
    img = vgrad(w, h, (40, 110, 220), (150, 205, 255))
    clouds = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(clouds)
    random.seed(21)
    for _ in range(14):
        cx, cy = random.randint(0, w), random.randint(40, 450)
        for _ in range(9):
            rx, ry = random.randint(60, 160), random.randint(25, 60)
            ox, oy = random.randint(-150, 150), random.randint(-30, 30)
            dc.ellipse([cx + ox - rx, cy + oy - ry, cx + ox + rx, cy + oy + ry], fill=(255, 255, 255, 120))
    clouds = clouds.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img.convert("RGBA"), clouds)
    hill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hill)
    pts = [(0, h)]
    for x in range(0, w + 1, 10):
        y = 640 - 140 * math.sin(math.pi * x / w * 0.9 + 0.25) + 30 * math.sin(x / 210)
        pts.append((x, y))
    pts.append((w, h))
    dh.polygon(pts, fill=(60, 150, 40, 255))
    back = [(0, h)] + [(x, 700 - 60 * math.sin(x / 300 + 2)) for x in range(0, w + 1, 10)] + [(w, h)]
    hill2 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(hill2).polygon(back, fill=(40, 120, 30, 255))
    img = Image.alpha_composite(img, hill2)
    shade = vgrad(w, h, (150, 215, 90), (30, 105, 20)).convert("RGBA")
    shade.putalpha(hill.split()[3])
    img = Image.alpha_composite(img, shade)
    img = img.filter(ImageFilter.GaussianBlur(1.2)).convert("RGB")
    save(img, "wallpaper_xp.png")


if __name__ == "__main__":
    poster_synthwave(); poster_pixel(); poster_orbit(); poster_moon(); poster_code(); photos(); blanket(); wallpaper()


# ===================================================================== v2: anime / gatos / livros
FONT_JP = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"


def chibi(d, cx, cy, s, hair, eye, skin=(255, 228, 210), spiky=True):
    """Rosto chibi original: cabeça, cabelo, olhos grandes."""
    # cabelo de trás
    d.ellipse([cx - 1.15 * s, cy - 1.2 * s, cx + 1.15 * s, cy + 0.9 * s], fill=hair)
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=skin)
    # franja
    pts = [(cx - 1.1 * s, cy - 0.2 * s)]
    n = 7
    for i in range(n + 1):
        x = cx - 1.1 * s + i * 2.2 * s / n
        y = cy - 1.25 * s if i % 2 == 0 else cy - (0.3 if spiky else 0.5) * s
        pts.append((x, y))
    pts += [(cx + 1.1 * s, cy - 0.2 * s), (cx + 1.15 * s, cy - 1.3 * s), (cx - 1.15 * s, cy - 1.3 * s)]
    d.polygon(pts, fill=hair)
    if spiky:
        for k in range(-2, 3):
            d.polygon([(cx + k * 0.4 * s - 0.25 * s, cy - 1.1 * s), (cx + k * 0.55 * s, cy - 1.75 * s), (cx + k * 0.4 * s + 0.25 * s, cy - 1.1 * s)], fill=hair)
    for sx in (-1, 1):
        ex, ey0, ey1 = cx + sx * 0.42 * s, cy + 0.02 * s, cy + 0.62 * s
        d.ellipse([ex - 0.25 * s, ey0, ex + 0.25 * s, ey1], fill=(255, 255, 255))
        d.ellipse([ex - 0.21 * s, ey0 + 0.08 * s, ex + 0.21 * s, ey1], fill=eye)
        d.ellipse([ex - 0.11 * s, ey0 + 0.22 * s, ex + 0.11 * s, ey1 - 0.06 * s], fill=(20, 20, 30))
        d.ellipse([ex - 0.15 * s, ey0 + 0.12 * s, ex - 0.02 * s, ey0 + 0.27 * s], fill=(255, 255, 255))
        d.ellipse([ex + 0.04 * s, ey1 - 0.2 * s, ex + 0.11 * s, ey1 - 0.12 * s], fill=(255, 255, 255))
        d.arc([ex - 0.27 * s, ey0 - 0.02 * s, ex + 0.27 * s, ey1], 195, 345, fill=(30, 20, 30), width=max(3, int(s * 0.07)))
        d.ellipse([ex - 0.2 * s + sx * 0.14 * s, cy + 0.66 * s, ex + 0.08 * s + sx * 0.14 * s, cy + 0.76 * s], fill=(255, 170, 180))
    d.arc([cx - 0.1 * s, cy + 0.68 * s, cx + 0.1 * s, cy + 0.84 * s], 20, 160, fill=(120, 40, 50), width=max(2, int(s * 0.05)))


def speed_lines(d, w, h, cx, cy, col, n=90):
    random.seed(9)
    for i in range(n):
        a = i / n * math.tau + random.uniform(-0.02, 0.02)
        r0 = random.uniform(0.35, 0.55) * min(w, h)
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * w, cy + math.sin(a) * w)], fill=col, width=random.randint(1, 4))


def poster_anime_group():
    w, h = 600, 840
    img = Image.new("RGB", (w, h), (240, 236, 230))
    d = ImageDraw.Draw(img)
    speed_lines(d, w, h, w / 2, 400, (200, 40, 60))
    chibi(d, 170, 470, 95, (40, 40, 60), (90, 140, 255))
    chibi(d, 430, 470, 95, (230, 230, 240), (80, 200, 255))
    chibi(d, 300, 330, 115, (220, 80, 110), (200, 60, 90), spiky=False)
    d.rectangle([0, 0, w, 120], fill=(20, 15, 25))
    centered(d, w, 18, "放課後コード", font(FONT_JP, 78), (255, 255, 255))
    d.rectangle([0, h - 110, w, h], fill=(200, 30, 50))
    centered(d, w, h - 95, "AFTER-SCHOOL CODE", font(FONT_B, 46), (255, 255, 255))
    save(img, "poster_anime_group.png")


def poster_samurai():
    w, h = 600, 840
    img = vgrad(w, h, (240, 230, 215), (220, 200, 180))
    d = ImageDraw.Draw(img)
    d.ellipse([110, 140, 490, 520], fill=(200, 30, 40))
    # silhueta: espadachim original
    k = (20, 15, 20)
    d.polygon([(260, 700), (300, 430), (340, 700)], fill=k)          # capa
    d.ellipse([272, 360, 328, 420], fill=k)                           # cabeça
    d.polygon([(268, 372), (230, 330), (290, 360)], fill=k)          # cabelo ao vento
    d.polygon([(250, 450), (350, 450), (390, 720), (210, 720)], fill=k)
    d.line([(330, 470), (470, 250)], fill=k, width=8)                 # espada
    d.line([(320, 485), (345, 455)], fill=k, width=14)
    centered(d, w, 40, "侍", font(FONT_JP, 90), (20, 15, 20))
    centered(d, w, 740, "LAST BLADE OF DUSK", font(FONT_B, 36), (20, 15, 20))
    save(img, "poster_samurai.png")


def poster_neko():
    w, h = 600, 840
    img = vgrad(w, h, (25, 25, 60), (60, 40, 90))
    d = ImageDraw.Draw(img)
    random.seed(2)
    for _ in range(80):
        x, y = random.randint(0, w), random.randint(0, 500)
        d.ellipse([x, y, x + 3, y + 3], fill=(255, 255, 230))
    d.ellipse([330, 90, 520, 280], fill=(255, 240, 200))
    # pilha de livros
    cols = [(200, 60, 60), (60, 120, 200), (240, 190, 60), (90, 170, 110), (160, 90, 200)]
    y = 720
    for i, c in enumerate(cols):
        bw = 300 - i * 18
        d.rectangle([(w - bw) / 2 + (i % 2) * 14, y - 46, (w + bw) / 2 + (i % 2) * 14, y], fill=c, outline=(20, 20, 30), width=3)
        y -= 46
    # gato sentado em cima (silhueta preta com peito branco = frajola)
    cx, base = 300, y
    d.ellipse([cx - 80, base - 170, cx + 80, base + 6], fill=(15, 15, 20))
    d.ellipse([cx - 60, base - 250, cx + 60, base - 140], fill=(15, 15, 20))
    d.polygon([(cx - 55, base - 215), (cx - 50, base - 285), (cx - 15, base - 245)], fill=(15, 15, 20))
    d.polygon([(cx + 55, base - 215), (cx + 50, base - 285), (cx + 15, base - 245)], fill=(15, 15, 20))
    d.ellipse([cx - 32, base - 150, cx + 32, base - 40], fill=(245, 245, 245))
    d.ellipse([cx - 28, base - 185, cx + 28, base - 150], fill=(245, 245, 245))
    for sx in (-1, 1):
        d.ellipse([cx + sx * 26 - 10, base - 215, cx + sx * 26 + 10, base - 195], fill=(140, 230, 120))
    d.arc([cx + 40, base - 60, cx + 160, base + 10], 180, 300, fill=(15, 15, 20), width=16)
    centered(d, w, 760, "猫と本", font(FONT_JP, 60), (255, 240, 200))
    save(img, "poster_neko.png")


def poster_wide_city():
    w, h = 900, 600
    img = vgrad(w, h, (120, 10, 20), (30, 0, 6))
    d = ImageDraw.Draw(img)
    d.ellipse([560, 60, 820, 320], fill=(230, 50, 50))
    random.seed(13)
    x = 0
    while x < w:
        bw, bh = random.randint(40, 90), random.randint(150, 380)
        d.rectangle([x, h - bh, x + bw, h], fill=(25, 0, 5))
        x += bw + random.randint(0, 8)
    # personagem pulando (silhueta)
    k = (10, 0, 2)
    d.ellipse([400, 150, 450, 200], fill=k)
    d.polygon([(410, 195), (460, 200), (520, 300), (480, 310), (440, 250), (380, 330), (350, 310)], fill=k)
    d.polygon([(450, 210), (560, 170), (565, 185), (460, 235)], fill=k)
    d.polygon([(420, 215), (330, 190), (325, 205), (410, 240)], fill=k)
    d.text((40, 40), "夜の街", font=font(FONT_JP, 70), fill=(255, 220, 220))
    save(img, "poster_wide_city.png")


def poster_shelf_manga():
    w, h = 600, 840
    img = Image.new("RGB", (w, h), (250, 248, 240))
    d = ImageDraw.Draw(img)
    # painéis de mangá
    d.rectangle([20, 20, 580, 820], outline=(20, 20, 20), width=6)
    d.line([(20, 380), (580, 330)], fill=(20, 20, 20), width=6)
    d.line([(300, 345), (300, 820)], fill=(20, 20, 20), width=6)
    chibi(d, 300, 200, 90, (50, 50, 70), (60, 180, 120))
    speed_lines(d, 280, 470, 160, 590, (40, 40, 40), 50)
    chibi(d, 160, 600, 70, (240, 200, 90), (220, 120, 40))
    d.ellipse([340, 450, 560, 560], fill=(255, 255, 255), outline=(20, 20, 20), width=4)
    d.text((370, 480), "よし!", font=font(FONT_JP, 48), fill=(20, 20, 20))
    d.text((340, 620), "#1", font=font(FONT_B, 120), fill=(200, 30, 50))
    save(img, "poster_manga.png")


def manga_spines():
    """Textura de lombadas de mangá para as fileiras de livros."""
    w, h = 1024, 256
    img = Image.new("RGB", (w, h), (20, 20, 20))
    d = ImageDraw.Draw(img)
    random.seed(17)
    x = 0
    pal = [(240, 240, 240), (30, 30, 35), (200, 40, 50), (60, 110, 200), (240, 190, 60), (130, 70, 190), (40, 160, 110), (250, 130, 170), (240, 120, 40)]
    while x < w:
        bw = random.randint(18, 34)
        c = random.choice(pal)
        d.rectangle([x, random.randint(0, 30), x + bw - 2, h], fill=c)
        tc = (20, 20, 20) if sum(c) > 400 else (240, 240, 240)
        d.rectangle([x + 4, 60, x + bw - 6, 64], fill=tc)
        d.rectangle([x + 5, 80, x + bw - 7, 150], fill=tuple(int(v * 0.8) for v in c))
        d.text((x + 4, 200), str(random.randint(1, 30)), font=font(FONT_B, 14), fill=tc)
        x += bw
    save(img, "manga_spines.png")


def v2():
    poster_anime_group(); poster_samurai(); poster_neko(); poster_wide_city(); poster_shelf_manga(); manga_spines()


if __name__ == "__main__":
    v2()
