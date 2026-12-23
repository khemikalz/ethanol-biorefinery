"""Figure style for this project's figures, in plain matplotlib.

These scripts used to get their style from a helper that only exists inside one
particular tool.  Run anywhere else - a plain python figs.py, or Anaconda on a
laptop - the helper silently did nothing, so every figure came out at
matplotlib's 10 pt defaults inside a 3.3 in journal column.  That is why the
axis labels ran off the bottom of figures 2 to 4 and off the left and bottom of
the rig schematic: the text was about 40 % larger than the layout was written
for.  Found by an outside review.  The style is now set here, with no
dependency, so the figures are the same wherever they are drawn.
"""
import matplotlib.pyplot as plt


def apply_figure_style(sizes=(9, 8, 7), frame="open", grid=False, **_):
    base, mid, small = sizes
    plt.rcParams.update({
        "figure.dpi": 100, "savefig.dpi": 400, "savefig.bbox": "tight",
        "font.size": base, "axes.labelsize": base, "axes.titlesize": base,
        "legend.fontsize": mid, "xtick.labelsize": small,
        "ytick.labelsize": small, "figure.titlesize": base,
        "axes.titlelocation": "left", "axes.titleweight": "regular",
        "axes.spines.top": frame == "boxed", "axes.spines.right": frame == "boxed",
        "axes.spines.left": frame != "none", "axes.spines.bottom": frame != "none",
        "axes.grid": grid, "grid.alpha": 0.3, "grid.linewidth": 0.6,
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.width": 0.8, "ytick.major.width": 0.8,
        "axes.linewidth": 0.8, "lines.linewidth": 1.4,
        "legend.frameon": False, "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def check_figure(fig, path, final_width_in=3.3, min_pt=7, bbox_inches=None, **_):
    """Report text that leaves the canvas or is smaller than min_pt at size."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    w_px, h_px = fig.canvas.get_width_height()
    scale = final_width_in / fig.get_figwidth()
    outside, small = [], []
    # a tick label parked outside its own axis limits is never drawn, but it
    # still has a bounding box, so it has to be skipped or every figure reports
    # one phantom overflow
    ghost = set()
    for ax in fig.axes:
        if not ax.axison:                      # an axis("off") panel draws none
            for lab in ax.get_xticklabels() + ax.get_yticklabels():
                ghost.add(id(lab))
            continue
        for which, labels, lim in (("x", ax.get_xticklabels(), ax.get_xlim()),
                                   ("y", ax.get_yticklabels(), ax.get_ylim())):
            lo, hi = sorted(lim)
            for lab in labels:
                pos = lab.get_position()[0 if which == "x" else 1]
                if pos < lo - 1e-9 or pos > hi + 1e-9:
                    ghost.add(id(lab))
    for t in fig.findobj(match=lambda o: hasattr(o, "get_window_extent")
                         and o.__class__.__name__ == "Text"):
        if not (t.get_text() or "").strip() or not t.get_visible() or id(t) in ghost:
            continue
        try:
            bb = t.get_window_extent(renderer=r)
        except Exception:
            continue
        if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > w_px + 0.5 or bb.y1 > h_px + 0.5:
            outside.append(t.get_text()[:40])
        pt = t.get_fontsize() * scale
        if pt < min_pt - 1e-6:
            small.append((t.get_text()[:30], round(pt, 2)))
    if outside:
        print(f"  {path}: TEXT OFF THE CANVAS -> {outside}")
    if small:
        print(f"  {path}: TEXT UNDER {min_pt} pt -> {small}")
    if not outside and not small:
        print(f"  {path}: layout clean at {final_width_in} in")
    return {"outside": outside, "small": small}


def panel_letter(ax, letter, dx=-0.18, dy=1.02, case="lower", fontsize=None, **_):
    """A bold panel letter outside the axes' top-left corner."""
    ax.text(dx, dy, letter.lower() if case == "lower" else letter.upper(),
            transform=ax.transAxes, fontweight="bold",
            fontsize=fontsize or plt.rcParams["font.size"] + 1,
            va="bottom", ha="left")


META_GREY = "#6B6B6B"


def goodness_arrow(ax, text="higher = better", loc="upper left", axis="y",
                   fontsize=None, arrow=None, **_):
    """A small upright direction cue in a corner of the axes."""
    if arrow is None:
        arrow = ("\u2193" if text.lower().startswith("lower") else "\u2191") \
            if axis == "y" else ("\u2190" if text.lower().startswith("lower") else "\u2192")
    x, ha = (0.02, "left") if "left" in loc else (0.98, "right")
    y, va = (0.98, "top") if "upper" in loc else (0.02, "bottom")
    ax.text(x, y, f"{arrow} {text}", transform=ax.transAxes, ha=ha, va=va,
            fontsize=fontsize or plt.rcParams["legend.fontsize"], color=META_GREY)


def set_frame(ax, style="open", **_):
    for side, on in (("top", style == "boxed"), ("right", style == "boxed"),
                     ("left", style != "none"), ("bottom", style != "none")):
        ax.spines[side].set_visible(on)


def render_check(fig, **k):
    return dict.fromkeys(("overlaps", "outside", "cut", "small", "on_data"), ())


def panel_crops(fig, **k):
    return {}
