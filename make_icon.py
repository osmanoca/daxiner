"""Nîgarên Daxînera Mamoste çêdike: Daxiner.ico, îkonên pêvekê û wêneyên sazkerê.
Roja zer bi 21 tîrêjan, xeleka sor û tîra kesk a ber bi jêr."""
import math

from PIL import Image, ImageDraw

GREEN, YELLOW, WHITE, RED = (11, 122, 59, 255), (255, 198, 26, 255), (255, 255, 255, 255), (210, 31, 43, 255)
PALE = (255, 236, 160, 255)


def rays(d, cx, cy, r0, r1, n, fill):
    """n tîrêjên sêgoşe ji xeleka r0 heta r1."""
    for i in range(n):
        a, h = -math.pi / 2 + 2 * math.pi * i / n, math.pi / n * 0.92
        d.polygon([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + r0 * math.cos(a - h), cy + r0 * math.sin(a - h)),
                   (cx + r0 * math.cos(a + h), cy + r0 * math.sin(a + h))], fill=fill)


def sun(px):
    """Îkona zer bi mezinahiya px. Yên biçûk bê tîrêj in: xeleka zer hemû cih digire, da ku li kêleka saetê xuya be."""
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, small = S / 2, px <= 24

    def ring(r, col):
        d.ellipse((c - S * r, c - S * r, c + S * r, c + S * r), fill=col)
    if small:
        ring(0.5, GREEN)                       # xeta kesk: li ser taskbara spî jî xuya dike
        ring(0.445, YELLOW)
        k = 1.5
    else:
        rays(d, c, c, S * 0.36, S * 0.5, 21, YELLOW)
        ring(0.395, RED)
        ring(0.365, YELLOW)
        k = 1.18
    w = lambda x: c + (x - 0.5) * S * k
    d.rectangle((w(0.435), w(0.29), w(0.565), w(0.50)), fill=GREEN)
    d.polygon([(w(0.32), w(0.46)), (w(0.68), w(0.46)), (w(0.5), w(0.63))], fill=GREEN)
    d.rounded_rectangle((w(0.35), w(0.665), w(0.65), w(0.725)), radius=18, fill=GREEN)
    return im.resize((px, px), Image.LANCZOS)


def burst(w, h, cx, cy, icon):
    """Paşxaneya tîrêjên rojê (zer û zerê vekirî) bi îkonê: wêneya kêlekê ya sazkerê."""
    k = 3
    im = Image.new("RGB", (w * k, h * k), PALE[:3])
    d = ImageDraw.Draw(im)
    R = (w + h) * k
    for i in range(0, 42, 2):
        a0, a1 = 2 * math.pi * i / 42, 2 * math.pi * (i + 1) / 42
        d.polygon([(cx * k, cy * k), (cx * k + R * math.cos(a0), cy * k + R * math.sin(a0)), (cx * k + R * math.cos(a1), cy * k + R * math.sin(a1))], fill=YELLOW[:3])
    im = im.resize((w, h), Image.LANCZOS)
    ic = sun(icon)
    im.paste(ic, (int(cx - icon / 2), int(cy - icon / 2)), ic)
    return im


if __name__ == "__main__":
    sizes = [256, 128, 64, 48, 32, 24, 16]
    ims = [sun(s) for s in sizes]
    ims[0].save("Daxiner.ico", sizes=[(s, s) for s in sizes], append_images=ims[1:])
    sun(64).save("Daxiner.png")
    for s in (16, 32, 48, 128):
        sun(s).save(f"peveka-chrome/icon{s}.png")
    burst(328, 628, 164, 250, 250).save("saz-mezin.bmp")
    small = Image.new("RGB", (110, 110), WHITE[:3])
    ic = sun(110)
    small.paste(ic, (0, 0), ic)
    small.save("saz-bicuk.bmp")
