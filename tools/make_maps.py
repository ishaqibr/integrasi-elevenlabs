import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/tmp/claude-0/s/448348398493/scratchpad"
FB = f"{S}/fonts/Poppins-ExtraBold.ttf"
FR = f"{S}/fonts/Poppins-Bold.ttf"
land = json.load(open(f"{S}/geo/land10.geojson"))

# Simplified trace of the Sumatran Fault (approximate, for illustration)
FAULT = [(95.3, 5.6), (96.2, 4.6), (97.3, 3.5), (98.6, 2.3), (99.1, 1.6), (99.5, 1.0),
         (99.95, 0.5), (100.2, 0.0), (100.37, -0.3), (100.53, -0.62), (100.7, -0.9),
         (101.05, -1.5), (101.39, -2.06), (101.9, -2.8), (102.6, -3.6), (103.4, -4.4),
         (104.06, -5.0), (104.6, -5.6)]

W, H = 1080, 1920


def render(bbox, box, places, out, title, note, fault_w=10):
    lon0, lon1, lat0, lat1 = bbox
    x0, y0, x1, y1 = box

    def P(lon, lat):
        return (x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0),
                y0 + (lat1 - lat) / (lat1 - lat0) * (y1 - y0))

    im = Image.new("RGB", (W, H), (10, 24, 44))
    d = ImageDraw.Draw(im)
    for f in land["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = poly[0]
            xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
            if max(xs) < lon0 - 1 or min(xs) > lon1 + 1 or max(ys) < lat0 - 1 or min(ys) > lat1 + 1:
                continue
            d.polygon([P(*p) for p in ring], fill=(46, 78, 52), outline=(120, 160, 110))
    # glow fault
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    pts = [P(*p) for p in FAULT]
    gd.line(pts, fill=(255, 60, 40, 200), width=fault_w * 3, joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(12))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.line(pts, fill=(255, 70, 50), width=fault_w, joint="curve")

    fl = ImageFont.truetype(FB, 44)
    fs = ImageFont.truetype(FR, 34)
    for name, lon, lat, dx, dy, color in places:
        x, y = P(lon, lat)
        r = 14
        d.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=(0, 0, 0), width=4)
        d.text((x + dx, y + dy), name, font=fs, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0), anchor=("rm" if dx < 0 else "lm"))

    ft = ImageFont.truetype(FB, 64)
    d.text((W / 2, 330), title, font=ft, fill=(255, 215, 0), stroke_width=6, stroke_fill=(0, 0, 0), anchor="mm")
    fn = ImageFont.truetype(FR, 26)
    d.text((W / 2, y1 + 40), note, font=fn, fill=(200, 210, 220), anchor="mm")
    im.save(out, quality=95)


# Map 1: whole Sumatra with fault
render((94.5, 106.5, -6.6, 6.2), (40, 420, 1040, 1487),
       [("Sumatra Barat", 100.4, -0.9, 30, 0, (255, 215, 0))],
       f"{S}/map1.jpg", "SESAR BESAR SUMATRA",
       "Jalur sesar disederhanakan, untuk ilustrasi")

# Map 2: West Sumatra detail
Y = (255, 215, 0)
render((98.75, 102.65, -2.8, 1.0), (40, 420, 1040, 1479),
       [("Pasaman", 100.10, 0.25, 30, 0, Y),
        ("Sijunjung", 100.95, -0.68, 30, 0, Y),
        ("Dharmasraya", 101.45, -1.05, 30, 0, Y),
        ("Solok Selatan", 101.25, -1.45, 30, 30, Y),
        ("Salido", 100.57, -1.33, -30, 0, (255, 255, 255))],
       f"{S}/map2.jpg", "JEJAK EMAS SUMATRA BARAT",
       "Titik lokasi perkiraan, untuk ilustrasi", fault_w=12)
print("ok")
