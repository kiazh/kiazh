"""Play git-bonsai's growth frames once, then loop its wind frames."""

from base64 import b64encode
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageSequence


def read_frames(path):
    with Image.open(path) as gif:
        return [frame.convert("RGBA") for frame in ImageSequence.Iterator(gif)]


def viewboxes(start, count, width, height, columns):
    return ";".join(
        f"{i % columns * width} {i // columns * height} {width} {height}"
        for i in range(start, start + count)
    )


folder = Path(sys.argv[1])
growth = read_frames(folder / "bonsai-growth.gif")
wind = read_frames(folder / "bonsai.gif")
frames = growth + wind
width, height = frames[0].size
if any(frame.size != (width, height) for frame in frames):
    raise SystemExit("The growth and wind frames must share the same canvas")

columns = 8
rows = (len(frames) + columns - 1) // columns
sheet = Image.new("RGBA", (columns * width, rows * height))
for i, frame in enumerate(frames):
    sheet.paste(frame, (i % columns * width, i // columns * height))

png = BytesIO()
sheet.quantize(colors=64, method=Image.Quantize.FASTOCTREE).save(png, format="PNG")
uri = b64encode(png.getvalue()).decode("ascii")
growth_views = viewboxes(0, len(growth), width, height, columns)
wind_views = viewboxes(len(growth), len(wind), width, height, columns)
# The initial viewBox also provides a full-grown still in viewers without SMIL.
still_view = viewboxes(len(growth) - 1, 1, width, height, columns)
intro_seconds = 3.2

(folder / "bonsai-animated.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"'
    f' viewBox="{still_view}" overflow="hidden">\n'
    f'  <image width="{sheet.width}" height="{sheet.height}" image-rendering="pixelated"'
    f' href="data:image/png;base64,{uri}" />\n'
    f'  <animate attributeName="viewBox" calcMode="discrete" values="{growth_views}"'
    f' dur="{intro_seconds}s" fill="freeze" />\n'
    f'  <animate attributeName="viewBox" calcMode="discrete" values="{wind_views}"'
    f' begin="{intro_seconds}s" dur="1.92s" repeatCount="indefinite" />\n'
    '</svg>\n'
)
