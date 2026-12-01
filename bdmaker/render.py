"""Deterministic page composition with editable, measured lettering."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .core import ROOT, check_page

INK = "#132f33"
PAPER = "#f4eedc"
CYAN = "#91e4e2"


def font(size, bold=False, root=ROOT):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(root / "vendor/fonts" / name), size)


def wrapped_lines(draw, text, face, width):
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            if draw.textlength(word, font=face) > width:
                raise ValueError(f"Word too wide for lettering box: {word}")
            trial = f"{current} {word}".strip()
            if current and draw.textlength(trial, font=face) > width:
                lines.append(current)
                current = word
            else:
                current = trial
        lines.append(current)
    return lines


def letter(draw, layer, origin, root=ROOT):
    ox, oy = origin
    lx, ly, w, h = layer["box"]
    x, y = ox + lx, oy + ly
    speech = layer["kind"] == "speech"
    alert = layer["kind"] == "alert"
    bg, fg = (PAPER, INK) if speech else (INK, CYAN if alert else PAPER)
    face = font(layer["font_size"], bold=not speech, root=root)
    pad = 20
    lines = wrapped_lines(draw, layer["text"], face, w - pad * 2)
    line_height = sum(face.getmetrics()) + 5
    if len(lines) * line_height > h - 16:
        raise ValueError(f"Lettering overflows: {layer['text']!r}")
    if "tail" in layer:
        tx, ty = layer["tail"]
        if tx < lx:
            base = [(x + 5, y + h * .45), (x + 5, y + h * .72)]
        elif tx > lx + w:
            base = [(x + w - 5, y + h * .45), (x + w - 5, y + h * .72)]
        else:
            base = [(x + w * .35, y + h - 5), (x + w * .52, y + h - 5)]
        draw.polygon([base[0], (ox + tx, oy + ty), base[1]], fill=bg, outline=INK, width=3)
    draw.rounded_rectangle((x, y, x + w, y + h), radius=22 if speech else 2,
                           fill=bg, outline=INK, width=3)
    yy = y + (h - len(lines) * line_height) / 2
    for line in lines:
        xx = x + (w - draw.textlength(line, font=face)) / 2 if speech else x + pad
        draw.text((xx, yy), line, font=face, fill=fg, anchor="lt")
        yy += line_height


def render_page(page, destination: Path, root=ROOT, allow_draft=False):
    check_page(page, root, require_assets=True, require_approved=not allow_draft)
    image = Image.new("RGB", tuple(page["canvas"]), PAPER)
    draw = ImageDraw.Draw(image)
    # This house-style layout is designed for the sample's 1800 x 2546 canvas.
    if page["canvas"] != [1800, 2546]:
        raise ValueError("Renderer currently supports the 1800x2546 house template only")
    draw.rectangle((90, 65, 102, 213), fill=INK)
    draw.text((125, 58), page["title"], font=font(153, True, root), fill=INK, anchor="lt")
    draw.text((660, 100), page["subtitle"], font=font(53, True, root), fill=INK, anchor="lt")
    draw.text((664, 176), page["chapter"], font=font(25, False, root), fill=INK, anchor="lt")
    draw.line((90, 239, 1710, 239), fill=INK, width=3)
    for panel in page["panels"]:
        x, y, w, h = panel["box"]
        with Image.open(root / panel["art"]["path"]) as art:
            crop = ImageOps.fit(art.convert("RGB"), (w, h), method=Image.Resampling.LANCZOS)
        image.paste(crop, (x, y))
        draw.rectangle((x, y, x + w - 1, y + h - 1), outline=INK, width=4)
        for layer in panel["lettering"]:
            letter(draw, layer, (x, y), root)
    draw.line((90, 2430, 1710, 2430), fill=INK, width=2)
    draw.text((90, 2460), page["footer"], font=font(23, True, root), fill=INK, anchor="lt")
    label = f"{page['number']:02d} / A SECRET IN PLAIN SIGHT"
    draw.text((1710, 2460), label, font=font(23, False, root), fill=INK, anchor="rt")
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination.with_suffix(".png"), dpi=(218, 218))
    image.save(destination.with_suffix(".jpg"), quality=92, optimize=True, dpi=(218, 218))
    # A4-sized reading PDF; RGB, no bleed/CMYK conversion. Not press-ready.
    image.save(destination.with_suffix(".pdf"), resolution=217.714, title=f"{page['title']} — {page['subtitle']}")
    return image
