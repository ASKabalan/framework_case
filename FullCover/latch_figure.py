"""Latch drawing for the README: snapshot/latch_detail.png, drawn from report.json.

    python3 FullCover/latch_figure.py          (needs matplotlib; run fullcover_case.py first)
"""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
TAB_EDGE, TAB_FILL = '#257de0', '#bcd8f7'          # left half, with the tab
POCKET_EDGE, POCKET_FILL = '#e0631c', '#fbd3b8'    # right half, with the pocket
TXT, TXT2, BG = '#191919', '#666666', 'white'
U0, U1 = -10.0, 22.0                                # plan window along u (mm), the same for both panels

rep = json.load(open(os.path.join(HERE, 'report.json')))
L, P = rep['latch'], rep['parameters']
tab, pocket = L['tab_outline'], L['pocket_outline']
hn, hh = L['neck_width'] / 2, L['head_width'] / 2
c, ct = P['LATCH_CLEAR'], P['LATCH_TIP_CLEAR']
u_tip, u_r0 = P['LATCH_LENGTH'], L['barb_u']


def draw(ax, a, b):
    """Left half (seam face at u = a) with its tab, right half (seam face at u = b) with its pocket."""
    left = ([(U0 - 1, -7), (a, -7), (a, -hn)] + [(u + a, v) for u, v in tab[1:-1]]
            + [(a, hn), (a, 7), (U0 - 1, 7)])
    right = ([(U1 + 1, -7), (U1 + 1, 7), (b, 7), (b, hn + c)] + [(u + b, v) for u, v in pocket[8:0:-1]]
             + [(b, -hn - c), (b, -7)])
    ax.add_patch(Polygon(left, closed=True, fc=TAB_FILL, ec=TAB_EDGE, lw=0.8))
    ax.add_patch(Polygon(right, closed=True, fc=POCKET_FILL, ec=POCKET_EDGE, lw=0.8))
    ax.set_xlim(U0, U1)
    ax.set_ylim(-6, 6)
    ax.set_aspect('equal')
    ax.axis('off')


def dim(ax, p0, p1, text, dy):
    ax.annotate('', xy=p1, xytext=p0, arrowprops=dict(arrowstyle='<->', color=TXT2, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text((p0[0] + p1[0]) / 2, p0[1] + dy, text, fontsize=8, color=TXT, ha='center', va='center')


def note(ax, xy, xytext, text, ha='left', relpos=(0.5, 0.5)):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=8, color=TXT, ha=ha, va='center',
                arrowprops=dict(arrowstyle='-', color=TXT2, lw=0.6, shrinkA=3, shrinkB=0, relpos=relpos))


fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.0, 3.75))

# (a) pulled apart: a strip of the left half with its tab, the right half with its pocket
a, b = -6.5, 6.5
draw(a1, a, b)
dim(a1, (a, -3.4), (a + u_tip, -3.4), 'tab %.1f' % u_tip, -0.5)
dim(a1, (a + u_r0, 3.2), (a + u_tip, 3.2), 'head %.1f' % P['LATCH_HEAD'], 0.5)
note(a1, (a + 2.0, -hn), (a + 0.4, -5.1), 'neck %.2f: two %.2f prongs and a %.2f slit'
     % (L['neck_width'], P['LATCH_PRONG'], P['LATCH_SLIT']), relpos=(0.12, 1.0))
note(a1, (a + L['barb_u'] + 0.15, hn + 0.22), (a + 0.4, 5.0), 'barbs %.2f each (head %.2f), back face %.0f°'
     % (P['LATCH_BARB'], L['head_width'], P['LATCH_RETURN_DEG']))
note(a1, (b + 3.5, L['throat_width'] / 2), (b + 4.4, 4.75), 'throat %.2f' % L['throat_width'])
note(a1, (b + 8.6, -L['chamber_width'] / 2), (b + 6.2, -4.85), 'chamber %.2f, %.2f deep'
     % (L['chamber_width'], L['pocket_depth']))
a1.set_title('Tab on one half, pocket in the other (pulled apart)', fontsize=10, color=TXT, loc='left')

# (b) latched
draw(a2, 0.0, 0.0)
note(a2, (3.5, hn + c / 2), (U0 + 0.4, 4.7), 'side clearance %.2f' % c)
note(a2, (u_r0 + 0.1, -hn - 0.2), (U0 + 0.4, -4.7), 'play at the barbs %.2f' % P['LATCH_PLAY'])
note(a2, (u_tip + ct / 2, 0.8), (13.2, 4.7), 'tip clearance %.2f' % ct)
note(a2, (5.0, 0.0), (13.2, -4.6), 'prongs flex %.2f each into\nthe slit to pass the throat' % L['deflection'])
a2.set_title('Latched: the halves butt together at the seam', fontsize=10, color=TXT, loc='left')

fig.text(0.012, 0.10, 'Left half, with this tab', fontsize=8.5, color=TAB_EDGE, weight='bold')
fig.text(0.17, 0.10, 'Right half, with the pocket', fontsize=8.5, color=POCKET_EDGE, weight='bold')
fig.text(0.012, 0.03, 'Plan view of the plate, mm. The latch is cut straight through the %.2f mm plate, so every wall '
         'is vertical and the latch prints flat without supports. The latches alternate: the next one points the other way.'
         % P['PLATE_T'], fontsize=8, color=TXT2)
plt.tight_layout(rect=(0, 0.13, 1, 1))
out = os.path.join(HERE, 'snapshot', 'latch_detail.png')
plt.savefig(out, dpi=130, facecolor=BG)
print('wrote', out)
