"""Notebook figure style: warm paper, navy ink, a small categorical palette."""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

PALETTE = {
    "navy": "#1B3A4B",
    "ink": "#243038",
    "teal": "#2A9D8F",
    "sand": "#E9C46A",
    "coral": "#E76F51",
    "slate": "#5C6B73",
    "paper": "#F7F4EF",
    "grid": "#E4DDD2",
    "blue": "#3D5A80",
    "sage": "#81B29A",
    "lavender": "#9B8EC4",
}

SERIES = [
    PALETTE["teal"],
    PALETTE["coral"],
    PALETTE["blue"],
    PALETTE["sand"],
    PALETTE["sage"],
    PALETTE["lavender"],
    PALETTE["navy"],
    PALETTE["slate"],
]


def apply_style() -> None:
    mpl.rcParams.update(
        {
            "figure.facecolor": PALETTE["paper"],
            "axes.facecolor": PALETTE["paper"],
            "savefig.facecolor": PALETTE["paper"],
            "axes.edgecolor": PALETTE["navy"],
            "axes.labelcolor": PALETTE["ink"],
            "axes.titlecolor": PALETTE["navy"],
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": PALETTE["grid"],
            "grid.linewidth": 0.8,
            "xtick.color": PALETTE["slate"],
            "ytick.color": PALETTE["slate"],
            "text.color": PALETTE["ink"],
            "font.size": 11,
            "font.family": "DejaVu Sans",
            "legend.frameon": False,
            "legend.fontsize": 9,
            "lines.linewidth": 1.8,
            "axes.prop_cycle": mpl.cycler(color=SERIES),
            "figure.dpi": 120,
            "savefig.dpi": 160,
            "savefig.bbox": "tight",
        }
    )
    plt.rcParams["axes.axisbelow"] = True
