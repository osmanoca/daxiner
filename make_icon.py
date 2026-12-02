"""Îkona Daxînerê (Daxiner.ico) çêdike: çargoşeyeke şîn û tîreke spî ya ber bi jêr."""
from PIL import Image, ImageDraw

S = 256
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((8, 8, S - 8, S - 8), radius=52, fill=(31, 111, 235, 255))
w = (255, 255, 255, 255)
d.rectangle((S * 0.42, S * 0.20, S * 0.58, S * 0.55), fill=w)                       # stûna tîrê
d.polygon([(S * 0.24, S * 0.50), (S * 0.76, S * 0.50), (S * 0.50, S * 0.76)], fill=w)  # serê tîrê
d.rounded_rectangle((S * 0.22, S * 0.80, S * 0.78, S * 0.88), radius=8, fill=w)       # xêza jêr
im.save("Daxiner.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
im.save("Daxiner.png")
