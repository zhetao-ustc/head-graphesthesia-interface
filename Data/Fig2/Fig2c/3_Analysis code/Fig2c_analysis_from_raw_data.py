import re
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from matplotlib.lines import Line2D

# ============================================================
# 1σ covariance ellipse for quasi-static single-point scalp indentation
#
# Data source:
#   analysis_data_*.txt
#
# Target condition:
#   额叶 + 5平方毫米
#
# Plot:
#   X = Indentation depth (mm)
#   Y = Force (N)
#   Smooth mean curve starts from (0,0)
#   Mean points + 1σ covariance ellipses
#   Stage names are shown in the legend, not beside the points
#   No grid
# ============================================================

# Put this script in the same folder as the TXT file,
# or change this path to your actual TXT file.
RAW_DATA_FILE = Path("scalp_indentation_raw_data.csv")

TARGET_LOCATION = "额叶"
TARGET_AREA = "5平方毫米"

# Axis settings
# X ticks are shown from -0.5 to 3.5,
# but the actual x-axis right boundary will expand automatically
# to fully include the covariance ellipses.
X_MIN = -0.5
X_TICK_MAX = 3.5
X_TICK_STEP = 0.5
X_RIGHT_PADDING = 0.20

Y_MIN = -0.05
Y_TOP_PADDING = 0.10

# Figure size
FIGSIZE = (6, 6)

# Use Chinese labels on the plot?
# False: English labels for paper figure
# True: Chinese labels for checking
USE_CHINESE_LABELS = False

# ============================================================
# Label names
# ============================================================

NOTE_TO_STAGE = {
    "起始点": "Start",
    "第一次感受到力": "Initial force perception",
    "第一次分辨": "First force-change perception",
    "第二次分辨": "Second force-change perception",
    "疼痛": "Discomfort threshold",
}

STAGE_LABEL_CN = {
    "Initial force perception": "初始力感知",
    "First force-change perception": "首次力变化感知",
    "Second force-change perception": "二次力变化感知",
    "Discomfort threshold": "不适阈值",
}

STAGE_ORDER = [
    "Start",
    "Initial force perception",
    "First force-change perception",
    "Second force-change perception",
    "Discomfort threshold",
]

PLOT_STAGES = [
    "Initial force perception",
    "First force-change perception",
    "Second force-change perception",
    "Discomfort threshold",
]

# Original colors from test16
STAGE_COLORS = {
    "Start": "#2E86AB",
    "Initial force perception": "#A23B72",
    "First force-change perception": "#F18F01",
    "Second force-change perception": "#C73E1D",
    "Discomfort threshold": "#6A4E6B",
}

STAGE_COLORS_LIGHT = {
    "Start": "#8BB8D0",
    "Initial force perception": "#D1A3C4",
    "First force-change perception": "#FBC47E",
    "Second force-change perception": "#E8A598",
    "Discomfort threshold": "#B89FB5",
}


def setup_fonts():
    if USE_CHINESE_LABELS:
        plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS"]
    else:
        plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]

    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42


def parse_raw_records_from_csv(csv_path):
    """
    Read the standardized raw-data CSV and return records
    in the same structure used by the original code.
    """

    location_map = {
        "Frontal scalp": "额叶",
        "Vertex scalp": "顶叶",
    }

    area_map = {
        1: "1平方毫米",
        5: "5平方毫米",
    }

    stage_map = {
        "Start": "起始点",
        "Initial force perception": "第一次感受到力",
        "First force-change perception": "第一次分辨",
        "Second force-change perception": "第二次分辨",
        "Discomfort threshold": "疼痛",
    }

    grouped = {}

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            subject = row["Participant_ID"]
            location = location_map[row["Scalp_location"]]
            area = area_map[int(float(row["Contact_area_mm2"]))]

            key = (subject, location, area)

            if key not in grouped:
                grouped[key] = []

            grouped[key].append(row)

    records = []

    for (subject, location, area), rows in grouped.items():

        rows = sorted(rows, key=lambda r: int(r["Stage_order"]))

        records.append({
            "subject": subject,
            "location": location,
            "area": area,
            "displacement": [
                float(r["Indentation_depth_mm"]) for r in rows
            ],
            "force": [
                float(r["Force_N"]) for r in rows
            ],
            "notes": [
                stage_map[r["Perceptual_stage"]] for r in rows
            ],
        })

    if not records:
        raise ValueError("No raw records were parsed from the CSV file.")

    return records


def collect_stage_points(records, target_location, target_area):
    """
    Collect paired individual points for each stage:
        stage -> array of shape (N, 2)
        column 0 = indentation depth
        column 1 = force
    """
    target_records = [
        r for r in records
        if r["location"] == target_location and r["area"] == target_area
    ]

    if not target_records:
        raise ValueError(f"No records found for {target_location}, {target_area}")

    stage_points = {stage: [] for stage in STAGE_ORDER}

    for r in target_records:
        for note, stage in NOTE_TO_STAGE.items():
            if note in r["notes"]:
                idx = r["notes"].index(note)
                stage_points[stage].append([
                    r["displacement"][idx],
                    r["force"][idx],
                ])

    stage_points = {
        stage: np.asarray(points, dtype=float)
        for stage, points in stage_points.items()
        if len(points) > 0
    }

    return stage_points, target_records


def monotone_cubic_interp(x, y, x_new):
    """
    Pure-numpy monotone cubic Hermite interpolation.
    Smooth curve, passes through all points, avoids strong overshoot.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x_new = np.asarray(x_new, dtype=float)

    if np.any(np.diff(x) <= 0):
        raise ValueError("x values must be strictly increasing.")

    h = np.diff(x)
    delta = np.diff(y) / h

    m = np.zeros_like(x)
    m[0] = delta[0]
    m[-1] = delta[-1]

    for i in range(1, len(x) - 1):
        if delta[i - 1] * delta[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]
            w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / delta[i - 1] + w2 / delta[i])

    y_new = np.empty_like(x_new)

    for j, xx in enumerate(x_new):
        if xx <= x[0]:
            k = 0
        elif xx >= x[-1]:
            k = len(x) - 2
        else:
            k = np.searchsorted(x, xx) - 1

        hk = x[k + 1] - x[k]
        t = (xx - x[k]) / hk

        h00 = 2 * t**3 - 3 * t**2 + 1
        h10 = t**3 - 2 * t**2 + t
        h01 = -2 * t**3 + 3 * t**2
        h11 = t**3 - t**2

        y_new[j] = (
            h00 * y[k]
            + h10 * hk * m[k]
            + h01 * y[k + 1]
            + h11 * hk * m[k + 1]
        )

    return y_new


def covariance_ellipse(points):
    """
    Calculate 1σ covariance ellipse parameters from paired data.

    1σ covariance ellipse:
        (x - mean)^T Sigma^{-1} (x - mean) = 1
    """
    if points.shape[0] < 2:
        raise ValueError("At least two points are needed for an ellipse.")

    mean = points.mean(axis=0)

    # Keep ddof=1 here to reproduce the original Fig. 2c covariance ellipse.
    # This covariance controls only ellipse size/orientation; manuscript
    # scalar SD values are exported separately with ddof=0 below.
    cov = np.cov(points, rowvar=False, ddof=1)

    eigvals, eigvecs = np.linalg.eigh(cov)
    order = np.argsort(eigvals)[::-1]

    eigvals = np.maximum(eigvals[order], 0)
    eigvecs = eigvecs[:, order]

    semi_major = np.sqrt(eigvals[0])
    semi_minor = np.sqrt(eigvals[1])

    width = 2 * semi_major
    height = 2 * semi_minor

    angle = np.degrees(np.arctan2(eigvecs[1, 0], eigvecs[0, 0]))

    return mean, width, height, angle


def ellipse_boundary(mean, width, height, angle_deg, n=360):
    """
    Generate boundary points of a rotated ellipse.
    Used only to set y-axis upper limit safely.
    """
    theta = np.linspace(0, 2 * np.pi, n)
    a = width / 2
    b = height / 2

    x = a * np.cos(theta)
    y = b * np.sin(theta)

    angle = np.deg2rad(angle_deg)
    xr = x * np.cos(angle) - y * np.sin(angle) + mean[0]
    yr = x * np.sin(angle) + y * np.cos(angle) + mean[1]

    return xr, yr


def label_for_stage(stage):
    if USE_CHINESE_LABELS:
        return STAGE_LABEL_CN.get(stage, stage)
    return stage


def plot_1sigma_covariance_ellipse(stage_points):
    setup_fonts()

    fig, ax = plt.subplots(figsize=FIGSIZE)

    # Mean curve: starts at Start mean = (0,0), then passes through four stage means
    curve_mean = np.asarray([
        stage_points[stage].mean(axis=0)
        for stage in STAGE_ORDER
    ])

    x_curve = curve_mean[:, 0]
    y_curve = curve_mean[:, 1]

    x_fit = np.linspace(x_curve.min(), x_curve.max(), 300)
    y_fit = monotone_cubic_interp(x_curve, y_curve, x_fit)

    ax.plot(x_fit, y_fit, "k-", linewidth=2.5, label="Mean curve", zorder=3)

    all_x_boundaries = []
    all_y_boundaries = []

    for stage in PLOT_STAGES:
        points = stage_points[stage]
        mean, width, height, angle = covariance_ellipse(points)

        ellipse = Ellipse(
            xy=mean,
            width=width,
            height=height,
            angle=angle,
            facecolor=STAGE_COLORS_LIGHT[stage],
            alpha=0.15,
            edgecolor=STAGE_COLORS[stage],
            linewidth=0.5,
            zorder=1,
        )
        ax.add_patch(ellipse)

        ax.plot(
            mean[0],
            mean[1],
            "o",
            color=STAGE_COLORS[stage],
            markersize=6,
            markeredgecolor="black",
            markeredgewidth=0.5,
            zorder=5,
        )

        # No point-side annotation. Stage names are shown in legend only.
        xb, yb = ellipse_boundary(mean, width, height, angle)
        all_x_boundaries.extend(xb)
        all_y_boundaries.extend(yb)

    # X-axis:
    # Tick labels stop at 3.5 mm, but the real axis limit expands if needed
    # so the Pain ellipse is not clipped.
    x_right = max(X_TICK_MAX, max(all_x_boundaries) + X_RIGHT_PADDING)
    ax.set_xlim(X_MIN, x_right)
    ax.set_xticks(np.arange(X_MIN, X_TICK_MAX + 0.001, X_TICK_STEP))

    # Y-axis lower bound fixed; upper bound automatically exceeds the ellipse boundaries
    ax.set_ylim(Y_MIN, max(all_y_boundaries) + Y_TOP_PADDING)

    ax.set_xlabel("Indentation depth (mm)", fontsize=12)
    ax.set_ylabel("Force (N)", fontsize=12)
    ax.set_title("Frontal, 5 mm² probe", fontsize=14)

    # Legend: mean curve + all perceptual event points
    legend_handles = [
        Line2D([0], [0], color="black", linewidth=2.5, label="Mean curve")
    ]

    for stage in PLOT_STAGES:
        legend_handles.append(
            Line2D(
                [0],
                [0],
                marker="o",
                linestyle="None",
                markersize=8,
                markerfacecolor=STAGE_COLORS[stage],
                markeredgecolor="black",
                markeredgewidth=1.2,
                label=label_for_stage(stage),
            )
        )

    ax.legend(
        handles=legend_handles,
        loc="upper left",
        frameon=True,
        fontsize=9,
    )

    # No grid
    plt.tight_layout()

    return fig, ax


def print_summary(stage_points):
    print(f"\nTarget condition: {TARGET_LOCATION}, {TARGET_AREA}")
    print("Ellipse type: 1σ covariance ellipse")
    print("\nstage, n, mean_x, mean_y, ellipse_width, ellipse_height, ellipse_angle_deg")

    for stage in PLOT_STAGES:
        points = stage_points[stage]
        mean, width, height, angle = covariance_ellipse(points)
        print(
            f"{stage}, {len(points)}, "
            f"{mean[0]:.4f}, {mean[1]:.4f}, "
            f"{width:.4f}, {height:.4f}, {angle:.2f}"
        )

def export_source_data(stage_points, out_file):
    rows = []

    for stage in PLOT_STAGES:
        points = stage_points[stage]

        mean, width, height, angle = covariance_ellipse(points)

        # Preserve the original plotted 1σ covariance ellipse: the final
        # figure was generated from the sample covariance (ddof=1).
        cov = np.cov(points, rowvar=False, ddof=1)

        # The scalar mean ± s.d. values reported in the manuscript and in
        # the original analysis_data summary use the n-normalized standard
        # deviation (NumPy ddof=0). Keep this separate from the covariance
        # used only for the ellipse geometry above.
        sd_depth = np.std(points[:, 0], ddof=0)
        sd_force = np.std(points[:, 1], ddof=0)

        rows.append([
            stage,
            len(points),
            mean[0],
            mean[1],
            sd_depth,
            sd_force,
            cov[0, 1],
            width,
            height,
            angle,
        ])

    with open(out_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "Perceptual_stage",
            "n",
            "Mean_indentation_depth_mm",
            "Mean_force_N",
            "SD_indentation_depth_mm",
            "SD_force_N",
            "Covariance_depth_force",
            "Ellipse_width_mm",
            "Ellipse_height_N",
            "Ellipse_angle_deg",
        ])

        writer.writerows(rows)

def main():
    if not RAW_DATA_FILE.exists():
        raise FileNotFoundError(
        f"Cannot find raw-data file: {RAW_DATA_FILE.resolve()}\n"
        "Put this script in the same folder as the raw-data CSV file."
    )


    records = parse_raw_records_from_csv(RAW_DATA_FILE)
    stage_points, target_records = collect_stage_points(
        records,
        TARGET_LOCATION,
        TARGET_AREA,
    )

    print(f"Loaded {len(target_records)} records for {TARGET_LOCATION}, {TARGET_AREA}")
    print_summary(stage_points)

    fig, ax = plot_1sigma_covariance_ellipse(stage_points)

    out_dir = RAW_DATA_FILE.parent / "one_sigma_covariance_ellipse_output"
    out_dir.mkdir(exist_ok=True)
    export_source_data(
    stage_points,
    out_dir / "Fig2c_source_data.csv"
    )

    fig.savefig(out_dir / "frontal_5mm_force_1sigma_covariance_ellipse_v3.png", dpi=600, bbox_inches="tight")
    fig.savefig(out_dir / "frontal_5mm_force_1sigma_covariance_ellipse_v3.pdf", bbox_inches="tight")
    fig.savefig(out_dir / "frontal_5mm_force_1sigma_covariance_ellipse_v3.svg", bbox_inches="tight")

    print("\nSaved to:", out_dir)
    plt.show()


if __name__ == "__main__":
    main()
