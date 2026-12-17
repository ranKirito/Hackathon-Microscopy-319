"""Rebuild the cost, error and coverage figure with the standard library."""

from html import escape
from math import log2

SPECS = {
    "AsCast": "As-cast",
    "Q980_0h_WC": "Water-quenched",
    "Q980_9h_AC": "Air-cooled",
}
METHODS = {
    "quick_mean": "Quick mean",
    "dinov2": "DINOv2",
    "unified": "Combined",
    "dinov3": "DINOv3",
    "long_all": "Long on all",
}
INK, TEAL, MID = "#102933", "#006967", "#445D67"


def plot(report, output):
    """Show MAE and total acquisition cost alongside the number of reports."""
    by_method = {
        (row["method"], row["specimen"]): row
        for row in report
        if row["panel"] == "shift2"
    }
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1470" height="840" viewBox="0 0 1470 840">',
        "<title>Error, dwell and coverage on 96 later NanoLab crops</title>",
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]
    put = parts.append

    def text(x, y, s, size=15, color=INK, bold=False, align="start"):
        weight = 700 if bold else 400
        put(
            f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(s))}</text>'
        )

    def line(x1, y1, x2, y2, color="#DCE5E7"):
        put(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" fill="none"/>')

    text(
        32,
        38,
        "KNOW WHEN TO STOP     /     3.19     /     HELIOS NANOLAB",
        15,
        TEAL,
        True,
    )
    text(
        32,
        84,
        "How often did each method report a measurement, and at what cost?",
        32,
        INK,
        True,
    )
    text(
        32,
        118,
        "Second shift check · 32 overlapping crops per specimen. Each point includes all 32 estimates, including those held for review.",
        18,
        MID,
    )
    for slot, (key, name) in enumerate(SPECS.items()):
        x0 = 32 + 477 * slot
        text(x0, 174, name, 23, INK, True)
        ax = x0 + 43

        def xx(x, left=ax):
            return left + 383 * log2(x / 10) / log2(40)

        def yy(y):
            return 465 - 257 * y / 9

        text(ax, 200, "All estimates, MAE (pp)", 14, MID)
        for val in (0, 2, 4, 6, 8):
            line(ax, yy(val), xx(400), yy(val))
            text(ax - 11, yy(val) + 5, val, 14, MID, align="end")
        for val in (10, 20, 40, 80, 160, 320):
            line(xx(val), 208, xx(val), 465)
            text(xx(val), 486, val, 14, MID, align="middle")
        line(ax, 465, xx(400), 465, MID)
        text(
            ax + 191,
            510,
            "Total dwell across 32 crops (log scale)",
            14,
            MID,
            align="middle",
        )
        offsets = [0, 150, 210, 287, 358, 441]
        for j, s in enumerate(["Method", "Dwell", "All", "Issued", "Reports", "Wrong"]):
            text(x0 + offsets[j], 552, s, 14, MID, True, "end" if j else "start")
        line(x0, 562, x0 + 441, 562, MID)
        for q, (method, label) in enumerate(METHODS.items(), 1):
            row = by_method[method, key]
            cost = row["cost"]
            all_err = row["full_mae_pp"]
            issued = row["issued_mae_pp"]
            wrong = row["wrong"]
            on = method == "unified"
            col = TEAL if on else INK
            if on:
                put(
                    f'<rect x="{x0 - 4}" y="{566 + (q - 1) * 30}" width="450" height="30" fill="#E7F4F1"/>'
                )
            fields = (
                f"{q}   {label}",
                f"{cost:.1f}",
                f"{all_err:.2f}",
                f"{issued:.2f}",
                f"{row['reports']}/32",
                str(wrong),
            )
            for j, s in enumerate(fields):
                text(
                    x0 + offsets[j],
                    586 + (q - 1) * 30,
                    s,
                    15,
                    col,
                    on,
                    "end" if j else "start",
                )
            x, y = xx(cost), yy(all_err)
            # Pull the first two labels apart on closely spaced low-dwell readings.
            off = 17 if method == "quick_mean" else -17 if method == "dinov2" else 0
            put(
                f'<circle cx="{x}" cy="{y}" r="5" fill="{col}" stroke="white" stroke-width="1.2"/>'
            )
            text(x + 9, y + 5 + off, q, 15, col, True)
        line(x0, 721, x0 + 441, 721, MID)
    text(
        32,
        760,
        "All and Issued show mean absolute error (pp). Wrong counts reports that missed by more than 5 pp. One dwell unit is 1 µs per pixel over 1,024 × 1,024 pixels.",
        16,
        MID,
    )
    text(
        32,
        797,
        "Urban Mandal and Klemen Rajer   /   HCCI v1, Bachmann, Stiefel, Müller and Mücklich (CC BY 4.0)   /   Same three specimens at new crop positions",
        15,
        TEAL,
    )
    put("</g></svg>")
    (output / "comparison.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")
