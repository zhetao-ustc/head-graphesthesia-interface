from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# Fig. 3b - Scalp two-point compression threshold
#
# Put this script and Fig3b_source_data.csv in the same folder.
# The source-data CSV contains the participant-level measurements
# used directly for Fig. 3b; no separate processed-data file is needed.
#
# Outputs:
#   Fig3b_two_point_threshold.png
#   Fig3b_two_point_threshold.svg
# ============================================================

script_dir = Path(__file__).resolve().parent
source_file = script_dir / "Fig3b_source_data.csv"

if not source_file.exists():
    raise FileNotFoundError(
        f"Cannot find {source_file.name} in the same folder as this script."
    )

# ----------------------------------------------------------------
# 1. Read source data
# ----------------------------------------------------------------
df = pd.read_csv(source_file)

required_columns = [
    "Participant",
    "Scalp_two_point_compression_threshold_mm",
]
missing = [c for c in required_columns if c not in df.columns]
if missing:
    raise ValueError(f"Missing required column(s): {missing}")

values = df["Scalp_two_point_compression_threshold_mm"].dropna().to_numpy()

if len(values) != 10:
    raise ValueError(f"Expected 10 participant values, found {len(values)}.")

mean_value = values.mean()

print(f"n = {len(values)}")
print(f"Mean = {mean_value:.1f} mm")
print(f"Median = {pd.Series(values).median():.1f} mm")
print(f"SD = {pd.Series(values).std(ddof=1):.2f} mm")

# ----------------------------------------------------------------
# 2. Plot - reproduce the box-plot style used in Fig. 3b
# ----------------------------------------------------------------
fig, ax = plt.subplots(figsize=(4.2, 1.35))

ax.boxplot(
    values,
    vert=False,
    positions=[1],
    widths=0.34,
    whis=(0, 100),          # whiskers show minimum and maximum
    showfliers=False,
    showmeans=True,
    patch_artist=True,
    boxprops=dict(facecolor="0.75", edgecolor="0.35", linewidth=1.0),
    whiskerprops=dict(color="0.45", linewidth=1.0),
    capprops=dict(color="0.45", linewidth=1.0),
    medianprops=dict(color="0.25", linewidth=1.0),
    meanprops=dict(
        marker="s",
        markerfacecolor="black",
        markeredgecolor="black",
        markersize=4.0,
    ),
)

ax.set_xlim(18, 52)
ax.set_xticks([20, 30, 40, 50])
ax.set_yticks([])
ax.set_ylim(0.68, 1.32)

# Original Fig. 3b places this label above the box plot
ax.set_title("scalp 2-PD threshold (mm)", fontsize=9, pad=1)

ax.tick_params(axis="x", direction="out", length=3, width=0.8, labelsize=8)

for spine in ax.spines.values():
    spine.set_linewidth(0.8)

fig.tight_layout(pad=0.35)

# ----------------------------------------------------------------
# 3. Save
# ----------------------------------------------------------------
png_file = script_dir / "Fig3b_two_point_threshold.png"
svg_file = script_dir / "Fig3b_two_point_threshold.svg"

fig.savefig(png_file, dpi=600, bbox_inches="tight")
fig.savefig(svg_file, bbox_inches="tight")

print(f"Saved: {png_file}")
print(f"Saved: {svg_file}")

plt.show()
