"""Plot Fig. 1c from the final comparison spreadsheet.

Usage
-----
Direct run (recommended; all final data are embedded):
python figure1c_final_v5.py

Optionally, use another workbook:
python figure1c_final_v5.py "another_workbook.xlsx"

The script writes linear- and log-x versions in PNG (600 dpi), SVG and PDF.
Figure size is fixed at 6.8 × 7.0 inches, matching the supplied latest script.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd


# ============================================================
# Fixed figure style: preserve the supplied program's dimensions
# ============================================================

FIGSIZE = (6.8, 7.0)
DPI = 600

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": 11,
    "axes.labelsize": 16,
    "axes.labelweight": "bold",
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "legend.fontsize": 8.8,
    "axes.linewidth": 1.4,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})


# ============================================================
# Visual mappings
# Color = body location; marker = actuator type
# ============================================================

LOCATION_COLORS = {
    "Head": "#D62728",
    "Wrist": "#2CA02C",
    "Forearm": "#E6B800",
    "Upper arm": "#1F77B4",
    "Torso": "#9467BD",
    "Foot": "#8C564B",
}

ACTUATOR_MARKERS = {
    "ERM": "D",
    "LRA": "s",
    "Pneumatic": "o",
    "SMA": "*",
    "Piezoelectric": "^",
    "Voice coil": "v",
}

# Rows follow the final spreadsheet order (12 external studies + our work).
# PowerHap is piezoelectric, and C2/C3 tactors are voice-coil devices; keeping
# these two categories avoids scientifically incorrect ERM/LRA assignments.
ACTUATOR_BY_ROW = [
    "Piezoelectric", "Pneumatic", "ERM", "ERM", "LRA", "SMA",
    "Voice coil", "ERM", "ERM", "Voice coil", "ERM", "Voice coil", "LRA",
]

# Data-point labels use the final manuscript reference numbers.
LABEL_BY_ROW = [
    "[10]", "[15]", "[17]", "[19]", "[21]", "Our work",
    "[16]", "[5]", "[13]", "[20]", "[12]", "[22]", "[8]",
]

LOCATION_NORMALIZATION = {
    "头部": "Head",
    "手腕": "Wrist",
    "前臂": "Forearm",
    "残肢/前臂": "Forearm",
    "手腕/前臂": "Forearm",
    "上臂": "Upper arm",
    "躯干": "Torso",
    "上部躯干": "Torso",
    "双肩/双髋": "Torso",
    "脚": "Foot",
    "脚底": "Foot",
    "足底": "Foot",
}

# Final verified plotting data. Keeping these values inside the script makes
# the program fully standalone; no Excel file is required for direct use.
EMBEDDED_DATA = [
    # Paper, nodes, displacement/mass ratio, body location
    ("Novel wrist-worn vibrotactile device", 8, 0.035 / 0.5, "Wrist"),
    ("Soft pneumatic actuator", 4, 4.5 / 8.0, "Forearm"),
    ("Wearable multichannel proprioception device", 8, 0.170 / 1.0, "Forearm"),
    ("Wireless haptic interface", 36, 0.170 / 0.3, "Upper arm"),
    ("MuViSS", 2, 0.025 / 1.5, "Forearm"),
    ("Head graphesthesia interface", 40, 3.2 / 4.2, "Head"),
    ("Comparison of vibrotactile and joint-torque feedback", 1, 0.499 / 17.0, "Wrist"),
    ("Wearable Urban Mobility Assistive Device", 4, 0.170 / 1.2, "Foot"),
    ("Assessment of feedback modalities", 6, 0.170 / 0.9, "Torso"),
    ("Clinical relevance of advanced artificial feedback", 8, 0.55 / 6.0, "Forearm"),
    ("Seeing Through Touch", 4, 0.170 / 1.2, "Torso"),
    ("EMG feedback improves grasping", 4, 0.499 / 17.0, "Upper arm"),
    ("Anti-veering vibrotactile HMD", 7, 0.025 / 1.37, "Head"),
]

# Label offsets in screen points. Separate dictionaries are used because the
# horizontal spacing differs between linear and logarithmic axes.
LABEL_OFFSETS_LINEAR = {
    "[10]": (7, 14),
    "[15]": (8, -14),
    "[17]": (7, 14),
    "[19]": (7, 5),
    "[21]": (7, -13),
    "Our work": (-58, -2),
    "[16]": (7, -15),
    "[5]": (12, -14),
    "[13]": (7, 6),
    "[20]": (7, -13),
    "[12]": (12, 11),
    "[22]": (7, 12),
    "[8]": (7, -13),
}

LABEL_OFFSETS_LOG = {
    "[10]": (7, 14),
    "[15]": (8, -14),
    "[17]": (7, 14),
    "[19]": (7, 5),
    "[21]": (7, -13),
    "Our work": (-58, -2),
    "[16]": (7, -15),
    "[5]": (12, -14),
    "[13]": (7, 6),
    "[20]": (7, -13),
    "[12]": (12, 11),
    "[22]": (7, 12),
    "[8]": (7, -13),
}


def _find_column(columns: list[str], required_terms: tuple[str, ...]) -> str:
    """Return the first header containing every required term."""
    for column in columns:
        text = str(column).strip().lower()
        if all(term.lower() in text for term in required_terms):
            return column
    raise KeyError(f"Cannot find a column containing {required_terms!r}")


def load_data(excel_path: Path | None = None) -> pd.DataFrame:
    """Load embedded final data, or optionally read another workbook."""
    if excel_path is None:
        df = pd.DataFrame(
            EMBEDDED_DATA, columns=["Paper", "Nodes", "Ratio", "Location"]
        )
        df["Location_raw"] = df["Location"]
        df["Actuator"] = ACTUATOR_BY_ROW
        df["Label"] = LABEL_BY_ROW
        return df

    source = pd.read_excel(excel_path, sheet_name="性能参数对比")
    source.columns = [str(c).strip() for c in source.columns]

    paper_col = _find_column(source.columns.tolist(), ("论文",))
    node_col = _find_column(source.columns.tolist(), ("触点数",))
    ratio_col = _find_column(source.columns.tolist(), ("单位重量位移",))
    location_col = _find_column(source.columns.tolist(), ("位置",))

    df = source.loc[source[paper_col].notna(),
                    [paper_col, node_col, ratio_col, location_col]].copy()
    if len(df) != 13:
        raise ValueError(f"Expected 13 studies, found {len(df)}")

    df.columns = ["Paper", "Nodes", "Ratio", "Location_raw"]
    df["Nodes"] = pd.to_numeric(df["Nodes"], errors="raise")
    df["Ratio"] = pd.to_numeric(df["Ratio"], errors="raise")
    df["Location_raw"] = df["Location_raw"].astype(str).str.strip()
    df["Location"] = df["Location_raw"].map(LOCATION_NORMALIZATION)
    if df["Location"].isna().any():
        bad = df.loc[df["Location"].isna(), "Location_raw"].tolist()
        raise ValueError(f"Unrecognized body location(s): {bad}")

    # The user's final decision is retained: C1030L-50 = 1.2 g, therefore
    # 0.170 mm / 1.2 g = 0.1417 mm g^-1 (rounded in the spreadsheet to 0.142).
    urban = df["Paper"].str.contains("Wearable Urban Mobility", case=False)
    df.loc[urban, "Ratio"] = 0.170 / 1.2

    # Avoid rounding drift in the highlighted value for our work.
    ours = df["Paper"].str.contains("Head graphesthesia", case=False)
    df.loc[ours, "Ratio"] = 3.2 / 4.2

    df["Actuator"] = ACTUATOR_BY_ROW
    df["Label"] = LABEL_BY_ROW
    return df.reset_index(drop=True)


def draw_exact_duplicate(ax, group: pd.DataFrame) -> None:
    """Show two identical ERM observations as a split-color diamond."""
    left, right = group.iloc[0], group.iloc[1]
    ax.plot(
        left["Ratio"], left["Nodes"], linestyle="None", marker="D",
        markersize=13.0, markerfacecolor=LOCATION_COLORS[left["Location"]],
        markerfacecoloralt=LOCATION_COLORS[right["Location"]],
        fillstyle="left", markeredgecolor="black", markeredgewidth=0.7,
        zorder=5,
    )


def plot_version(df: pd.DataFrame, output_dir: Path, log_x: bool) -> None:
    suffix = "logx" if log_x else "linear"
    offsets = LABEL_OFFSETS_LOG if log_x else LABEL_OFFSETS_LINEAR
    fig, ax = plt.subplots(figsize=FIGSIZE)

    # Urban and Presicci are exactly coincident (same x and y). Their split
    # marker preserves both body-location colors without changing the data.
    duplicate_mask = (
        df["Paper"].str.contains("Wearable Urban Mobility", case=False)
        | df["Paper"].str.contains("Seeing Through Touch", case=False)
    )
    duplicate_group = df.loc[duplicate_mask]
    if len(duplicate_group) == 2:
        draw_exact_duplicate(ax, duplicate_group)

    for _, row in df.loc[~duplicate_mask].iterrows():
        is_ours = row["Label"] == "Our work"
        ax.scatter(
            row["Ratio"], row["Nodes"],
            s=420 if is_ours else 185,
            marker=ACTUATOR_MARKERS[row["Actuator"]],
            color=LOCATION_COLORS[row["Location"]],
            edgecolors="black",
            linewidths=0.7,
            zorder=6 if is_ours else 4,
        )

    # Add labels for all rows, including both coincident observations.
    for _, row in df.iterrows():
        dx, dy = offsets[row["Label"]]
        is_ours = row["Label"] == "Our work"
        ax.annotate(
            row["Label"],
            (row["Ratio"], row["Nodes"]),
            xytext=(dx, dy), textcoords="offset points",
            ha="left", va="center",
            fontsize=11 if is_ours else 9.0,
            fontweight="bold" if is_ours else "normal",
            color=LOCATION_COLORS["Head"] if is_ours else "black",
            arrowprops=None if abs(dx) < 10 else dict(
                arrowstyle="-", color="0.55", lw=0.55,
            ),
            zorder=8,
        )

    if log_x:
        ax.set_xscale("log")
        ax.set_xlim(0.012, 1.0)
        ax.set_xticks([0.02, 0.05, 0.1, 0.2, 0.5, 1.0])
        ax.set_xticklabels(["0.02", "0.05", "0.1", "0.2", "0.5", "1"])
    else:
        ax.set_xlim(-0.015, 0.82)
        ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8])

    ax.set_ylim(-1.5, 42.5)
    ax.set_yticks([0, 10, 20, 30, 40])
    ax.set_xlabel(r"Displacement-to-mass ratio (mm g$^{-1}$)")
    ax.set_ylabel("Number of contactors")
    ax.set_box_aspect(1)

    # Match the original Fig. 1c: full frame, no internal x/y grid.
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(1.4)
    ax.tick_params(direction="out", width=1.2, length=5)
    ax.text(-0.13, 1.015, "c", transform=ax.transAxes,
            fontsize=18, fontweight="bold", va="bottom")

    actuator_handles = [
        Line2D([0], [0], marker=marker, linestyle="None", color="black",
               markerfacecolor="white", markeredgewidth=0.8, markersize=8,
               label=actuator)
        for actuator, marker in ACTUATOR_MARKERS.items()
    ]
    legend1 = ax.legend(
        handles=actuator_handles, title="Actuator type",
        loc="upper left", bbox_to_anchor=(0.015, 0.985),
        frameon=False, borderpad=0.2,
        handletextpad=0.45, labelspacing=0.35,
    )
    ax.add_artist(legend1)

    location_handles = [
        Line2D([0], [0], marker="o", linestyle="None", color="none",
               markerfacecolor=color, markeredgecolor="none", markersize=7,
               label=location)
        for location, color in LOCATION_COLORS.items()
    ]
    ax.legend(
        handles=location_handles, title="Body location",
        loc="upper left", bbox_to_anchor=(0.255, 0.985),
        frameon=False, borderpad=0.2,
        handletextpad=0.45, labelspacing=0.35,
    )

    # Preserve the exact figure canvas size; do not use bbox_inches='tight'.
    fig.subplots_adjust(left=0.17, right=0.98, bottom=0.13, top=0.985)
    base = output_dir / f"Fig1c_{suffix}"
    fig.savefig(base.with_suffix(".png"), dpi=DPI, facecolor="white")
    fig.savefig(base.with_suffix(".svg"), format="svg", facecolor="white")
    fig.savefig(base.with_suffix(".pdf"), facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "excel", nargs="?", type=Path, default=None,
        help="Optional workbook path; omit it to use the embedded final data",
    )
    parser.add_argument(
        "--output-dir", type=Path,
        default=Path(__file__).resolve().with_name("fig1c_output"),
    )
    args = parser.parse_args()
    if args.excel is not None and not args.excel.exists():
        parser.error(
            f"Excel file not found: {args.excel}"
        )
    args.output_dir.mkdir(parents=True, exist_ok=True)

    data = load_data(args.excel)
    plot_version(data, args.output_dir, log_x=False)
    plot_version(data, args.output_dir, log_x=True)
    print(data[["Label", "Nodes", "Ratio", "Location", "Actuator"]].to_string(index=False))


if __name__ == "__main__":
    main()
