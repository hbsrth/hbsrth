from __future__ import annotations

from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageFont


INK = (4, 6, 18)
PANEL = (8, 13, 34)
CYAN = (24, 230, 255)
VIOLET = (174, 60, 255)
PINK = (255, 52, 159)
LIME = (142, 255, 193)
WHITE = (247, 250, 255)
MUTED = (139, 154, 190)

ANIMATION_SPECS = {
    "cinematic-hero.gif": ((1600, 720), 48),
    "code-to-canvas.gif": ((1600, 560), 40),
    "transformation-engine.gif": ((1600, 480), 40),
    "service-studio.gif": ((1600, 520), 40),
    "portal.gif": ((1600, 420), 40),
}


def _font(size: int, *, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    if mono and bold:
        names = ["consolab.ttf", "DejaVuSansMono-Bold.ttf", "Menlo.ttc"]
    elif mono:
        names = ["consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"]
    elif bold:
        names = ["seguisb.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"]
    else:
        names = ["segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf"]

    roots = [
        Path("C:/Windows/Fonts"),
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
    ]
    for root in roots:
        for name in names:
            candidate = root / name
            if candidate.is_file():
                return ImageFont.truetype(str(candidate), size)
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise RuntimeError(f"No usable font found for mono={mono}, bold={bold}")


def _ease(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return 1 - (1 - value) ** 3


def _mix(a: float, b: float, amount: float) -> float:
    return a + (b - a) * amount


def _rgba(color: tuple[int, int, int], alpha: int = 255) -> tuple[int, int, int, int]:
    return color + (alpha,)


def _base(width: int, height: int, frame: int, *, seed: int) -> Image.Image:
    image = Image.new("RGBA", (width, height), _rgba(INK))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        amount = y / max(1, height - 1)
        draw.line((0, y, width, y), fill=(4, int(6 + 5 * amount), int(18 + 22 * amount), 255))

    horizon = int(height * 0.7)
    drift = frame * 7
    for x in range(-width, width * 2, 90):
        draw.line((width // 2, horizon, x + drift % 90, height), fill=_rgba(CYAN, 22), width=1)
    for row in range(7):
        y = int(horizon + (height - horizon) * (row / 7) ** 1.8)
        draw.line((0, y, width, y), fill=_rgba(VIOLET, 18), width=1)

    rng = Random(seed)
    for index in range(70):
        x = (rng.randrange(width) + frame * (1 + index % 3)) % width
        y = rng.randrange(max(1, horizon - 20))
        radius = 1 + (index % 5 == 0)
        draw.ellipse((x, y, x + radius, y + radius), fill=_rgba(CYAN if index % 3 else PINK, 65))
    return image


def _glow_rect(
    image: Image.Image,
    box: tuple[int, int, int, int],
    color: tuple[int, int, int],
    *,
    radius: int = 24,
    width: int = 2,
) -> None:
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    draw.rounded_rectangle(box, radius=radius, outline=_rgba(color, 210), width=width)
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(20)))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7)))
    image.alpha_composite(glow)


def _label(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    *,
    color: tuple[int, int, int] = MUTED,
    anchor: str = "la",
) -> None:
    draw.text(xy, text, font=_font(18, bold=True, mono=True), fill=_rgba(color), anchor=anchor)


def _save(frames: list[Image.Image], output: Path, duration: int = 85) -> None:
    first = frames[0].convert("RGBA")
    last = frames[-1].convert("RGBA")
    frames.extend(Image.blend(last, first, step / 8) for step in range(1, 9))
    palette_frames = [frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=96) for frame in frames]
    palette_frames[0].save(
        output,
        save_all=True,
        append_images=palette_frames[1:],
        duration=duration,
        loop=0,
        optimize=True,
        disposal=2,
    )


def _hero_frame(frame: int, total: int = 48) -> Image.Image:
    width, height = 1600, 720
    image = _base(width, height, frame, seed=1337)
    draw = ImageDraw.Draw(image)
    pulse = (sin(frame / total * 2 * pi) + 1) / 2

    draw.text((90, 64), "HBSRTH  /  INDEPENDENT WEB STUDIO", font=_font(18, bold=True, mono=True), fill=_rgba(CYAN))
    draw.text((1510, 64), "SURTH.DEV", font=_font(18, bold=True, mono=True), fill=_rgba(WHITE), anchor="ra")
    draw.line((90, 98, 1510, 98), fill=_rgba(WHITE, 35), width=1)

    phase = frame / total
    if phase < 0.34:
        amount = _ease(phase / 0.34)
        for index in range(36):
            angle = index / 36 * 2 * pi + frame * 0.03
            start_x = 800 + cos(angle) * (680 + (index % 4) * 30)
            start_y = 330 + sin(angle) * (280 + (index % 5) * 15)
            target_x = 800 + (index % 9 - 4) * 42
            target_y = 330 + (index // 9 - 1.5) * 44
            x = int(_mix(start_x, target_x, amount))
            y = int(_mix(start_y, target_y, amount))
            color = CYAN if index % 2 else PINK
            draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=_rgba(color, 220))
        draw.text((800, 300), "IDEAS ARE CHEAP.", font=_font(66, bold=True), fill=_rgba(WHITE, int(255 * amount)), anchor="mm")
        draw.text((800, 382), "IMPACT IS ENGINEERED.", font=_font(66, bold=True), fill=_rgba(CYAN, int(255 * amount)), anchor="mm")
    elif phase < 0.68:
        amount = _ease((phase - 0.34) / 0.34)
        terminal = (135, 150, 965, 570)
        draw.rounded_rectangle(terminal, radius=28, fill=_rgba(PANEL, 248), outline=_rgba(CYAN, 160), width=2)
        draw.rectangle((135, 207, 965, 210), fill=_rgba(CYAN, 90))
        for x, color in [(175, (255, 90, 92)), (207, (255, 190, 45)), (239, (44, 202, 109))]:
            draw.ellipse((x, 176, x + 14, 190), fill=_rgba(color))
        _label(draw, (550, 184), "surth.dev / launch-sequence", anchor="mm")
        command = "build --brand distinct --speed instant --boring false"
        typed = command[: int(len(command) * amount)]
        draw.text((185, 262), "$", font=_font(26, bold=True, mono=True), fill=_rgba(CYAN))
        draw.text((222, 262), typed + ("▍" if frame % 6 < 4 else ""), font=_font(25, mono=True), fill=_rgba(WHITE))
        rows = [
            ("strategy.locked", LIME),
            ("identity.amplified", CYAN),
            ("experience.shipped", PINK),
        ]
        for index, (text, color) in enumerate(rows):
            row_amount = _ease(amount * 1.4 - index * 0.22)
            if row_amount > 0:
                draw.text((185, 335 + index * 56), "✓", font=_font(22, bold=True), fill=_rgba(color, int(255 * row_amount)))
                draw.text((225, 338 + index * 56), text, font=_font(20, mono=True), fill=_rgba(MUTED, int(255 * row_amount)))
        progress = int(660 * amount)
        draw.rounded_rectangle((185, 520, 845, 532), radius=6, fill=_rgba(WHITE, 22))
        draw.rounded_rectangle((185, 520, 185 + progress, 532), radius=6, fill=_rgba(CYAN))
        browser_x = int(_mix(1510, 1015, amount))
        browser = (browser_x, 180, browser_x + 450, 520)
        draw.rounded_rectangle(browser, radius=30, fill=_rgba((12, 13, 42), 255), outline=_rgba(VIOLET, 200), width=2)
        draw.rounded_rectangle((browser_x + 30, 220, browser_x + 420, 285), radius=16, fill=_rgba(CYAN, 200))
        draw.rounded_rectangle((browser_x + 30, 310, browser_x + 245, 474), radius=20, fill=_rgba(VIOLET, 130))
        draw.rounded_rectangle((browser_x + 270, 310, browser_x + 420, 377), radius=20, fill=_rgba(PINK, 115))
        draw.rounded_rectangle((browser_x + 270, 399, browser_x + 420, 474), radius=20, fill=_rgba(WHITE, 28))
        _glow_rect(image, browser, VIOLET, radius=30)
    else:
        amount = _ease((phase - 0.68) / 0.32)
        offset = int((1 - amount) * 80)
        draw.text((800, 243 + offset), "FROM INVISIBLE", font=_font(92, bold=True), fill=_rgba(WHITE), anchor="mm")
        draw.text((800, 345 + offset), "TO IMPOSSIBLE TO IGNORE.", font=_font(76, bold=True), fill=_rgba(CYAN), anchor="mm")
        draw.text((800, 442 + offset), "BUSINESS WEBSITES WITH A POINT OF VIEW.", font=_font(23, bold=True, mono=True), fill=_rgba(MUTED), anchor="mm")
        button = (570, 505, 1030, 575)
        draw.rounded_rectangle(button, radius=35, fill=_rgba(CYAN, int(190 + 50 * pulse)), outline=_rgba(WHITE, 180), width=2)
        draw.text((800, 540), "ENTER SURTH.DEV  >", font=_font(23, bold=True, mono=True), fill=_rgba(INK), anchor="mm")
        _glow_rect(image, button, CYAN, radius=35)

    draw.text((90, 666), "DESIGN / CODE / MOMENTUM", font=_font(16, bold=True, mono=True), fill=_rgba(MUTED))
    draw.text((1510, 666), f"FRAME {frame + 1:02d}/{total}", font=_font(16, bold=True, mono=True), fill=_rgba(MUTED), anchor="ra")
    return image


def _code_to_canvas_frame(frame: int, total: int = 44) -> Image.Image:
    width, height = 1600, 560
    image = _base(width, height, frame, seed=2026)
    draw = ImageDraw.Draw(image)
    progress = frame / (total - 1)
    draw.text((90, 58), "01 / CODE → CANVAS", font=_font(18, bold=True, mono=True), fill=_rgba(CYAN))
    draw.text((1510, 58), "ONE IDEA. EVERY SCREEN.", font=_font(18, bold=True, mono=True), fill=_rgba(WHITE), anchor="ra")

    left = (90, 105, 760, 490)
    draw.rounded_rectangle(left, radius=25, fill=_rgba(PANEL, 250), outline=_rgba(CYAN, 105), width=2)
    draw.rectangle((90, 155, 760, 158), fill=_rgba(CYAN, 65))
    _label(draw, (425, 130), "experience.tsx", anchor="mm")
    code = [
        ("const business = discover(signal);", CYAN),
        ("const brand = amplify(business);", WHITE),
        ("const website = design({", VIOLET),
        ("  emotion: true,", PINK),
        ("  friction: 0,", LIME),
        ("  forgettable: false", CYAN),
        ("});", VIOLET),
        ("ship(website);", WHITE),
    ]
    visible = int(progress * (len(code) + 2))
    for index, (line, color) in enumerate(code):
        if index < visible:
            draw.text((135, 190 + index * 34), f"{index + 1:02d}", font=_font(16, mono=True), fill=_rgba(MUTED, 125))
            draw.text((190, 190 + index * 34), line, font=_font(19, mono=True), fill=_rgba(color))
    cursor_y = 190 + min(visible, len(code)) * 34
    if frame % 6 < 4:
        draw.rectangle((190, cursor_y, 204, cursor_y + 22), fill=_rgba(CYAN))

    beam_start = 760
    beam_end = int(_mix(760, 1015, _ease(progress)))
    draw.line((beam_start, 295, beam_end, 295), fill=_rgba(CYAN), width=4)
    for index in range(5):
        x = int(_mix(beam_start, max(beam_start, beam_end), ((frame * 0.08 + index * 0.2) % 1)))
        draw.ellipse((x - 4, 291, x + 4, 299), fill=_rgba(PINK if index % 2 else CYAN))

    amount = _ease(progress * 1.25 - 0.18)
    desktop_x = int(_mix(1540, 1015, amount))
    desktop = (desktop_x, 120, desktop_x + 485, 405)
    draw.rounded_rectangle(desktop, radius=24, fill=_rgba((11, 13, 40)), outline=_rgba(VIOLET, 210), width=2)
    draw.rounded_rectangle((desktop_x + 26, 152, desktop_x + 459, 218), radius=14, fill=_rgba(CYAN, 210))
    draw.rounded_rectangle((desktop_x + 26, 242, desktop_x + 260, 369), radius=17, fill=_rgba(VIOLET, 125))
    draw.rounded_rectangle((desktop_x + 282, 242, desktop_x + 459, 289), radius=13, fill=_rgba(PINK, 120))
    draw.rounded_rectangle((desktop_x + 282, 309, desktop_x + 459, 369), radius=13, fill=_rgba(WHITE, 30))
    draw.line((desktop_x + 205, 405, desktop_x + 280, 405), fill=_rgba(CYAN), width=8)

    phone_y = int(_mix(530, 275, _ease(progress * 1.3 - 0.35)))
    phone = (1370, phone_y, 1490, phone_y + 215)
    draw.rounded_rectangle(phone, radius=24, fill=_rgba((11, 13, 40)), outline=_rgba(PINK, 220), width=2)
    draw.rounded_rectangle((1383, phone_y + 30, 1477, phone_y + 78), radius=10, fill=_rgba(CYAN, 190))
    draw.rounded_rectangle((1383, phone_y + 93, 1477, phone_y + 190), radius=13, fill=_rgba(VIOLET, 115))
    _glow_rect(image, desktop, VIOLET, radius=24)
    return image


def _transformation_frame(frame: int, total: int = 44) -> Image.Image:
    width, height = 1600, 480
    image = _base(width, height, frame, seed=747)
    draw = ImageDraw.Draw(image)
    draw.text((90, 56), "02 / THE TRANSFORMATION ENGINE", font=_font(18, bold=True, mono=True), fill=_rgba(PINK))
    draw.text((1510, 56), "CLARITY CREATES MOMENTUM", font=_font(18, bold=True, mono=True), fill=_rgba(WHITE), anchor="ra")

    nodes = [
        ("UNKNOWN", "no clear signal", MUTED),
        ("DISTINCT", "a point of view", VIOLET),
        ("MEMORABLE", "an experience people feel", CYAN),
        ("ACTION", "a next click that feels obvious", LIME),
    ]
    route = [0, 1, 2, 3, 2, 1, 0]
    active = route[min(len(route) - 1, int(frame / max(1, total - 1) * (len(route) - 1)))]
    positions = [365, 655, 945, 1235]
    draw.line((positions[0], 125, positions[-1], 125), fill=_rgba(WHITE, 40), width=3)
    for index, x in enumerate(positions):
        color = nodes[index][2]
        enabled = index <= active
        draw.ellipse((x - 17, 108, x + 17, 142), fill=_rgba(color, 240 if enabled else 45), outline=_rgba(color, 220), width=2)
        draw.text((x, 168), f"0{index + 1}", font=_font(17, bold=True, mono=True), fill=_rgba(color if enabled else MUTED), anchor="mm")
    draw.line((positions[0], 125, positions[active], 125), fill=_rgba(CYAN), width=5)

    title, subtitle, color = nodes[active]
    card = (245, 202, 1355, 420)
    draw.rounded_rectangle(card, radius=34, fill=_rgba(PANEL, 252), outline=_rgba(color, 220), width=3)
    draw.text((300, 255), f"STAGE 0{active + 1}", font=_font(20, bold=True, mono=True), fill=_rgba(color))
    draw.text((300, 292), title, font=_font(62, bold=True), fill=_rgba(WHITE))
    draw.text((300, 372), subtitle, font=_font(29), fill=_rgba(MUTED))
    ring_x = 1190
    for radius in (88, 66, 44):
        draw.ellipse((ring_x - radius, 311 - radius, ring_x + radius, 311 + radius), outline=_rgba(color, 75 + radius), width=3)
    draw.ellipse((ring_x - 22, 289, ring_x + 22, 333), fill=_rgba(color))
    _glow_rect(image, card, color, radius=34)
    return image


def _service_frame(frame: int, total: int = 44) -> Image.Image:
    width, height = 1600, 520
    image = _base(width, height, frame, seed=909)
    draw = ImageDraw.Draw(image)
    draw.text((90, 55), "03 / CHOOSE YOUR LAUNCH", font=_font(18, bold=True, mono=True), fill=_rgba(VIOLET))
    draw.text((1510, 55), "BUILT AROUND THE BUSINESS", font=_font(18, bold=True, mono=True), fill=_rgba(WHITE), anchor="ra")
    services = [
        ("BUSINESS SITE", "trust before the first call", CYAN),
        ("LAUNCH EXPERIENCE", "turn attention into momentum", PINK),
        ("COMMERCE", "make the next click obvious", VIOLET),
    ]
    route = [0, 1, 2, 1, 0]
    active = route[min(len(route) - 1, int(frame / max(1, total - 1) * (len(route) - 1)))]
    title, subtitle, color = services[active]

    for index in range(3):
        x = 705 + index * 95
        draw.rounded_rectangle((x, 92, x + 72, 102), radius=5, fill=_rgba(services[index][2], 230 if index == active else 35))

    box = (120, 135, 1480, 450)
    draw.rounded_rectangle(box, radius=36, fill=_rgba(PANEL, 252), outline=_rgba(color, 230), width=3)
    draw.text((185, 194), f"0{active + 1} / 03", font=_font(22, bold=True, mono=True), fill=_rgba(color))
    draw.text((185, 252), title, font=_font(60, bold=True), fill=_rgba(WHITE))
    draw.text((185, 342), subtitle, font=_font(31), fill=_rgba(MUTED))
    draw.text((185, 402), "DESIGN  /  DEVELOP  /  LAUNCH", font=_font(19, bold=True, mono=True), fill=_rgba(color))

    preview = (985, 185, 1405, 402)
    draw.rounded_rectangle(preview, radius=24, fill=_rgba((12, 14, 43)), outline=_rgba(color, 130), width=2)
    draw.rounded_rectangle((1015, 215, 1375, 270), radius=14, fill=_rgba(color, 205))
    draw.rounded_rectangle((1015, 296, 1215, 370), radius=15, fill=_rgba(VIOLET if active != 2 else PINK, 110))
    draw.rounded_rectangle((1240, 296, 1375, 326), radius=10, fill=_rgba(CYAN, 90))
    draw.rounded_rectangle((1240, 342, 1375, 370), radius=10, fill=_rgba(WHITE, 28))
    _glow_rect(image, box, color, radius=36)
    return image


def _portal_frame(frame: int, total: int = 44) -> Image.Image:
    width, height = 1600, 420
    image = _base(width, height, frame, seed=8080)
    draw = ImageDraw.Draw(image)
    phase = frame / total * 2 * pi
    center = (800, 215)

    for index in range(7, 0, -1):
        wobble = int(8 * sin(phase + index * 0.65))
        rx = 170 + index * 52 + wobble
        ry = 72 + index * 18 + wobble // 2
        color = CYAN if index % 2 else VIOLET
        alpha = 28 + index * 8
        draw.ellipse((center[0] - rx, center[1] - ry, center[0] + rx, center[1] + ry), outline=_rgba(color, alpha), width=3)

    for index in range(28):
        angle = phase * (1 + index % 3 * 0.2) + index / 28 * 2 * pi
        distance = 90 + (index * 31 + frame * 18) % 520
        x = int(center[0] + cos(angle) * distance)
        y = int(center[1] + sin(angle) * distance * 0.33)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=_rgba(PINK if index % 3 else CYAN, 180))

    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse((560, 126, 1040, 304), fill=_rgba(CYAN, 45))
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(38)))
    draw = ImageDraw.Draw(image)
    draw.text((800, 158), "THE NEXT VERSION OF YOUR BUSINESS", font=_font(18, bold=True, mono=True), fill=_rgba(MUTED), anchor="mm")
    draw.text((800, 218), "IS ONE CLICK AWAY.", font=_font(48, bold=True), fill=_rgba(WHITE), anchor="mm")
    button = (580, 260, 1020, 330)
    button_fill = tuple(int(_mix(CYAN[i], PINK[i], (sin(phase) + 1) / 2)) for i in range(3))
    draw.rounded_rectangle(button, radius=35, fill=_rgba(button_fill), outline=_rgba(WHITE, 205), width=2)
    draw.text((800, 295), "ENTER SURTH.DEV  >", font=_font(23, bold=True, mono=True), fill=_rgba(INK), anchor="mm")
    _glow_rect(image, button, button_fill, radius=35)
    return image


def build_assets(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("cinematic-hero.gif", _hero_frame, 48, 90),
        ("code-to-canvas.gif", _code_to_canvas_frame, 44, 88),
        ("transformation-engine.gif", _transformation_frame, 44, 90),
        ("service-studio.gif", _service_frame, 44, 95),
        ("portal.gif", _portal_frame, 44, 90),
    ]
    for filename, renderer, count, duration in jobs:
        _save([renderer(frame, count) for frame in range(count)], output / filename, duration)


def build_readme() -> str:
    return '''<div align="center">
  <a href="https://surth.dev"><img src="assets/cinematic-hero.gif" width="100%" alt="A cinematic animation transforming an idea into a memorable business website"></a>
</div>

<div align="center">
  <sub>INDEPENDENT WEB STUDIO · STRATEGY / DESIGN / DEVELOPMENT</sub>
  <br><br>
  <a href="https://surth.dev"><b>BUILD SOMETHING IMPOSSIBLE TO IGNORE ↗</b></a>
</div>

<br>

## From invisible to impossible to ignore.

Most websites occupy space. I build digital experiences that create a reaction — sharp positioning, expressive design and frontend work engineered around the next click.

<a href="https://surth.dev"><img src="assets/code-to-canvas.gif" width="100%" alt="Code transforming into responsive desktop and mobile website interfaces"></a>

<br>

## Your website is not decoration. It is momentum.

<img src="assets/transformation-engine.gif" width="100%" alt="An animated business transformation pipeline from unknown to customer action">

> **BE DISTINCT** — A clear point of view beats another safe template.
>
> **FEEL EXPENSIVE** — Precision in every interaction changes perceived value.
>
> **MOVE PEOPLE** — Every visual decision supports a useful next action.

<br>

## Choose what your business needs.

<img src="assets/service-studio.gif" width="100%" alt="Three animated service cards for business sites, launches and commerce">

<details>
  <summary><b>01 — I NEED A BUSINESS SITE THAT BUILDS TRUST</b></summary>
  <br>
  A complete digital presence that makes the business feel established, articulate and ready for bigger opportunities.
  <br><br>
  <a href="https://surth.dev"><b>→ LET'S SHAPE THE PRESENCE</b></a>
</details>

<details>
  <summary><b>02 — I NEED A LAUNCH THAT CREATES ATTENTION</b></summary>
  <br>
  A focused launch experience for a new offer, product or brand — designed to turn curiosity into momentum.
  <br><br>
  <a href="https://surth.dev"><b>→ LET'S CREATE THE MOMENT</b></a>
</details>

<details>
  <summary><b>03 — I NEED COMMERCE THAT MAKES THE NEXT CLICK OBVIOUS</b></summary>
  <br>
  A commerce-ready experience where hierarchy, speed and interaction work together to remove hesitation.
  <br><br>
  <a href="https://surth.dev"><b>→ LET'S BUILD THE FLOW</b></a>
</details>

<br>

## The build philosophy.

```text
DISCOVER THE SIGNAL  →  DESIGN THE REACTION  →  ENGINEER THE DETAILS  →  SHIP THE MOMENT
```

No visual noise without purpose. No fashionable stack for its own sake. The right technology, responsive execution and a distinct visual system — built around what the business needs to become.

<br>

<a href="https://surth.dev"><img src="assets/portal.gif" width="100%" alt="Animated portal inviting visitors to enter surth.dev"></a>

<div align="center">
  <a href="https://surth.dev"><b>ENTER SURTH.DEV ↗</b></a>
  <br><br>
  <sub>HBSRTH · DIGITAL PRESENCE BUILDER · AVAILABLE FOR SELECT PROJECTS</sub>
</div>
'''


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    build_assets(root / "assets")
    (root / "README.md").write_text(build_readme(), encoding="utf-8")


if __name__ == "__main__":
    main()
