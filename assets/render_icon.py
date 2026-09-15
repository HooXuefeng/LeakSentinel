from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
SCALE = 4
SIZE = 1024
CANVAS = SIZE * SCALE


def scaled(points):
    return [(round(x * SCALE), round(y * SCALE)) for x, y in points]


def build_icon():
    transparent = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    gradient = Image.new("RGBA", (CANVAS, CANVAS))
    pixels = gradient.load()
    start = (55, 48, 216)
    end = (85, 72, 247)
    for y in range(CANVAS):
        for x in range(CANVAS):
            t = (x + y) / (2 * (CANVAS - 1))
            pixels[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(start, end)) + (255,)

    mask = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, CANVAS - 1, CANVAS - 1),
        radius=188 * SCALE,
        fill=255,
    )
    icon = Image.composite(gradient, transparent, mask)
    draw = ImageDraw.Draw(icon)

    mountain = [
        (112, 770), (302, 514), (350, 574), (512, 244),
        (674, 540), (724, 482), (912, 774), (694, 636),
        (640, 682), (566, 560), (512, 758), (456, 560),
        (380, 682), (326, 636),
    ]
    aperture = [(512, 154), (548, 610), (512, 862), (476, 610)]

    draw.polygon(scaled(mountain), fill=(255, 255, 255, 255))
    draw.polygon(scaled(aperture), fill=(32, 215, 163, 255))

    return icon.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


icon = build_icon()
icon.save(ROOT / "snowlens-icon.png")
icon.resize((512, 512), Image.Resampling.LANCZOS).save(ROOT / "snowlens-icon-512.png")
icon.resize((256, 256), Image.Resampling.LANCZOS).save(ROOT / "snowlens-icon-256.png")
icon.save(
    ROOT / "snowlens-icon.ico",
    format="ICO",
    sizes=[(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)],
)
