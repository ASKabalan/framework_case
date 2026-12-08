"""Schematic of the camera positions in MEASURING.md, drawn with matplotlib from the published outer size.

    python3 VivobookS15/measuring_figure.py          # writes VivobookS15/measuring_figure.png

The outline is generic: a rounded rectangle of 353.6 x 246.9 mm with a schematic corner radius and edge
heights. It shows where the camera, the card and the ruler go, not the shape of the laptop.
"""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
W, D = 353.6, 246.9              # published width and depth (mm)
R = 12.0                         # schematic plan corner radius
CARD = (85.60, 53.98)            # ISO ID-1 card
LID_D = 236.0                    # schematic lid depth for the hinge panel
VEX = 4.0                        # vertical exaggeration of the edge panel

BODY, EDGE = '#dde1e6', '#3c424a'
CAM, CARD_C, RULER = '#1f66b0', '#e07b12', '#262626'
LIGHT, SHEET = '#f2c230', '#ffffff'
FS, FS_T = 12, 14


def eye(ax, x, y, r=9.0):
    """Camera looking into the page."""
    ax.add_patch(Circle((x, y), r, fc='white', ec=CAM, lw=2.0, zorder=6))
    ax.add_patch(Circle((x, y), 0.32 * r, fc=CAM, ec=CAM, zorder=7))


def sight(ax, x0, y0, x1, y1):
    """Camera's line of sight, from the camera towards the subject."""
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0), zorder=6,
                arrowprops=dict(arrowstyle='-|>', color=CAM, lw=2.2, mutation_scale=20))


def card(ax, x, y, w=CARD[0], h=CARD[1]):
    ax.add_patch(Rectangle((x, y), w, h, fc=CARD_C, ec='#9a520a', lw=1.0, alpha=0.9, zorder=4))


def ruler(ax, x0, y0, x1, y1, zero='start', lw=4.0):
    ax.plot([x0, x1], [y0, y1], color=RULER, lw=lw, solid_capstyle='butt', zorder=5)
    zx, zy = (x0, y0) if zero == 'start' else (x1, y1)
    ax.plot([zx], [zy], marker='o', ms=6, color='white', mec=RULER, mew=1.5, zorder=6)


def plan(ax, inside=False):
    """Top view of the closed laptop: front at the bottom, hinge at the top."""
    ax.add_patch(FancyBboxPatch((-W / 2, -D / 2), W, D, boxstyle='round,pad=0,rounding_size=%g' % R,
                                fc=BODY, ec=EDGE, lw=1.8, zorder=2))
    ax.plot([-W / 2 + 30, W / 2 - 30], [D / 2, D / 2], color=EDGE, lw=6, solid_capstyle='butt', zorder=3)
    if inside:
        ax.text(0, D / 2 - 14, 'hinge (rear)', ha='center', va='top', fontsize=FS, color=EDGE)
        ax.text(0, -D / 2 + 14, 'front', ha='center', va='bottom', fontsize=FS, color=EDGE)
    else:
        ax.text(0, D / 2 + 12, 'hinge (rear)', ha='center', va='bottom', fontsize=FS, color=EDGE)
        ax.text(0, -D / 2 - 12, 'front', ha='center', va='top', fontsize=FS, color=EDGE)
    ax.text(-W / 2 + 14, 0, 'left', ha='left', va='center', fontsize=FS, color=EDGE, rotation=90)
    ax.text(W / 2 - 14, 0, 'right', ha='right', va='center', fontsize=FS, color=EDGE, rotation=90)


def frame(ax, xlim, ylim, title):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title, fontsize=FS_T, loc='left', fontweight='bold', color='#1d1d1d')


def panel_outline(ax):
    plan(ax)
    card(ax, -CARD[0] / 2, -CARD[1] / 2 - 32)
    eye(ax, 0, 48)
    ax.text(0, 64, 'P01–P04', ha='center', va='bottom', fontsize=FS, color=CAM, fontweight='bold')
    ax.text(0, 32, 'camera 1.5 m above', ha='center', va='top', fontsize=FS - 1, color=CAM)
    for cy, lab in ((-D / 2, 'P05 lid\nP07 base'), (D / 2, 'P06 lid\nP08 base')):
        sy = 1 if cy < 0 else -1
        card(ax, -W / 2 + 10, cy + 10 if sy > 0 else cy - 10 - CARD[0], w=CARD[1], h=CARD[0])
        cx, cc = -W / 2 + 22, cy + sy * 22
        ax.add_patch(Circle((cx, cc), 46, fc='none', ec=CAM, lw=1.6, ls='--', zorder=6))
        eye(ax, cx, cc, 7.0)
        ax.text(-W / 2 - 32, cc, lab, ha='right', va='center', fontsize=FS, color=CAM, fontweight='bold')
    frame(ax, (-335, 195), (-160, 160), '(a) Outline and corners')


def panel_sides(ax):
    plan(ax, inside=True)
    off = 9
    ruler(ax, -W / 2 - off, D / 2, -W / 2 - off, D / 2 - 300)              # P09: 0 at the rear end
    ruler(ax, W / 2 + off, -D / 2, W / 2 + off, -D / 2 + 300)              # P10: 0 at the front end
    ruler(ax, -W / 2, -D / 2 - off, -W / 2 + 300, -D / 2 - off)            # P11: 0 at the left end
    ruler(ax, W / 2, D / 2 + off + 5, W / 2 - 300, D / 2 + off + 5)        # P13: 0 at the right end
    for x, y, w, h in ((-W / 2 - 2, -D / 2 - 64, 4, 54), (W / 2 - 2, -D / 2 - 64, 4, 54),
                       (-W / 2 - 64, -D / 2 - 2, 54, 4), (W / 2 + 10, -D / 2 - 2, 54, 4), (-W / 2 - 64, D / 2 - 2, 54, 4)):
        card(ax, x, y, w, h)                                               # upright cards, seen from above
    for (x0, y0, x1, y1, lab, ha, va) in ((-W / 2 - 105, -32, -W / 2 - 18, -32, 'P09', 'right', 'center'),
                                          (W / 2 + 105, -32, W / 2 + 18, -32, 'P10', 'left', 'center'),
                                          (-W / 4 - 32, -D / 2 - 100, -W / 4 - 32, -D / 2 - 18, 'P11', 'center', 'top'),
                                          (W / 4 + 32, -D / 2 - 100, W / 4 + 32, -D / 2 - 18, 'P12', 'center', 'top'),
                                          (-32, D / 2 + 105, -32, D / 2 + 24, 'P13', 'center', 'bottom')):
        sight(ax, x0, y0, x1, y1)
        ax.text(x0 + (-6 if ha == 'right' else 6 if ha == 'left' else 0),
                y0 + (-6 if va == 'top' else 6 if va == 'bottom' else 0),
                lab, ha=ha, va=va, fontsize=FS, color=CAM, fontweight='bold')
    frame(ax, (-300, 300), (-245, 245), '(b) Sides')


def side_profile(zs, y0, y1):
    """Polygon of a wedge from the front (z = 0) to the rear (z = D): heights y0 and y1 at the two ends."""
    return [(0, y0[0]), (D, y0[1]), (D, y1[1]), (0, y1[0])]


def panel_edges(ax):
    s = VEX
    ax.plot([-170, 330], [0, 0], color='#8a8f96', lw=2.0, zorder=1)
    base = [(z, y * s) for z, y in side_profile(None, (1.5, 1.5), (10.0, 11.5))]
    lid = [(z, y * s) for z, y in side_profile(None, (10.6, 12.1), (15.4, 17.0))]
    ax.add_patch(Polygon(base, closed=True, fc=BODY, ec=EDGE, lw=1.6, zorder=2))
    ax.add_patch(Polygon(lid, closed=True, fc=BODY, ec=EDGE, lw=1.6, zorder=2))
    for zf in (25, D - 25):
        ax.add_patch(Rectangle((zf - 10, 0), 20, 1.5 * s, fc=EDGE, ec=EDGE, zorder=2))
    ax.text(D / 2, 19 * s, 'closed laptop', ha='center', va='bottom', fontsize=FS - 1, color=EDGE)
    ax.text(0, -6, 'front', ha='center', va='top', fontsize=FS - 1, color=EDGE)
    ax.text(D, -6, 'rear', ha='center', va='top', fontsize=FS - 1, color=EDGE)
    ax.add_patch(Rectangle((292, 0), 4, 150, fc=SHEET, ec='#9aa0a6', lw=1.2, zorder=2))
    ax.add_patch(Circle((318, 118), 9, fc=LIGHT, ec='#b8901c', lw=1.2, zorder=3))
    for dy in (-22, 0, 22):
        ax.plot([307, 297], [118 + dy * 0.6, 118 + dy * 1.4], color=LIGHT, lw=2.0, zorder=3)
    ax.text(296, 156, 'white sheet,\nlit from behind', ha='center', va='bottom', fontsize=FS - 1, color='#6b6f75')
    ax.add_patch(Rectangle((-150, 0), 14, 150, fc='#5f6670', ec='#3c424a', lw=1.0, zorder=3))
    ax.add_patch(Circle((-136, 10 * s), 4.5, fc=CAM, ec='white', lw=1.2, zorder=4))
    ax.add_patch(Polygon([(-170, 0), (-152, 0), (-152, 70), (-170, 70)], closed=True, fc='#c9ced4',
                         ec='#8a8f96', lw=1.0, zorder=2))
    sight(ax, -128, 10 * s, -8, 10 * s)
    ax.text(-128, 152, 'phone upside down,\nlens 1 cm above the table', ha='left', va='bottom',
            fontsize=FS - 1, color=CAM)
    ax.text(-68, 10 * s + 8, 'P14, P15', ha='center', va='bottom', fontsize=FS, color=CAM, fontweight='bold')
    ax.text(-68, 10 * s - 9, '30 cm', ha='center', va='top', fontsize=FS - 1, color=CAM)
    eye(ax, D / 2, 6.0 * s, 7.0)
    ax.text(D / 2 + 12, 6.0 * s, 'P16', ha='left', va='center', fontsize=FS, color=CAM, fontweight='bold')
    ax.text(-150, -30, 'P16: the sheet stands beyond the right side', ha='left', va='top',
            fontsize=FS - 1, color='#6b6f75')
    ax.text(330, -32, 'heights × %d' % VEX, ha='right', va='top', fontsize=FS - 2, color='#6b6f75', style='italic')
    frame(ax, (-185, 345), (-55, 240), '(c) Edges against the light')


def panel_hinge(ax):
    import math
    ax.plot([-60, D + LID_D + 30], [0, 0], color='#8a8f96', lw=2.0, zorder=1)
    ax.add_patch(Polygon([(0, 1.5), (D, 1.5), (D, 11.5), (0, 10.0)], closed=True, fc=BODY, ec=EDGE,
                         lw=1.6, zorder=2))
    hx, hy, t = D - 3.0, 8.0, 5.5
    for ang, lab in ((90, 'P17'), (135, 'P18'), (180, 'P19')):
        th = math.radians(ang)                       # 0 = closed, lid pointing to the front (left)
        ux, uy = -math.cos(th), math.sin(th)         # from the hinge towards the lid's front edge
        nx, ny = uy, -ux                             # towards the lid's outer face
        quad = [(hx, hy), (hx + ux * LID_D, hy + uy * LID_D),
                (hx + ux * LID_D + nx * t, hy + uy * LID_D + ny * t), (hx + nx * t, hy + ny * t)]
        ax.add_patch(Polygon(quad, closed=True, fc=BODY, ec=EDGE, lw=1.4, zorder=3))
        ax.text(hx + ux * (LID_D + 18), hy + uy * (LID_D + 18) + (14 if ang == 180 else 0), lab, ha='center',
                va='center', fontsize=FS, color=CAM, fontweight='bold')
    card(ax, -64, 0, 54, 85.6)
    ax.text(-37, 90, 'card', ha='center', va='bottom', fontsize=FS - 1, color='#9a520a')
    ax.text(D / 2 - 20, 16, 'base, taped to the table', ha='center', va='bottom', fontsize=FS - 1, color=EDGE)
    for zt in (12.0, D - 40.0):
        ax.add_patch(Rectangle((zt - 7, -4), 14, 8, fc='#f1e3b0', ec='#b8a66a', lw=1.0, zorder=4))
    ax.text(12, -9, 'tape', ha='center', va='top', fontsize=FS - 1, color='#8b7a3a')
    ax.text(110, -9, 'front', ha='center', va='top', fontsize=FS - 1, color=EDGE)
    eye(ax, D - 42, 120, 8.0)
    ax.text(D - 60, 120, 'phone 60 cm\nleft of the laptop,\nlens at hinge height', ha='right', va='center',
            fontsize=FS - 1, color=CAM)
    frame(ax, (-75, D + LID_D + 45), (-40, 275), '(d) Hinge')


def legend(fig):
    ax = fig.add_axes([0.03, 0.005, 0.94, 0.05])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.axis('off')
    eye(ax, 2.0, 5, 1.2)
    ax.text(4.2, 5, 'camera looking into the page', va='center', fontsize=FS - 1)
    sight(ax, 30, 5, 36, 5)
    ax.text(37.5, 5, "camera's line of sight", va='center', fontsize=FS - 1)
    ax.add_patch(Rectangle((58, 2.6), 4.5, 4.8, fc=CARD_C, ec='#9a520a', lw=1.0))
    ax.text(63.7, 5, 'bank card', va='center', fontsize=FS - 1)
    ax.plot([76, 82], [5, 5], color=RULER, lw=4.0, solid_capstyle='butt')
    ax.plot([76], [5], marker='o', ms=6, color='white', mec=RULER, mew=1.5)
    ax.text(83.5, 5, 'ruler, 0 mark', va='center', fontsize=FS - 1)


def main():
    fig, axs = plt.subplots(2, 2, figsize=(10.0, 7.6), dpi=170)
    panel_outline(axs[0, 0])
    panel_sides(axs[0, 1])
    panel_edges(axs[1, 0])
    panel_hinge(axs[1, 1])
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.07, wspace=0.04, hspace=0.12)
    legend(fig)
    out = os.path.join(HERE, 'measuring_figure.png')
    fig.savefig(out, facecolor='white')
    print('wrote', out)


if __name__ == '__main__':
    main()
