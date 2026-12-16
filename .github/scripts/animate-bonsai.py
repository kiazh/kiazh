"""Play git-bonsai's growth frames once, blend into wind, then loop wind."""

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
width, height = growth[0].size
if any(frame.size != (width, height) for frame in growth + wind):
    raise SystemExit("The growth and wind frames must share the same canvas")

if len(growth) > 1 and growth[-2].tobytes() == growth[-1].tobytes():
    growth.pop()

# Premultiply alpha so the transparent edges of moving branches keep their color.
grown = growth[-1].convert("RGBa")
first_wind = wind[0].convert("RGBa")
transition = [
    Image.blend(grown, first_wind, amount).convert("RGBA")
    for amount in (0.25, 0.5, 0.75)
]
intro = growth + transition
frames = intro + wind

columns = 8
rows = (len(frames) + columns - 1) // columns
sheet = Image.new("RGBA", (columns * width, rows * height))
for i, frame in enumerate(frames):
    sheet.paste(frame, (i % columns * width, i // columns * height))

png = BytesIO()
sheet.quantize(colors=64, method=Image.Quantize.FASTOCTREE).save(png, format="PNG")
uri = b64encode(png.getvalue()).decode("ascii")
intro_views = viewboxes(0, len(intro), width, height, columns)
wind_views = viewboxes(len(intro), len(wind), width, height, columns)
# The initial viewBox also provides a full-grown still in viewers without SMIL.
still_view = viewboxes(len(growth) - 1, 1, width, height, columns)
intro_ms = 3200
transition_frame_ms = 40
growth_ms = intro_ms - len(transition) * transition_frame_ms
intro_starts = [
    *(i * growth_ms / len(growth) for i in range(len(growth))),
    *(growth_ms + i * transition_frame_ms for i in range(len(transition))),
]
intro_key_times = ";".join(f"{start / intro_ms:.9f}" for start in intro_starts)

(folder / "bonsai-animated.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"'
    f' viewBox="{still_view}" overflow="hidden">\n'
    f'  <image width="{sheet.width}" height="{sheet.height}" image-rendering="pixelated"'
    f' href="data:image/png;base64,{uri}" />\n'
    f'  <animate attributeName="viewBox" calcMode="discrete" values="{intro_views}"'
    f' keyTimes="{intro_key_times}" dur="{intro_ms}ms" fill="freeze" />\n'
    f'  <animate attributeName="viewBox" calcMode="discrete" values="{wind_views}"'
    f' begin="{intro_ms}ms" dur="1.92s" repeatCount="indefinite" />\n'
    '</svg>\n'
)
