"""Shared plotting functions and GUI color definitions."""

import math

# Background colors
BG = "#0c1422"
PANEL = "#142235"
FIELD = "#21354e"

# Text colors
INK = "#eef5ff"
MUTED = "#afc1d9"

# Graph colors
BLUE = "#65b5ff"
MINT = "#4adac0"
GOLD = "#ffc36a"

def plot(fig, title, cutoff, rows, reading):
    fig.clear()
    fig.suptitle(title, color=INK, fontsize=13)
    axes = fig.subplots(2, 1, sharex=True)
    for index, (ax, label, color) in enumerate(zip(axes, ["Gain (dB)", "Phase (°)"], [BLUE, MINT]), 1):
        ax.set_facecolor(BG)
        ax.set_ylabel(label, color=INK)
        ax.tick_params(colors=MUTED)
        for spine in ax.spines.values():
            spine.set_color(FIELD)
        ax.grid(True, which="both", color=FIELD, alpha=0.6)
        ax.semilogx([row[0] for row in rows], [row[index] for row in rows], color=color, lw=2.3)
        ax.axvline(cutoff, color=GOLD, ls="--", label=f"Cutoff  {cutoff:,.6g} Hz")
        if index == 1:
            ax.axhline(-10 * math.log10(2), color=MUTED, ls=":")
        if rows[0][0] <= reading[0] <= rows[-1][0]:
            ax.scatter(reading[0], reading[index], color=INK, edgecolor=BG, s=55, zorder=4)
    axes[0].legend(facecolor=PANEL, edgecolor=FIELD, labelcolor=INK, loc="lower center")
    axes[1].set_xlabel("Frequency (Hz)", color=INK)



