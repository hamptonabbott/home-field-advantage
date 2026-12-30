"""Chart drawing for the home-field advantage notebooks.

Each function draws one chart and returns the figure. `phone=True` draws a
narrower version with the same data, used on small screens at hamptonabbott.com.
The charts use the DM Sans font when it is installed and DejaVu Sans otherwise.
"""
import matplotlib.pyplot as plt
from matplotlib import font_manager

INK, MUTED, LINE = "#182822", "#53625B", "#D5D9D1"
GREEN, GREY, RED = "#145540", "#A9B5AD", "#953E29"

_installed = {f.name for f in font_manager.fontManager.ttflist}
FONT = "DM Sans" if "DM Sans" in _installed else "DejaVu Sans"


def _canvas(phone, y_title, x_title=None):
    """Blank chart with fixed margins (in pixels) and a small y-axis title on top."""
    width, height = (360, 340) if phone else (760, 430)
    left, right, top, bottom = (42, 18, 36, 30) if phone else (56, 28, 36, 34)
    bottom += 20 if x_title else 0
    size = 8.6 if phone else 10

    fig = plt.figure(figsize=(width / 100, height / 100), facecolor="white")
    ax = fig.add_axes([left / width, bottom / height,
                       (width - left - right) / width, (height - top - bottom) / height])
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=LINE, lw=0.8)
    ax.tick_params(length=0, pad=6, labelsize=size, labelcolor=MUTED, labelfontfamily=FONT)

    _label(ax, y_title, (0, 1), size, MUTED, xycoords="axes fraction",
           offset=(-24 if phone else -34, 11), ha="left")
    if x_title:
        _label(ax, x_title, (0.5, 0), size, MUTED, xycoords="axes fraction",
               offset=(0, -28 if phone else -31))
    return fig, ax, size


def _label(ax, text, xy, size, color=INK, offset=(0, 0), bold=False, **kwargs):
    style = {"ha": "center", "va": "center", "annotation_clip": False, **kwargs}
    ax.annotate(text, xy, xytext=offset, textcoords="offset points", fontsize=size,
                color=color, fontfamily=FONT, fontweight=600 if bold else 400, **style)


def _win_rate_axes(phone):
    fig, ax, size = _canvas(phone, "Home win rate")
    ax.set_xlim(1999.4, 2023.6)
    ax.set_ylim(48, 62.6)  # zoomed in: the rate never leaves this range
    ax.set_yticks([50, 55, 60], ["50%", "55%", "60%"])
    ax.set_xticks([2000, 2010, 2020] if phone else [2000, 2005, 2010, 2015, 2020])
    ax.axhline(50, color=INK, lw=1, zorder=1.5)
    _label(ax, "Even odds (50%)", (2000, 50), size, MUTED, offset=(0, -5), ha="left", va="top")
    return fig, ax, size


def home_win_trend(season_win, phone=False):
    """Home win rate for each season, with the highest and lowest seasons labeled."""
    rate = season_win.set_index("season")["home_win_rate"] * 100
    fig, ax, size = _win_rate_axes(phone)
    ax.plot(rate.index, rate, color=GREEN, lw=1.6 if phone else 2, zorder=3)
    for season, color, offset in ((rate.idxmax(), GREEN, 11), (rate.idxmin(), RED, -12)):
        ax.plot(season, rate[season], "o", ms=7, color=color, mec="white", mew=1.5, zorder=4)
        _label(ax, f"{rate[season]:.1f}% in {season}", (season, rate[season]), size,
               offset=(0, offset), bold=True)
    return fig


def rolling_average(season_win, phone=False):
    """Five-year rolling average drawn over the season-by-season rate."""
    data = season_win.set_index("season")
    rate, rolling = data["home_win_rate"] * 100, data["rolling_5yr"] * 100
    fig, ax, size = _win_rate_axes(phone)
    ax.plot(rate.index, rate, color=GREY, lw=1.2, zorder=2, label="Each season")
    ax.plot(rolling.index, rolling, color=GREEN, lw=2.2 if phone else 2.8, zorder=3,
            label="Five-year average")
    last = rolling.index[-1]
    ax.plot(last, rolling[last], "o", ms=7, color=GREEN, mec="white", mew=1.5, zorder=4)
    _label(ax, f"{rolling[last]:.1f}%", (last, rolling[last]), size, offset=(0, -12), bold=True)

    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1], loc="center right", frameon=False,
              bbox_to_anchor=(1, 1.055 if phone else 1.042), borderaxespad=0, borderpad=0,
              ncols=1 if phone else 2, labelcolor=INK, columnspacing=1.2, handletextpad=0.6,
              labelspacing=0.25, prop={"family": FONT, "size": size})
    return fig


def margin_distribution(home_margin, phone=False):
    """Games by winning margin: visitor wins on the left, home wins on the right.

    Bars cover three points each (1-3, 4-6, ...) and start on either side of zero,
    so no bar mixes home wins, visitor wins and ties. Ties are not drawn.
    """
    fig, ax, size = _canvas(phone, "Games", "Winning margin, points")
    for side, color, name in ((-1, GREY, "Visitors won"), (1, GREEN, "Home team won")):
        wins = home_margin[home_margin * side > 0].abs()
        bars = ((wins - 1) // 3).value_counts()
        ax.bar(side * (bars.index * 3 + 2), bars, width=2.55, color=color, zorder=2)
        x = side * (40 if phone else 36)
        _label(ax, name, (x, 640), size, bold=True)
        _label(ax, f"{len(wins):,} games", (x, 640), size, MUTED, offset=(0, -13))
    ax.set_xlim(-62, 62)
    ax.set_ylim(0, 800)
    ax.set_yticks([0, 250, 500, 750])
    ax.set_xticks([-40, -20, 0, 20, 40], ["40", "20", "0", "20", "40"])
    ax.axhline(0, color=INK, lw=1)
    return fig
