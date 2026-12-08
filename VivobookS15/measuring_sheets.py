"""Sheets of the measuring shots in MEASURING.md, laid out from the renders of measuring_shots.py.

    blender --background --factory-startup --python VivobookS15/measuring_shots.py
    python3 VivobookS15/measuring_sheets.py          # writes VivobookS15/measuring/P01-P04.png and the rest

One sheet per section of the guide, one line per shot in the order of the guide: the shot's number and
instruction, where the phone goes (a 3/4 view of the set-up, the phone's field of view in blue) and
what the photo shows (the view from the phone's lens). The sheets are quantised to 256 colours.
"""
import argparse
import json
import os
import tempfile

from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CAM, INK, GREY, RULE = (31, 102, 176), (38, 38, 38), (105, 111, 120), (214, 218, 224)
TILE = (528, 396)
MARGIN, TEXT_W, GAP, TILE_GAP, ROW_GAP = 28, 400, 20, 12, 22
NOTE = ('Stand-in laptop of the published size, 353.6 × 246.9 mm. The ports, status lights, rear vents, and '
        'hinge band follow ASUS’s product images of the S5506, and the thickness, feet, intake vents, speaker '
        'grilles, screws, and finger recess are placeholders. The blue pyramid marks the field of view of the '
        'phone’s lens. The 1×, 2×, and 3× lenses have 35 mm equivalent focal lengths of 26, 52, and 77 mm.')


def font(size, bold=False):
    path = font_manager.findfont(font_manager.FontProperties(family='DejaVu Sans', weight='bold' if bold else 'normal'))
    return ImageFont.truetype(path, size)


F_SECTION, F_HEAD, F_LABEL = font(30, True), font(18), font(38, True)
F_TITLE, F_TEXT, F_NOTE, F_TAG = font(22, True), font(20), font(17), font(17, True)
LINE = 27


def wrap(draw, text, fnt, width):
    lines, line = [], ''
    for word in text.split():
        trial = (line + ' ' + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line] if line else lines


def text_block(draw, shot):
    """Label, title and instruction of one shot, as (font, colour, text, height) lines."""
    label, title = (shot['id'], shot['title']) if shot['id'] != 'W' else ('By hand', 'Width and depth')
    out = [(F_LABEL, CAM, label, 50)]
    out += [(F_TITLE, INK, t, 30) for t in wrap(draw, title, F_TITLE, TEXT_W)]
    out.append((None, None, '', 8))
    out += [(F_TEXT, INK, t, LINE) for t in wrap(draw, shot['text'], F_TEXT, TEXT_W)]
    return out


def sheet(section, shots, tiles, path):
    probe = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    blocks = [text_block(probe, s) for s in shots]
    rows = [max(TILE[1], sum(h for *_, h in b)) for b in blocks]
    note = wrap(probe, NOTE, F_NOTE, 2 * TILE[0] + TILE_GAP + GAP + TEXT_W)
    width = MARGIN + TEXT_W + GAP + 2 * TILE[0] + TILE_GAP + MARGIN
    head = 104
    height = head + sum(rows) + ROW_GAP * (len(rows) - 1) + 30 + 24 * len(note) + MARGIN
    im = Image.new('RGB', (width, height), 'white')
    d = ImageDraw.Draw(im)
    x_setup = MARGIN + TEXT_W + GAP
    x_photo = x_setup + TILE[0] + TILE_GAP
    d.text((MARGIN, 24), section['title'], font=F_SECTION, fill=INK)
    for x, t in ((MARGIN, 'shot'), (x_setup, 'where the phone goes'), (x_photo, 'what the photo shows')):
        d.text((x, 72), t, font=F_HEAD, fill=GREY)
    y = head
    for shot, block, h in zip(shots, blocks, rows):
        for x, key in ((x_setup, 'setup'), (x_photo, 'photo')):
            im.paste(Image.open(os.path.join(tiles, shot[key])).convert('RGB'), (x, y))
            d.rectangle([x - 1, y - 1, x + TILE[0], y + TILE[1]], outline=RULE)
        for x, (k, tag) in zip((x_setup, x_photo), enumerate(shot.get('tiles') or [])):
            w = d.textlength('%d  %s' % (k + 1, tag), font=F_TAG)
            d.rounded_rectangle([x + 10, y + 10, x + 30 + w, y + 42], radius=6, fill='white', outline=RULE)
            d.text((x + 20, y + 16), '%d  %s' % (k + 1, tag), font=F_TAG, fill=INK)
        ty = y - 4
        for fnt, colour, t, lh in block:
            if fnt:
                d.text((MARGIN, ty), t, font=fnt, fill=colour)
            ty += lh
        y += h + ROW_GAP
        if shot is not shots[-1]:
            d.line([MARGIN, y - ROW_GAP // 2, width - MARGIN, y - ROW_GAP // 2], fill=RULE, width=1)
    y += 8
    for t in note:
        d.text((MARGIN, y), t, font=F_NOTE, fill=GREY)
        y += 24
    q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    q.save(path, optimize=True)
    print('%-40s %d x %d px, %d KB' % (os.path.relpath(path, HERE), width, height, os.path.getsize(path) // 1024))


def main():
    ap = argparse.ArgumentParser(prog='measuring_sheets.py')
    ap.add_argument('--tiles', default=os.path.join(tempfile.gettempdir(), 'vivobook_shots'),
                    help='folder of renders and shots.json written by measuring_shots.py')
    ap.add_argument('--out', default=os.path.join(HERE, 'measuring'))
    a = ap.parse_args()
    meta = json.load(open(os.path.join(a.tiles, 'shots.json'), encoding='utf-8'))
    os.makedirs(a.out, exist_ok=True)
    for section in meta['sections']:
        shots = [s for s in meta['shots'] if s['sheet'] == section['key']]
        sheet(section, shots, a.tiles, os.path.join(a.out, section['key'] + '.png'))


if __name__ == '__main__':
    main()
