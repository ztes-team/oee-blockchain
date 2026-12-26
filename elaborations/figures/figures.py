"""The four figures of the paper, drawn from the model and, for the fourth, from stored results.

    python elaborations/figures/figures.py            # writes the English figures beside this file
    python elaborations/figures/figures.py --lang sr  # the Serbian labels of the manuscript
    python elaborations/figures/figures.py --png      # PNG files at 300 dpi beside the SVG ones
    python elaborations/figures/figures.py --data     # prints the numbers the figures show, draws nothing

Figure 1: two histories with the same outcome and different bases (§1.1).
Figure 2: the method: how the verifier gets from the extract to Q and to B, and how the results were
          obtained and checked (§3).
Figure 3: the boundaries M and N of the actual cut in the example with a control stream, and the confirmations that
          fix the history from direct and from auxiliary sources (Theorem 3).
Figure 4: how many minimum first evidence sets for Q give each total cost, for a = b = d = 5:
          direct sources (Proposition 9) and two sets of costs with auxiliary sources (Theorem 7).

The numbers of Figure 3 are computed here from the order; those of Figure 4 are read from the tables of
the supplement (checks/supplement-v1.25/skupovi). Drawing needs Matplotlib; --data does not.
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
    "en": {
        "h": ["History 1", "History 2"], "G": "change of\nrule d1 → d2", "D": "instruction\nfor 30",
        "same": "Outcome: accepted, balance 40 → 10", "g1": "Basis: d2, the payee’s\nsignature was required",
        "g2": "Basis: d1, the payee’s\nsignature was not required", "ask": "The extract shows the contents of both events. One comparison distinguishes the histories: G < D or D < G.",
        "ma": "(a) What the verifier receives and what it establishes",
        "issuer": "Issuer", "issuer2": "has the record,\nknows order $h_0$", "verifier": "Verifier", "verifier2": "knows only what\nit has received",
        "run": "the criterion evaluates\na proposal: D", "possible": "every history in $\\mathcal{H}$\nis possible", "q": "Q = (g, F)\nestablished",
        "bb": "basis B\nestablished", "m1": "extract:\nstreams and P", "m2": "first evidence set S:\na comparisons", "m3": "request\nfor B",
        "m4": "supplement:\nr(S) comparisons", "total": "total cost K(S) = a + r(S)",
        "mb": "(b) How the results were obtained and checked",
        "steps": [("1  Model", "definitions and\nassumptions H1–H5", "§3"), ("2  Proofs", "theorems for every\nfinite order", "§§4.1–4.3, App. A"),
                  ("3  Enumeration", "small cases,\nseparate programs", "§4.6, App. B"), ("4  Execution", "ZTES Minimal,\nprescribed orders", "§§4.6–4.8"),
                  ("5  Real ledger", "Hyperledger Fabric,\nfrom its blocks", "§4.9")],
        "back": "in steps 4 and 5, expected values are written before the program; a deviation leads back to the model or the program",
        "lanes": ["Rule", "Control", "Consent"], "cut": "decision D",
        "p1": "(a) Direct sources: four comparisons", "p2": "(b) Control stream allowed: two comparisons",
        "M": "M: last required events before D", "N": "N: first required events after D",
        "conf": "confirmed comparison with D", "known": "order known from the extract",
        "x": "Total cost K(S)", "y": "Minimum first evidence sets",
        "t": ["(a) Direct sources:\nevery cost, {0} evidence sets", "(b) Auxiliary sources, E = {{0, …, 5}}:\nevery cost, {0} evidence sets",
              "(c) Auxiliary sources, E = {{0, 2, 5}}:\ngaps, {0} evidence sets"], "none": "none",
    },
    "sr": {
        "h": ["Istorija 1", "Istorija 2"], "G": "promena\npravila d1 → d2", "D": "nalog od 30",
        "same": "Ishod: prihvaćen, saldo 40 → 10", "g1": "Osnov: d2, potpis primaoca\nbio je obavezan",
        "g2": "Osnov: d1, potpis primaoca\nnije bio obavezan", "ask": "Izvod pokazuje sadržaj obe pojave. Istorije razlikuje jedno poređenje: G < D ili D < G.",
        "ma": "(a) Šta proveravač dobija i šta utvrđuje",
        "issuer": "Izdavalac", "issuer2": "ima ceo zapis,\nzna red $h_0$", "verifier": "Proveravač", "verifier2": "zna samo ono\nšto je primio",
        "run": "kriterijum ocenjuje\npredlog agenta: D", "possible": "moguće su sve\nistorije iz $\\mathcal{H}$", "q": "utvrđeno\nQ = (g, F)",
        "bb": "utvrđen\nosnov B", "m1": "izvod:\ntokovi i P", "m2": "prvi dokaz S:\na poređenja", "m3": "zahtev\nza B",
        "m4": "dopuna:\nr(S) poređenja", "total": "ukupna cena K(S) = a + r(S)",
        "mb": "(b) Kako su rezultati dobijeni i provereni",
        "steps": [("1  Model", "definicije i\npretpostavke H1–H5", "§3"), ("2  Dokazi", "teoreme za svaki\nkonačan poredak", "§§4.1–4.3, Dodatak A"),
                  ("3  Nabrajanje", "mali slučajevi,\nzasebni programi", "§4.6, Dodatak B"), ("4  Izvršavanje", "ZTES Minimal,\nzadati redosledi", "§§4.6–4.8"),
                  ("5  Stvarna knjiga", "Hyperledger Fabric,\niz njegovih blokova", "§4.9")],
        "back": "u koracima 4 i 5 očekivane vrednosti zapisuju se pre programa; odstupanje vraća na model ili na program",
        "lanes": ["Pravilo", "Kontrola", "Saglasnost"], "cut": "odluka D",
        "p1": "(a) Neposredni izvori: četiri poređenja", "p2": "(b) Priznat kontrolni tok: dva poređenja",
        "M": "M: poslednje potrebne pojave pre D", "N": "N: prve potrebne pojave posle D",
        "conf": "potvrđeno poređenje sa D", "known": "red poznat iz izvoda",
        "x": "Ukupna cena K(S)", "y": "Broj najkraćih prvih dokaza",
        "t": ["(a) Neposredni izvori:\nsvaka cena, {0} dokaza", "(b) Pomoćni izvori, E = {{0, …, 5}}:\nsvaka cena, {0} dokaza",
              "(c) Pomoćni izvori, E = {{0, 2, 5}}:\npraznine, {0} dokaza"], "none": "nema",
    },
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


# ---------------------------------------------------------------- the stored numbers of Figure 4
def rows(name):
    with open(SETS / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def histogram(cell):
    """'0:1 1:5 2:10' -> {0: 1, 1: 5, 2: 10}"""
    return {int(k): int(v) for k, v in (pair.split(":") for pair in cell.split())}


def sets_of_costs():
    """Total cost -> number of minimum first evidence sets, for a = b = d = 5."""
    chain = next(r for r in rows("lanci.csv") if (r["U"], r["b"]) == ("5", "5"))
    shift = int(chain["a"])
    out = [{shift + r: n for r, n in histogram(chain["histogram"]).items()}]
    for want in ("0 1 2 3 4 5", "0 2 5"):
        r = next(r for r in rows("pomocni.csv") if (r["a"], r["b"], r["d"], r["E"]) == ("5", "5", "5", want))
        out.append({int(r["a"]) + k: n for k, n in histogram(r["r_counts"]).items()})
    return out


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


def box(ax, x, y, w, h, face="#f3f4f6", edge="none", lw=1.0):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x + 0.05, y + 0.05), w - 0.1, h - 0.1, boxstyle="round,pad=0.05", facecolor=face,
                                edgecolor=edge, linewidth=lw, zorder=2))


def figure2(plt, t):
    W, H = 6.6, 3.78
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, W), ylim=(0, H), aspect="equal")
    ax.axis("off")
    small = dict(ha="center", va="center", fontsize=8, linespacing=1.2, zorder=4)
    # (a) the exchange between the issuer and the verifier
    ax.text(0.05, H - 0.14, t["ma"], fontsize=9, fontweight="bold", va="center")
    top, low, bh = 3.14, 1.92, 0.48
    for y, name, what in ((top, "issuer", "issuer2"), (low, "verifier", "verifier2")):
        ax.plot([1.02, W - 0.05], [y, y], color=LINE, lw=1.2, zorder=1)
        ax.text(0.05, y + 0.18, t[name], fontsize=9, fontweight="bold", va="center")
        ax.text(0.05, y - 0.11, t[what], fontsize=8, va="center", color=SOFT, linespacing=1.15)
    box(ax, 1.05, top - bh / 2, 1.2, bh)
    ax.text(1.65, top, t["run"], **small)
    for x, key, w in ((2.2, "possible", 1.06), (3.62, "q", 0.96), (6.02, "bb", 0.96)):
        box(ax, x, low - bh / 2, w if x < 6 else W - 0.05 - x + 0.42, bh) if x < 6 else box(ax, W - 1.0, low - bh / 2, 0.95, bh)
        ax.text(x + w / 2 if x < 6 else W - 0.525, low, t[key], **small)
    # the messages, numbered in time from left to right
    for x, key, down in ((2.73, "m1", True), (4.1, "m2", True), (4.95, "m3", False), (W - 0.525, "m4", True)):
        start, end = ((x, top), (x, low + bh / 2)) if down else ((x, low), (x, top))
        ax.annotate("", xy=end, xytext=start, zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=BLUE if down else ORANGE, lw=1.8, shrinkA=0, shrinkB=1,
                                    mutation_scale=11))
        ax.text(x - 0.07, (top + low + bh / 2) / 2, t[key], ha="right", va="center", fontsize=8, linespacing=1.2)
    ax.text(W - 0.05, low - 0.42, t["total"], ha="right", va="center", fontsize=8.5, fontweight="bold")
    # (b) the five steps of the method
    ax.text(0.05, 1.24, t["mb"], fontsize=9, fontweight="bold", va="center")
    gap, w, y, h = 0.13, (W - 0.1 - 4 * 0.13) / 5, 0.3, 0.8
    for i, (name, what, where) in enumerate(t["steps"]):
        x = 0.05 + i * (w + gap)
        box(ax, x, y, w, h)
        ax.text(x + 0.09, y + h - 0.15, name, fontsize=8.5, fontweight="bold", va="center", zorder=4)
        ax.text(x + 0.09, y + h - 0.40, what, fontsize=7.6, va="center", linespacing=1.15, zorder=4)
        ax.text(x + 0.09, y + 0.12, where, fontsize=7.4, va="center", color=SOFT, zorder=4)
        if i:
            ax.annotate("", xy=(x + 0.01, y + h / 2), xytext=(x - gap - 0.01, y + h / 2), zorder=3,
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, shrinkA=0, shrinkB=0, mutation_scale=9))
    ax.text(W / 2, 0.12, t["back"], ha="center", va="center", fontsize=8, color=SOFT)
    return fig


def figure3(plt, t):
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


def figure4(plt, t):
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lang", choices=sorted(TEXT), default="en")
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--png", action="store_true", help="write PNG files as well")
    ap.add_argument("--data", action="store_true", help="print the numbers and draw nothing")
    args = ap.parse_args(argv)
    if args.data:
        print(json.dumps({"figure 3": boundaries(), "figure 4": sets_of_costs()}, indent=2))
        return 0
    plt = setup()
    args.out.mkdir(parents=True, exist_ok=True)
    names = ("two-histories", "method", "boundaries", "sets-of-costs")
    for k, (draw, name) in enumerate(zip((figure1, figure2, figure3, figure4), names), 1):
        fig = draw(plt, TEXT[args.lang])
        stem = f"figure-{k}-{name}" + ("" if args.lang == "en" else f"-{args.lang}")
        fig.savefig(args.out / f"{stem}.svg", metadata={"Date": None})
        if args.png:
            fig.savefig(args.out / f"{stem}.png", dpi=300)
        plt.close(fig)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
