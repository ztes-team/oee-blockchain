"""The four figures of the article, drawn from the model and, for the third, from stored results.

    python elaborations/figures/figures.py            # writes the figures beside this file
    python elaborations/figures/figures.py --png      # PNG files at 300 dpi beside the SVG ones
    python elaborations/figures/figures.py --data     # prints the numbers the figures show, draws nothing

Figure 1: the same debit before and after a rule change (section 1.1).
Figure 2: the boundaries M and N in the example with a control stream, and the minimum certificates for B from
          direct and from all sources (section 5.2, Theorem 3).
Figure 3: shortest initial messages by total cost for a = b = d = 5: direct sources (Proposition 9) and two sets
          of costs with auxiliary sources (section 7.7).
Figure 4: why the excess three disappears at a = b = d = 5: two cycles and one added event (Theorem 7″(c),
          Appendix A.7.4).

Figure 2 is computed here from the order and Figure 4 from all 20,349 messages of five signs on its 21 data events.
Figure 3 is read from the tables of the supplement (checks/supplement-v1.25/skupovi). Drawing needs Matplotlib;
--data does not.
"""
import argparse
import csv
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETS = HERE.parents[1] / "checks" / "supplement-v1.25" / "skupovi"

INK, SOFT, LINE = "#191919", "#5c5c5c", "#c9c9c9"
BLUE, ORANGE = "#257de0", "#f47230"          # validated pair: before D, after D

TEXT = {
    "h": ["History 1", "History 2"], "G": "change of\nrule d1 → d2", "D": "instruction\nfor 30",
    "same": "Verdict: accepted, balance 40 → 10", "g1": "Basis: d2, the payee’s\nsignature was required",
    "g2": "Basis: d1, the payee’s\nsignature was not required", "ask": "The extract shows the contents of both events. One comparison distinguishes the histories: G < D or D < G.",
    "lanes": ["Rule", "Control", "Consent"], "cut": "decision D",
    "p1": "(a) Direct sources: four comparisons", "p2": "(b) Control stream allowed: two comparisons",
    "M": "M: last required events before D", "N": "N: first required events after D",
    "conf": "confirmed comparison with D", "known": "order known from the extract",
    "x": "Total cost K(S)", "y": "Shortest initial messages",
    "t": ["(a) Direct sources:\nevery cost, {0} messages", "(b) Auxiliary sources, E = {{0, …, 5}}:\nevery cost, {0} messages",
          "(c) Auxiliary sources, E = {{0, 2, 5}}:\ngaps, {0} messages"], "none": "none",
    "c1": "(a) Two cycles and one added event", "c2": "(b) The four pairs of sides",
    "c3": ["4-cycle", "6-cycle", "Excess", "e forced by"], "c4": {"10": "first cycle", "01": "second cycle", "11": "both cycles", "00": "neither"},
}

# ---------------------------------------------------------------- the example with a control stream
REVOKE = "Ā"          # the revocation of consent; B in the programs and tables of the elaborations
EDGES = [("G", "X"), ("A", "X"), ("X", "Y"), ("Y", "H"), ("Y", REVOKE)]
CUT, REQUIRED = {"G", "A", "X"}, {"G", "H", "A", REVOKE}


def closure(edges):
    rel = set(edges)
    while True:
        new = {(a, d) for a, b in rel for c, d in rel if b == c} - rel
        if not new:
            return rel
        rel |= new


def boundaries():
    """M and N of Theorem 3, and the minimum confirmations from direct and from all sources."""
    rel = closure(EDGES)
    events = {e for pair in EDGES for e in pair}
    before, after = REQUIRED & CUT, REQUIRED - CUT
    m = {x for x in before if not any((x, y) in rel for y in before)}
    n = {x for x in after if not any((y, x) in rel for y in after)}

    def covered(s):
        return (all(x in s or any((x, y) in rel for y in s & CUT) for x in m)
                and all(x in s or any((y, x) in rel for y in s - CUT) for x in n))

    def least(sources):
        for k in range(len(sources) + 1):
            hits = [set(c) for c in combinations(sorted(sources), k) if covered(set(c))]
            if hits:
                return k, sorted("".join(sorted(h)) for h in hits)
    return {"M": sorted(m), "N": sorted(n), "direct": least(REQUIRED), "all": least(events)}


# ---------------------------------------------------------------- the stored numbers of Figure 3
def rows(name):
    with open(SETS / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def histogram(cell):
    """'0:1 1:5 2:10' -> {0: 1, 1: 5, 2: 10}"""
    return {int(k): int(v) for k, v in (pair.split(":") for pair in cell.split())}


def sets_of_costs():
    """Total cost -> number of shortest initial messages, for a = b = d = 5."""
    chain = next(r for r in rows("lanci.csv") if (r["U"], r["b"]) == ("5", "5"))
    shift = int(chain["a"])
    out = [{shift + r: n for r, n in histogram(chain["histogram"]).items()}]
    for want in ("0 1 2 3 4 5", "0 2 5"):
        r = next(r for r in rows("pomocni.csv") if (r["a"], r["b"], r["d"], r["E"]) == ("5", "5", "5", want))
        out.append({int(r["a"]) + k: n for k, n in histogram(r["r_counts"]).items()})
    return out


# ---------------------------------------------------------------- the two cycles of Figure 4
CYCLES = (2, 3)       # the half-lengths; x and y alternate, and each edge is a required event below its two endpoints


def two_cycles():
    """All minimum certificates for Q = 'every edge event and e precede D'; B also requires every y."""
    below = {}
    edges = []
    for c, s in enumerate(CYCLES, 1):
        for i in range(s):
            edges += [(f"y{c}{i}", f"x{c}{i}"), (f"y{c}{i}", f"x{c}{(i + 1) % s}")]
    edges.append(("x10", "y20"))                                          # the added event e
    for k, ends in enumerate(edges):
        below[f"e{k}"] = {k}
        for v in ends:
            below.setdefault(v, set()).add(k)
    everything, ys = set(range(len(edges))), {v for v in below if v[0] == "y"}
    names, b = sorted(below), sum(CYCLES)
    forces = {m: frozenset().union(*(below[v] for v in m)) for m in combinations(names, b)}
    messages = [m for m, f in forces.items() if f == everything]
    assert not any(set().union(*(below[v] for v in m)) == everything for m in combinations(names, b - 1))
    assert set().union(*(below[y] for y in ys)) == everything               # the y signs certify B, and each is needed
    pairs = {}
    for i in "XY":
        for j in "XY":
            m = [v for v in names if v[0] in "xy" and v[0] == (i if v[1] == "1" else j).lower()]
            pairs[i + j] = {"excess": sum(v[0] == "x" for v in m),
                            "e forced by": [int(any(len(edges) - 1 in below[v] for v in m if v[1] == c)) for c in "12"]}
    return {"data events": len(names), "excesses": sorted(len(set(m) - ys) for m in messages), "pairs": pairs}


# ---------------------------------------------------------------- drawing
def setup():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["TeX Gyre Heros", "Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 9, "text.color": INK, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT,
        "svg.fonttype": "path", "mathtext.fontset": "stix", "svg.hashsalt": "oee-blockchain", "savefig.facecolor": "white"})
    return plt


def node(ax, x, y, s, face, ink="white", r=0.17):
    from matplotlib.patches import Circle
    ax.add_patch(Circle((x, y), r, facecolor=face, edgecolor="white", linewidth=1.5, zorder=3))
    ax.text(x, y, s, ha="center", va="center", color=ink, fontsize=9.5, fontweight="bold", zorder=4)


def arrow(ax, a, b, color=LINE, lw=1.4, style="-", shrink=9, z=1):
    ax.annotate("", xy=b, xytext=a, zorder=z,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=style, shrinkA=shrink, shrinkB=shrink,
                                mutation_scale=9))


def figure1(plt, t):
    fig = plt.figure(figsize=(6.6, 2.3))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 6.6), ylim=(0, 2.3), aspect="equal")
    ax.axis("off")
    for k, (y, order) in enumerate(((1.95, "GD"), (1.02, "DG"))):
        ax.text(0.05, y, t["h"][k], fontsize=9.5, fontweight="bold", va="center")
        ax.annotate("", xy=(3.95, y), xytext=(0.95, y), arrowprops=dict(arrowstyle="-|>", color=LINE, lw=1.4))
        for x, e in zip((1.65, 3.05), order):
            node(ax, x, y, e, BLUE if e == "G" else INK)
            ax.text(x, y - 0.24, t[e], ha="center", va="top", fontsize=8, color=SOFT, linespacing=1.15)
        ax.text(4.25, y + 0.17, t["same"], fontsize=8.5, va="center")
        ax.text(4.25, y - 0.17, t["g1" if k == 0 else "g2"], fontsize=8.5, va="center", fontweight="bold",
                linespacing=1.25)
    ax.plot([0.05, 6.55], [0.36, 0.36], color=LINE, lw=0.8)
    ax.text(0.05, 0.17, t["ask"], fontsize=8.5, va="center")
    return fig


def figure2(plt, t):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.85))
    fig.subplots_adjust(left=0.085, right=0.995, top=0.88, bottom=0.17, wspace=0.05)
    b = boundaries()
    pos = {"G": (0.35, 2), "A": (0.35, 0), "X": (1.15, 1), "Y": (2.25, 1), "H": (3.05, 2), REVOKE: (3.05, 0)}
    d = 1.7
    for ax, title, chosen in ((axes[0], t["p1"], set(b["M"]) | set(b["N"])), (axes[1], t["p2"], set("XY"))):
        ax.set(xlim=(0, 3.4), ylim=(-0.45, 2.75), aspect="equal")
        ax.axis("off")
        ax.set_title(title, fontsize=9, loc="center", pad=1)
        ax.plot([d, d], [-0.42, 2.36], color=INK, lw=1.4, zorder=1)
        ax.text(d, 2.4, t["cut"], ha="center", va="bottom", fontsize=8)
        for a, c in EDGES:
            arrow(ax, pos[a], pos[c])
        for e, (x, y) in pos.items():
            side = BLUE if e in CUT else ORANGE
            if e in REQUIRED:
                node(ax, x, y, e, side, ink="white" if side == BLUE else INK)
            else:
                node(ax, x, y, e, "#e4e4e4", ink=INK)
            if e in chosen:
                start, end = ((x, y), (d, y)) if e in CUT else ((d, y), (x, y))
                off = 0.0 if e in REQUIRED else -0.36
                start, end = (start[0], start[1] + off), (end[0], end[1] + off)
                ax.annotate("", xy=end, xytext=start, zorder=2,
                            arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.9,
                                            shrinkA=9 if e in CUT and not off else 0,
                                            shrinkB=9 if e not in CUT and not off else 0, mutation_scale=10))
    for y, s in zip((2, 1, 0), t["lanes"]):
        axes[0].text(0.06, y, s, ha="right", va="center", fontsize=8, color=SOFT)
    from matplotlib.lines import Line2D
    keys = [Line2D([], [], marker="o", ls="", ms=8, mfc=BLUE, mec="white", label=t["M"]),
            Line2D([], [], marker="o", ls="", ms=8, mfc=ORANGE, mec="white", label=t["N"]),
            Line2D([], [], color=LINE, lw=1.6, label=t["known"]),
            Line2D([], [], color=INK, lw=1.9, label=t["conf"])]
    fig.legend(handles=keys, loc="lower center", ncol=2, frameon=False, fontsize=8, handlelength=2.2,
               columnspacing=2.4, bbox_to_anchor=(0.53, -0.01), labelspacing=0.35)
    return fig


def figure3(plt, t):
    data = sets_of_costs()
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.35), sharey=True)
    fig.subplots_adjust(left=0.075, right=0.995, top=0.80, bottom=0.175, wspace=0.09)
    for ax, h, title in zip(axes, data, t["t"]):
        xs = range(5, 11)
        ax.bar([x for x in xs if x in h], [h[x] for x in xs if x in h], width=0.62, color=BLUE, zorder=2)
        for x in xs:
            if x in h:
                ax.text(x, h[x] + 0.25, str(h[x]), ha="center", va="bottom", fontsize=8)
            else:
                ax.text(x, 0.25, t["none"], ha="center", va="bottom", fontsize=7.5, color=SOFT)
        ax.set(xlim=(4.4, 10.6), ylim=(0, 11.6), xticks=list(xs), yticks=[0, 5, 10])
        ax.set_title(title.format(sum(h.values())), fontsize=8.5, loc="left", pad=5, linespacing=1.25)
        ax.set_xlabel(t["x"], fontsize=8.5, labelpad=2)
        ax.tick_params(length=0, labelsize=8)
        ax.grid(axis="y", color="#ececec", lw=0.8, zorder=0)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(LINE)
    axes[0].set_ylabel(t["y"], fontsize=8.5)
    return fig


def figure4(plt, t):
    data = two_cycles()["pairs"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(6.6, 2.15), gridspec_kw={"width_ratios": [1.02, 1]})
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.03, wspace=0.09)
    left.set(xlim=(-0.22, 6.4), ylim=(-0.75, 2.75), aspect="equal", anchor="W")
    left.axis("off")
    four = {"y": [(1.0, 2.35), (1.0, 0.05)], "x": [(0.1, 1.2), (1.9, 1.2)]}
    six = {"y": [(3.6, 1.2), (5.3, 2.3), (5.3, 0.1)], "x": [(4.3, 2.3), (6.0, 1.2), (4.3, 0.1)]}
    links = [((0.1, 1.2), (1.0, 2.35)), ((1.0, 2.35), (1.9, 1.2)), ((1.9, 1.2), (1.0, 0.05)), ((1.0, 0.05), (0.1, 1.2)),
             ((3.6, 1.2), (4.3, 2.3)), ((4.3, 2.3), (5.3, 2.3)), ((5.3, 2.3), (6.0, 1.2)), ((6.0, 1.2), (5.3, 0.1)),
             ((5.3, 0.1), (4.3, 0.1)), ((4.3, 0.1), (3.6, 1.2))]
    for p, q in links:
        left.plot([p[0], q[0]], [p[1], q[1]], color=SOFT, lw=1.3, zorder=1)
    left.plot([1.9, 3.6], [1.2, 1.2], color=ORANGE, lw=2, ls=(0, (3, 1.6)), zorder=1)
    left.text(2.75, 1.33, "e", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
    for group in (four, six):
        for kind, places in group.items():
            for x, y in places:
                node(left, x, y, kind, BLUE if kind == "y" else "#e4e4e4", ink="white" if kind == "y" else INK, r=0.27)
    for x, s in ((1.0, t["c3"][0]), (4.8, t["c3"][1])):
        left.text(x, -0.58, s, ha="center", va="center", fontsize=8.5)
    right.set(xlim=(0, 4), ylim=(0, 5))
    right.axis("off")
    fig.text(0.01, 0.95, t["c1"], fontsize=9, va="center")
    fig.text(right.get_position().x0, 0.95, t["c2"], fontsize=9, va="center")
    at = (0.45, 1.25, 2.1, 3.2)
    for x, s in zip(at, t["c3"]):
        right.text(x, 4.5, s, ha="center", va="center", fontsize=8.5, color=SOFT)
    for k, pair in enumerate(sorted(data, key=lambda p: data[p]["excess"])):
        y, d = 3.5 - k, data[pair]
        who = "".join(map(str, d["e forced by"]))
        if who == "00":
            right.axhspan(y - 0.47, y + 0.47, color="#fdeee6", lw=0, zorder=0)
        for x, s in zip(at, (pair[0], pair[1], str(d["excess"]), t["c4"][who])):
            right.text(x, y, s, ha="center", va="center", fontsize=8.5, fontweight="bold" if who == "00" else "normal")
        right.plot([0, 4], [y + 0.5, y + 0.5], color=LINE, lw=0.8)
    return fig


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--png", action="store_true", help="write PNG files as well")
    ap.add_argument("--data", action="store_true", help="print the numbers and draw nothing")
    args = ap.parse_args(argv)
    if args.data:
        print(json.dumps({"figure 2": boundaries(), "figure 3": sets_of_costs(), "figure 4": two_cycles()}, indent=2))
        return 0
    plt = setup()
    args.out.mkdir(parents=True, exist_ok=True)
    names = ("two-histories", "boundaries", "sets-of-costs", "cycles")
    for k, (draw, name) in enumerate(zip((figure1, figure2, figure3, figure4), names), 1):
        fig = draw(plt, TEXT)
        stem = f"figure-{k}-{name}"
        fig.savefig(args.out / f"{stem}.svg", metadata={"Date": None})
        if args.png:
            fig.savefig(args.out / f"{stem}.png", dpi=300)
        plt.close(fig)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
