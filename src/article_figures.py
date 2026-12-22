"""Figures for the phase 6 research article: rig schematic plus standalone panels."""
import os, sys, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrow

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench_rig as B

try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/"
              "sci-core-figure-style/kernel.py", "rb").read(), globals())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = lambda **k: None
    check_figure = lambda *a, **k: None

W1C, PT = 3.3, 7          # one journal column

# ---------------------------------------------------------------- Figure 1
def schematic(path="fig1_rig.png"):
    apply_figure_style(sizes=(9, 8, 7))
    plt.rcParams["savefig.bbox"] = "standard"
    fig, ax = plt.subplots(figsize=(W1C, 3.1))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    ax.set_xlim(0, 100); ax.set_ylim(0, 88); ax.axis("off")
    GY, BL, RD = "#6B6B6B", "#1F4E99", "#C44E52"
    X0, X1, Y0, Y1 = 30, 64, 18, 54          # vessel

    ax.add_patch(Rectangle((X0, Y0), X1 - X0, Y1 - Y0, fill=False,
                           ec="#1A1A1A", lw=1.4))
    for y in (24, 32, 40, 48):               # insulation
        ax.plot([X0 - 1.9, X0 - 0.4], [y, y], color=GY, lw=2.2)
        ax.plot([X1 + 0.4, X1 + 1.9], [y, y], color=GY, lw=2.2)
    ax.plot([X0 + 4, X1 - 4], [50, 50], color="#4A7FD4", lw=1.0)   # water line

    # stirrer: shaft reaches the impeller
    ax.plot([45, 45], [27, 74], color="#1A1A1A", lw=1.2)
    ax.plot([40, 50], [27, 27], color="#1A1A1A", lw=2.2)
    ax.add_patch(Circle((45, 77), 3.4, fill=False, ec="#1A1A1A", lw=1.1))
    ax.text(45, 77, "M", ha="center", va="center", fontsize=PT)

    # cooling coil, clear of the shaft and the probe
    xs = np.linspace(X0 + 2, 56, 300)
    ax.plot(xs, 38 + 3.6 * np.sin((xs - X0 - 2) / 24 * 6 * np.pi), color=BL, lw=1.3)
    ax.annotate("", xy=(X0 + 2, 38), xytext=(17, 38),
                arrowprops=dict(arrowstyle="-|>", color=BL, lw=1.2))
    ax.annotate("", xy=(78, 38), xytext=(56, 38),
                arrowprops=dict(arrowstyle="-|>", color=BL, lw=1.2))

    # needle valve on a servo
    ax.plot([20, 24], [35, 41], color=BL, lw=1.1)
    ax.plot([20, 24], [41, 35], color=BL, lw=1.1)
    ax.plot([22, 22], [38, 44], color=BL, lw=0.9)
    ax.add_patch(Circle((22, 47), 3.1, fill=False, ec=BL, lw=1.0))
    ax.text(22, 47, "S", ha="center", va="center", fontsize=PT, color=BL)

    # heater
    ax.plot([36, 36], [21, 32], color=RD, lw=2.6)
    ax.plot([36, 36], [8, 21], color=RD, lw=1.0)
    ax.add_patch(Rectangle((29, 2), 14, 6, fill=False, ec=RD, lw=1.0))
    ax.text(36, 5, "SSR", ha="center", va="center", fontsize=PT, color=RD)

    # probe, reaching from the bubble into the liquid
    ax.plot([56, 56], [24, 58], color="#1A1A1A", lw=1.2)
    ax.add_patch(Circle((56, 63), 5.0, fill=False, ec="#1A1A1A", lw=1.0))
    ax.plot([51.2, 60.8], [63, 63], color="#1A1A1A", lw=0.7)
    ax.text(56, 64.6, "TIC", ha="center", va="center", fontsize=PT)
    ax.text(56, 61.4, "201", ha="center", va="center", fontsize=PT)

    # controller signal to the valve, routed clear of the shaft
    ax.plot([51.0, 51.0], [63, 70], color=BL, lw=0.9, ls=(0, (3, 2)))
    ax.plot([51.0, 22.0], [70, 70], color=BL, lw=0.9, ls=(0, (3, 2)))
    ax.plot([22.0, 22.0], [70, 50.2], color=BL, lw=0.9, ls=(0, (3, 2)))

    # every label outside the vessel
    ax.text(60, 77, "stirrer", fontsize=PT, va="center")
    ax.text(64, 70, "DS18B20, 10 bit", fontsize=PT, va="center")
    ax.text(31, 72.5, "0\u2013100 % valve", fontsize=PT, color=BL,
            ha="center", va="bottom")
    ax.text(16, 30, "cooling water bath\n22.6 or 28.2 \u00b0C", fontsize=PT,
            ha="center", va="top", color=BL)
    ax.text(84, 38, "drain", fontsize=PT, ha="center", va="center", color=BL)
    ax.text(70, 30, "3 m \u00d7 6.35 mm\nCu coil", fontsize=PT, va="center", color=BL)
    ax.text(44, 13.5, "975 mL water, 32.00 \u00b0C", ha="left", fontsize=PT)
    ax.text(46, 5, "250 W heater, PWM", fontsize=PT, va="center", color=RD)

    fig.savefig(path, dpi=400)
    check_figure(fig, path, final_width_in=W1C, min_pt=PT, bbox_inches=None)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- data
Y = {lab: B.run(am, bm) for lab, _, _, am, bm in B.CORNERS}
CTR = B.run(B.A_CT, B.B_CT)
ROWS, S_IAE, S_MX = B.error_budget()
EFF = B.effects(Y, "iae")
LIM, CLIM = B.msfe(S_IAE, B.N_CTR), B.msce(S_IAE, B.N_CTR)
K1 = float(np.mean([Y[r]["iae"] for r in Y]))


def fig_runs(path="fig2_runs.png"):
    apply_figure_style(sizes=(9, 8, 7))
    plt.rcParams["savefig.bbox"] = "standard"
    fig, ax = plt.subplots(figsize=(W1C, 2.5))
    fig.subplots_adjust(left=0.165, right=0.975, top=0.90, bottom=0.185)
    cols = {"(1)": "#6B6B6B", "a": "#B0B0B0", "b": "#C44E52", "ab": "#1F4E99"}
    names = {"(1)": "(1)  \u03bb=1\u03b8, 22.6 \u00b0C", "a": "a  \u03bb=5\u03b8, 22.6 \u00b0C",
             "b": "b  \u03bb=1\u03b8, 28.2 \u00b0C", "ab": "ab  \u03bb=5\u03b8, 28.2 \u00b0C"}
    for lab, _, _, am, bm in B.CORNERS:
        r = B.run(am, bm, trace=True)
        ax.plot(r["tr"][:, 0], r["tr"][:, 1], color=cols[lab],
                lw=1.5 if lab in ("b", "ab") else 1.0, label=names[lab])
    ax.axhline(B.T_SP, color="#6B6B6B", lw=0.7, ls=(0, (3, 2)))
    ax.set_xlabel("Time into run (min)")
    ax.set_ylabel("Tank temperature (\u00b0C)")
    ax.legend(loc="upper left", fontsize=6.5, ncol=1, handlelength=1.4)
    ax.margins(0.04)
    fig.savefig(path, dpi=400)
    check_figure(fig, path, final_width_in=W1C, min_pt=6.5, bbox_inches=None)
    plt.close(fig)
    return path


def fig_pareto(path="fig3_pareto.png"):
    apply_figure_style(sizes=(9, 8, 7))
    plt.rcParams["savefig.bbox"] = "standard"
    fig, ax = plt.subplots(figsize=(W1C, 1.9))
    fig.subplots_adjust(left=0.335, right=0.965, top=0.95, bottom=0.235)
    order = sorted(EFF, key=lambda t: abs(EFF[t]["E"]), reverse=True)
    lbl = {"A": "A  \u03bb/\u03b8", "B": "B  cooling water", "AB": "AB"}
    pos = np.arange(len(order))[::-1]
    for p, term in zip(pos, order):
        e = EFF[term]["E"]
        ax.barh(p, e, color="#C44E52" if e > 0 else "#1F4E99", height=0.58)
    ax.axvline(LIM, color="#6B6B6B", lw=1.0, ls=(0, (3, 2)))
    ax.text(LIM + 0.012, -0.70, "MSFE %.2f" % LIM, color="#6B6B6B", fontsize=6.5)
    ax.set_yticks(pos); ax.set_yticklabels([lbl[t] for t in order], fontsize=7)
    ax.set_xlabel("Effect on IAE (\u00b0C\u00b7min)")
    ax.set_ylim(-1.15, len(order) - 0.35); ax.margins(x=0.04)
    fig.savefig(path, dpi=400)
    check_figure(fig, path, final_width_in=W1C, min_pt=6.5, bbox_inches=None)
    plt.close(fig)
    return path


def fig_interaction(path="fig4_interaction.png"):
    apply_figure_style(sizes=(9, 8, 7))
    plt.rcParams["savefig.bbox"] = "standard"
    fig, ax = plt.subplots(figsize=(W1C, 2.3))
    fig.subplots_adjust(left=0.165, right=0.975, top=0.95, bottom=0.20)
    cm = CTR["iae"]
    ax.plot([-1, 1], [Y["(1)"]["iae"], Y["a"]["iae"]], color="#9C9C9C",
            lw=1.3, marker="o", ms=4)
    ax.plot([-1, 1], [Y["b"]["iae"], Y["ab"]["iae"]], color="#C44E52",
            lw=1.3, marker="o", ms=4)
    ax.text(1.06, Y["a"]["iae"], "22.6 \u00b0C", color="#6B6B6B", fontsize=7, va="center")
    ax.text(1.06, Y["ab"]["iae"], "28.2 \u00b0C", color="#C44E52", fontsize=7, va="center")
    ax.plot([0], [K1], marker="s", ms=6, mfc="none", mec="#7B2D8E", mew=1.4, ls="none")
    ax.errorbar([0], [cm], yerr=CLIM, fmt="D", ms=5, color="#1F4E99",
                ecolor="#1F4E99", elinewidth=1.0, capsize=3.0, ls="none")
    ax.annotate("", xy=(0, cm), xytext=(0, K1),
                arrowprops=dict(arrowstyle="<->", color="#6B6B6B", lw=0.8))
    ax.text(0.07, K1, "model %.2f" % K1, fontsize=6.5, color="#7B2D8E", va="bottom")
    ax.text(-0.07, cm, "centre runs %.2f" % cm, fontsize=6.5, color="#1F4E99",
            va="center", ha="right")
    ax.set_xticks([-1, 0, 1])
    ax.set_xlabel("Coded factor A  (\u03bb / \u03b8)")
    ax.set_ylabel("IAE (\u00b0C\u00b7min)")
    ax.set_xlim(-1.30, 1.45); ax.margins(y=0.16)
    fig.savefig(path, dpi=400)
    check_figure(fig, path, final_width_in=W1C, min_pt=6.5, bbox_inches=None)
    plt.close(fig)
    return path


if __name__ == "__main__":
    for f in (schematic, fig_runs, fig_pareto, fig_interaction):
        print(f())
    print("\nnumbers for the article")
    print("  tau %.2f s, theta %.3f s, ratio %.5f, compression %.1f, run %.2f min"
          % (B.TAU_B, B.TH_B, B.TH_B / B.TAU_B, B.COMP, B.RUN_S / 60))
    for lab, a_, b_, am, bm in B.CORNERS:
        r = Y[lab]
        print("  %-4s A%+d B%+d  Kc %7.2f  IAE %6.3f  peak %6.3f  sat %5.1f%%"
              % (lab, a_, b_, r["Kc"], r["iae"], r["mx"], r["sat"]))
    print("  centre Kc %7.2f  IAE %6.3f  peak %6.3f" % (CTR["Kc"], CTR["iae"], CTR["mx"]))
    print("  s(IAE) %.4f  MSFE %.4f  MSCE %.4f  curvature %.4f"
          % (S_IAE, LIM, CLIM, K1 - CTR["iae"]))
    for t in ("A", "B", "AB"):
        print("  effect %-3s %+.4f  %s" % (t, EFF[t]["E"],
              "significant" if abs(EFF[t]["E"]) > LIM else "not significant"))
    print("  error budget:")
    for nm, dx, di, dm, basis in ROWS:
        print("    %-26s %8.4f %9.4f  %s" % (nm, dx, di, basis))
