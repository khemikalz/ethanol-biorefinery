import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(
    globals().get("__file__", "x"))))
from _figstyle import (apply_figure_style, check_figure, panel_letter,
                       goodness_arrow, set_frame)
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

W, PT = 7.2, 7
apply_figure_style(sizes=(9, 8, PT))
plt.rcParams["savefig.bbox"] = "standard"
fig, ax = plt.subplots(figsize=(W, 3.3))
fig.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
ax.set_xlim(0, 200); ax.set_ylim(0, 100); ax.axis("off")

INK, BL, RD, GY = "#1A1A1A", "#1F4E99", "#C44E52", "#6B6B6B"
BW, BH = 21.0, 13.0

def box(x, y, label, color=INK, w=BW, h=BH):
    ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h,
                 boxstyle="round,pad=0,rounding_size=1.6",
                 fill=False, ec=color, lw=1.0))
    ax.text(x, y, label, ha="center", va="center", fontsize=PT, color=INK,
            linespacing=1.25)
    return x, y

def arrow(x0, y0, x1, y1, color=INK, label=None, lx=None, ly=None, va="bottom"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0.9,
                                shrinkA=0, shrinkB=0))
    if label:
        ax.text(lx if lx is not None else (x0 + x1)/2,
                ly if ly is not None else max(y0, y1) + 1.2,
                label, ha="center", va=va, fontsize=PT, color=color,
                linespacing=1.2)

# ---- main train, top row
Y = 72
xs = [16, 51, 86, 121, 156, 185]
box(xs[0], Y, "Receiving\nand milling")
box(xs[1], Y, "Slurry and\nliquefaction\n85 \u00b0C")
box(xs[2], Y, "Fermentation\n32 \u00b0C, 55 h")
box(xs[3], Y, "Beer column\n14 trays")
box(xs[4], Y, "Rectifier\n20 trays")
box(xs[5], Y, "Molecular\nsieve 3A", w=17)

for a, b in zip(xs[:-1], xs[1:]):
    wa = 17.0 if b == xs[-1] else BW
    arrow(a + BW/2, Y, b - wa/2, Y)
ax.text((xs[0]+xs[1])/2, Y + 7.0, "1,364 t/day corn", ha="center", fontsize=PT, color=GY)
ax.text((xs[1]+xs[2])/2, Y + 7.0, "153 m\u00b3/hr mash", ha="center", fontsize=PT, color=GY)
ax.text((xs[2]+xs[3])/2, Y + 7.0, "159 t/hr beer\n11.7 wt % EtOH", ha="center",
        fontsize=PT, color=GY, linespacing=1.2)
ax.text((xs[3]+xs[4])/2, Y + 7.0, "45 wt %", ha="center", fontsize=PT, color=GY)
ax.text((xs[4]+xs[5])/2, Y + 7.0, "91 wt %", ha="center", fontsize=PT, color=GY)

# product out
arrow(xs[5] + 8.5, Y, 198, Y)
ax.text(198, Y - 9.0, "99.5 wt %\n50 MM gal/yr", ha="right", va="top",
        fontsize=PT, color=INK, linespacing=1.2)

# CO2 up
arrow(xs[2], Y + BH/2, xs[2], Y + BH/2 + 9, color=BL)
ax.text(xs[2] + 1.5, Y + BH/2 + 9.8, "CO\u2082  144,298 t/yr\n(biogenic, near pure)",
        ha="center", va="bottom", fontsize=PT, color=BL, linespacing=1.2)

# fermenter cooling
# The label sits LEFT of its arrow: centred under the arrow's tail it was
# crossed by the arrow itself.
ax.text(xs[2] - 14.5, Y - 11.0, "5,993 kW\ncooling", ha="right", va="center",
        fontsize=PT, color=BL, linespacing=1.2)
arrow(xs[2] - 13.0, Y - 13.0, xs[2] - 4.0, Y - BH/2, color=BL)

# ---- co-product train, bottom row
Y2 = 22
bx = [121, 86, 51, 16]
box(bx[0], Y2, "Decanter\ncentrifuge")
box(bx[1], Y2, "Evaporators\n4 effect")
box(bx[2], Y2, "Oil\nseparation")
box(bx[3], Y2, "Rotary dryer")

arrow(xs[3], Y - BH/2, bx[0], Y2 + BH/2)
ax.text(bx[0] + 2.0, (Y + Y2)/2, "whole stillage", ha="left", va="center",
        fontsize=PT, color=GY)
for a, b in zip(bx[:-1], bx[1:]):
    arrow(a - BW/2, Y2, b + BW/2, Y2)
ax.text((bx[0]+bx[1])/2, Y2 - 6.0, "thin stillage", ha="center", va="top",
        fontsize=PT, color=GY)
ax.text((bx[1]+bx[2])/2, Y2 - 6.0, "syrup", ha="center", va="top",
        fontsize=PT, color=GY)
ax.text((bx[2]+bx[3])/2, Y2 - 6.0, "+ wet cake", ha="center", va="top",
        fontsize=PT, color=GY)

# wet cake bypass
ax.plot([bx[0], bx[0]], [Y2 - BH/2, 4], color=INK, lw=0.9)
ax.plot([bx[0], bx[3]], [4, 4], color=INK, lw=0.9)
arrow(bx[3], 4, bx[3], Y2 - BH/2)

arrow(bx[2], Y2 + BH/2, bx[2], Y2 + BH/2 + 9, color=RD)
ax.text(bx[2], Y2 + BH/2 + 9.8, "corn oil", ha="center", va="bottom",
        fontsize=PT, color=RD)
arrow(bx[3] - BW/2, Y2, 2, Y2)
# Clear of the dryer block: at +3.0 it sat on the block's top-left corner.
ax.text(2, Y2 + BH/2 + 1.5, "DDGS", ha="left", va="bottom", fontsize=PT, color=INK)

# utility note
# The full utility note used to sit on the drawing and collided with whichever
# stream label it was moved next to. It is in the report's caption instead.
ax.text(199, 98, "steam 31,155 kW + 8,245 kW;  dryer DIRECTLY FIRED 19,051 kW",
        ha="right", va="top", fontsize=PT, color=GY, style="italic")

fig.savefig("plant_bfd.png", dpi=400)
check_figure(fig, "plant_bfd.png", final_width_in=W, min_pt=PT, bbox_inches=None)
plt.close(fig)
print("done")
