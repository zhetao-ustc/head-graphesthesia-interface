# -*- coding: utf-8 -*-
"""
Public reproduction code for Fig. 3c-f and Extended Data Fig. 5e-f.

Expected anonymized inputs below the script folder:

    result_P300_delay_all/
        ERP_anonymized/
            P15_session1_PzCz.npz
            ...

    results_aerfa_delay/
        electrode_positions.npy
        time_axis_ms.npy
        P15_session1/
            diff_jiya.npy
            diff_fumo.npy
            timecourse_jiya.npy
            timecourse_fumo.npy
        ...

    Behavior_anonymized/
        behavior_trials_P15-P26.csv

The program reads ALL anonymized participants found in the final public input.
There is no participant exclusion list and no participant-level filtering.
It requires 12 complete participants and verifies that the same participant set
is present in ERP, alpha and behavior data.

Figure mapping retained from the final analysis:
    S1 / jiya -> Point contactor
    S2 / fumo -> Area contactor

Outputs:
    EEG_public_reproduction_outputs/
        Fig3c/
        Fig3d/
        Fig3e/
        Fig3f/
        EDFig5e/
        EDFig5f/
        reproduction_summary.txt

Each panel folder contains PNG/PDF/SVG plus a separately saved source-data CSV.
"""

from pathlib import Path
import re
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np
import pandas as pd
from scipy import stats

try:
    import mne
except ImportError as exc:
    raise ImportError("This script requires MNE-Python: pip install mne") from exc


# =============================================================================
# 1. Paths and fixed analysis settings
# =============================================================================

BASE_DIR = Path(__file__).resolve().parent
ERP_DIR = BASE_DIR / "result_P300_delay_all"
ALPHA_DIR = BASE_DIR / "results_aerfa_delay"
BEHAVIOR_CSV = BASE_DIR / "behavior_data" / "behavior_trials_P15-P26.csv"
OUTPUT_ROOT = BASE_DIR / "EEG_public_reproduction_outputs"

EXPECTED_N = 12
DPI = 600

POINT_COLOR = "#2867C7"
AREA_COLOR = "#D34A3A"
PAIR_LINE_COLOR = "#C8C8C8"

ERP_CHANNEL = "Pz"
ERP_SMOOTH_MS = 60
ERP_XLIM_S = (-0.2, 2.0)
ERP_YLIM_UV = (-5, 12)
ERP_XTICKS_S = np.arange(-0.2, 2.01, 0.2)
ERP_WINDOW_S = (0.60, 1.10)

ACTUATOR_ONSET_S = 0.0
TACTILE_CONTACT_S = 0.4

RT_LOWER_S = 0.40
RT_UPPER_S = 2.00

ALPHA_PRE_WINDOW_MS = (-500, 0)
ALPHA_POST_WINDOW_MS = (500, 1000)
ALPHA_XLIM_MS = (-600, 1500)

# These values are validation targets from the manuscript only.
# They are NEVER used to calculate or draw any figure.
MANUSCRIPT_CHECKS = {
    "erp_point_mean_uV": 7.34,
    "erp_point_sem_uV": 1.66,
    "erp_area_mean_uV": 4.75,
    "erp_area_sem_uV": 1.64,
    "erp_t": 2.26,
    "erp_p_two_sided": 0.045,
    "accuracy_point_percent": 88.7,
    "accuracy_area_percent": 90.1,
    "rt_point_mean_s": 1.086,
    "rt_point_sd_s": 0.317,
    "rt_area_mean_s": 1.037,
    "rt_area_sd_s": 0.306,
}


# =============================================================================
# 2. General utilities
# =============================================================================

PARTICIPANT_RE = re.compile(r"^P(\d+)$")
ERP_FILE_RE = re.compile(r"^(P\d+)_session([12])_PzCz\.npz$")
ALPHA_FOLDER_RE = re.compile(r"^(P\d+)_session([12])$")


def participant_sort_key(pid):
    m = PARTICIPANT_RE.match(str(pid))
    if not m:
        return (10**9, str(pid))
    return (int(m.group(1)), str(pid))


def ensure_dir(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_figure(fig, folder, stem):
    folder = ensure_dir(folder)
    fig.savefig(folder / f"{stem}.png", dpi=DPI, bbox_inches="tight")
    fig.savefig(folder / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(folder / f"{stem}.svg", bbox_inches="tight")
    plt.close(fig)


def sem(values, axis=0):
    values = np.asarray(values, dtype=float)
    return np.std(values, axis=axis, ddof=1) / np.sqrt(values.shape[axis])


def moving_average_1d(x, win_points):
    x = np.asarray(x, dtype=float)
    if win_points <= 1:
        return x.copy()
    kernel = np.ones(int(win_points), dtype=float) / float(win_points)
    return np.convolve(x, kernel, mode="same")


def auto_to_microvolts(values):
    values = np.asarray(values, dtype=float)
    if np.nanmax(np.abs(values)) < 1e-3:
        return values * 1e6
    return values


def style_closed_frame(ax, linewidth=0.8):
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(linewidth)
    ax.tick_params(direction="out", length=3.5, width=0.8)


def infer_response_label(row):
    if int(row.get("valid_response", 0)) != 1:
        return "No response"

    if "response_label" in row and str(row.get("response_label")) in ("S1", "S2"):
        return str(row.get("response_label"))

    try:
        code = int(row["response_code"])
    except Exception:
        return "No response"

    stim = str(row["stim_type"])
    if stim == "S1":
        if code == 31:
            return "S1"
        if code == 41:
            return "S2"
    elif stim == "S2":
        if code == 32:
            return "S2"
        if code == 42:
            return "S1"
    return "Other"


def significance_label(p):
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "n.s."


# =============================================================================
# 3. Load and validate anonymized ERP data
# =============================================================================

def load_erp_file(path, expected_pid, expected_session):
    with np.load(path, allow_pickle=True) as data:
        required = {"times", "ch_names", "sfreq", "s1_evoked", "s2_evoked"}
        missing = required.difference(data.files)
        if missing:
            raise KeyError(f"Missing {sorted(missing)} in {path.name}")

        if "subject_id" in data.files:
            internal_id = str(np.asarray(data["subject_id"]).item())
            expected_internal = f"{expected_pid}_session{expected_session}"
            if internal_id != expected_internal:
                raise ValueError(
                    f"Internal subject_id mismatch in {path.name}: "
                    f"{internal_id!r} != {expected_internal!r}"
                )

        times = np.asarray(data["times"], dtype=float).squeeze()
        ch_names = [str(x) for x in list(data["ch_names"])]
        sfreq = float(np.asarray(data["sfreq"]).squeeze())
        if ERP_CHANNEL not in ch_names:
            raise ValueError(f"{ERP_CHANNEL} not found in {path.name}")
        ch_idx = ch_names.index(ERP_CHANNEL)
        point = auto_to_microvolts(data["s1_evoked"][ch_idx, :])
        area = auto_to_microvolts(data["s2_evoked"][ch_idx, :])

    if not (len(times) == len(point) == len(area)):
        raise ValueError(f"Time/data length mismatch in {path.name}")
    if not (np.all(np.isfinite(times)) and np.all(np.isfinite(point)) and np.all(np.isfinite(area))):
        raise ValueError(f"NaN/inf found in ERP input {path.name}")

    return {
        "times": times,
        "sfreq": sfreq,
        "point": np.asarray(point, dtype=float),
        "area": np.asarray(area, dtype=float),
        "filename": path.name,
    }


def load_all_erp():
    if not ERP_DIR.is_dir():
        raise FileNotFoundError(f"ERP folder not found: {ERP_DIR}")

    files = sorted(ERP_DIR.glob("*_PzCz.npz"))
    if not files:
        raise FileNotFoundError(f"No *_PzCz.npz files found in {ERP_DIR}")

    records = {}
    for path in files:
        m = ERP_FILE_RE.match(path.name)
        if not m:
            raise ValueError(
                f"Unexpected ERP filename in public input: {path.name}\n"
                "Expected Pxx_session1_PzCz.npz or Pxx_session2_PzCz.npz"
            )
        pid = m.group(1)
        session = int(m.group(2))
        if session in records.setdefault(pid, {}):
            raise ValueError(f"Duplicate ERP file for {pid} session{session}")
        records[pid][session] = load_erp_file(path, pid, session)

    participants = sorted(records, key=participant_sort_key)
    if len(participants) != EXPECTED_N:
        raise RuntimeError(f"ERP expected N={EXPECTED_N}, found N={len(participants)}: {participants}")

    for pid in participants:
        if set(records[pid]) != {1, 2}:
            raise RuntimeError(f"ERP incomplete sessions for {pid}: {sorted(records[pid])}")
        t1 = records[pid][1]["times"]
        t2 = records[pid][2]["times"]
        if len(t1) != len(t2) or not np.allclose(t1, t2):
            raise RuntimeError(f"ERP time-axis mismatch between sessions for {pid}")

    # Also require one common time axis and sampling frequency across all participants.
    ref_t = records[participants[0]][1]["times"]
    ref_fs = records[participants[0]][1]["sfreq"]
    for pid in participants:
        for session in (1, 2):
            d = records[pid][session]
            if len(d["times"]) != len(ref_t) or not np.allclose(d["times"], ref_t):
                raise RuntimeError(f"ERP time axis differs for {pid} session{session}")
            if not np.isclose(d["sfreq"], ref_fs):
                raise RuntimeError(f"ERP sfreq differs for {pid} session{session}")

    return participants, records


# =============================================================================
# 4. Load and validate anonymized alpha data
# =============================================================================

def load_alpha_array(path, expected_shape):
    if not path.is_file():
        raise FileNotFoundError(path)
    arr = np.asarray(np.load(path, allow_pickle=False), dtype=float).squeeze()
    if arr.shape != expected_shape:
        raise ValueError(f"Unexpected shape {arr.shape}, expected {expected_shape}: {path}")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"NaN/inf found in {path}")
    return arr


def load_all_alpha(expected_participants):
    if not ALPHA_DIR.is_dir():
        raise FileNotFoundError(f"Alpha folder not found: {ALPHA_DIR}")

    electrode_positions = load_alpha_array(ALPHA_DIR / "electrode_positions.npy", (31, 2))
    time_axis_ms = load_alpha_array(ALPHA_DIR / "time_axis_ms.npy", (2801,))

    folders = {}
    for path in sorted(ALPHA_DIR.iterdir()):
        if not path.is_dir():
            continue
        m = ALPHA_FOLDER_RE.match(path.name)
        if not m:
            # Unrelated folders are ignored; only anonymized Pxx_sessionx folders are inputs.
            continue
        pid = m.group(1)
        session = int(m.group(2))
        if session in folders.setdefault(pid, {}):
            raise ValueError(f"Duplicate alpha folder for {pid} session{session}")
        folders[pid][session] = path

    participants = sorted(folders, key=participant_sort_key)
    if participants != list(expected_participants):
        raise RuntimeError(
            "Participant set differs between ERP and alpha data.\n"
            f"ERP:   {list(expected_participants)}\n"
            f"Alpha: {participants}"
        )

    records = {}
    for pid in participants:
        if set(folders[pid]) != {1, 2}:
            raise RuntimeError(f"Alpha incomplete sessions for {pid}: {sorted(folders[pid])}")
        records[pid] = {}
        for session in (1, 2):
            folder = folders[pid][session]
            records[pid][session] = {
                "diff_point": load_alpha_array(folder / "diff_jiya.npy", (31,)),
                "diff_area": load_alpha_array(folder / "diff_fumo.npy", (31,)),
                "time_point_log10": load_alpha_array(folder / "timecourse_jiya.npy", (2801,)),
                "time_area_log10": load_alpha_array(folder / "timecourse_fumo.npy", (2801,)),
            }

    return electrode_positions, time_axis_ms, records


# =============================================================================
# 5. Load and validate anonymized behavior data
# =============================================================================

def load_behavior(expected_participants):
    if not BEHAVIOR_CSV.is_file():
        raise FileNotFoundError(f"Behavior CSV not found: {BEHAVIOR_CSV}")

    df = pd.read_csv(BEHAVIOR_CSV)
    required = {
        "subject_id", "experiment_id", "trial_index_in_file", "stim_type",
        "valid_response", "correct", "rt_s", "response_code", "response_label"
    }
    missing = required.difference(df.columns)
    if missing:
        raise RuntimeError(f"Behavior CSV missing columns: {sorted(missing)}")

    if "vhdr_path" in df.columns:
        raise RuntimeError("Public behavior CSV still contains vhdr_path; use the anonymized CSV.")

    # Direct read: no participant exclusion or selection.
    participants = sorted(df["subject_id"].astype(str).unique(), key=participant_sort_key)
    if participants != list(expected_participants):
        raise RuntimeError(
            "Participant set differs between ERP and behavior data.\n"
            f"ERP:      {list(expected_participants)}\n"
            f"Behavior: {participants}"
        )

    if len(participants) != EXPECTED_N:
        raise RuntimeError(f"Behavior expected N={EXPECTED_N}, found N={len(participants)}")

    # Verify experiment_id is anonymous and internally consistent.
    expected_exp = df.apply(
        lambda r: str(r["experiment_id"]).startswith(f"{r['subject_id']}_session"), axis=1
    )
    if not bool(expected_exp.all()):
        bad = df.loc[~expected_exp, ["subject_id", "experiment_id"]].head(10)
        raise RuntimeError(f"Behavior subject/session ID mismatch:\n{bad}")

    df = df[df["stim_type"].isin(["S1", "S2"])].copy()
    df["valid_response"] = pd.to_numeric(df["valid_response"], errors="raise").astype(int)
    df["correct"] = pd.to_numeric(df["correct"], errors="raise").astype(int)
    df["rt_s"] = pd.to_numeric(df["rt_s"], errors="coerce")
    return df


# =============================================================================
# 6. Fig. 3c -- grand-average ERP at Pz
# =============================================================================

def make_fig3c(participants, erp_records):
    out = ensure_dir(OUTPUT_ROOT / "Fig3c")
    times = erp_records[participants[0]][1]["times"]
    sfreq = erp_records[participants[0]][1]["sfreq"]
    win_points = max(int(ERP_SMOOTH_MS / 1000.0 * sfreq), 1)

    arrays = {}
    for session in (1, 2):
        for contactor in ("point", "area"):
            stack = np.stack([erp_records[p][session][contactor] for p in participants], axis=0)
            mean_raw = np.mean(stack, axis=0)
            sem_raw = sem(stack, axis=0)
            arrays[(session, contactor, "mean")] = moving_average_1d(mean_raw, win_points)
            arrays[(session, contactor, "sem")] = moving_average_1d(sem_raw, win_points)

    source = pd.DataFrame({
        "time_s": times,
        "session1_point_mean_uV": arrays[(1, "point", "mean")],
        "session1_point_sem_uV": arrays[(1, "point", "sem")],
        "session1_area_mean_uV": arrays[(1, "area", "mean")],
        "session1_area_sem_uV": arrays[(1, "area", "sem")],
        "session2_point_mean_uV": arrays[(2, "point", "mean")],
        "session2_point_sem_uV": arrays[(2, "point", "sem")],
        "session2_area_mean_uV": arrays[(2, "area", "mean")],
        "session2_area_sem_uV": arrays[(2, "area", "sem")],
    })
    source.to_csv(out / "Fig3c_source_data.csv", index=False, encoding="utf-8-sig")

    fig, axes = plt.subplots(2, 1, figsize=(5.3, 5.1), sharex=True, sharey=True)
    target_labels = {1: "Target: point contactor", 2: "Target: area contactor"}

    for session, ax in zip((1, 2), axes):
        pm = arrays[(session, "point", "mean")]
        pe = arrays[(session, "point", "sem")]
        am = arrays[(session, "area", "mean")]
        ae = arrays[(session, "area", "sem")]

        ax.fill_between(times, pm - pe, pm + pe, color=POINT_COLOR, alpha=0.18, linewidth=0)
        ax.fill_between(times, am - ae, am + ae, color=AREA_COLOR, alpha=0.18, linewidth=0)
        ax.plot(times, pm, color=POINT_COLOR, lw=1.25, label="point contactor")
        ax.plot(times, am, color=AREA_COLOR, lw=1.25, label="area contactor")
        ax.axhline(0, color="#888888", lw=0.65)
        ax.axvline(ACTUATOR_ONSET_S, color="#55A868", lw=0.8, ls=(0, (2, 2)),
                   label="contactor motion onset")
        ax.axvline(TACTILE_CONTACT_S, color="#CC8963", lw=0.8, ls=(0, (2, 2)),
                   label="tactile contact onset")

        ax.text(
            0.015, 0.965, target_labels[session], transform=ax.transAxes,
            ha="left", va="top", fontsize=8.0,
            bbox=dict(boxstyle="square,pad=0.12", facecolor="#E6E6E6", edgecolor="none")
        )
        ax.set_ylabel("Amplitude (μV)", fontsize=8.5)
        ax.set_xlim(*ERP_XLIM_S)
        ax.set_ylim(*ERP_YLIM_UV)
        ax.set_xticks(ERP_XTICKS_S)
        ax.tick_params(labelsize=7.3, direction="out", length=3, width=0.7)
        style_closed_frame(ax, linewidth=0.7)

    axes[0].set_title("Grand average ERP at Pz", fontsize=9.2, pad=3)
    axes[1].set_xlabel("Time (s)", fontsize=8.5)
    axes[1].legend(frameon=False, fontsize=6.8, loc="lower left", handlelength=2.0)
    fig.subplots_adjust(hspace=0.08, left=0.15, right=0.99, bottom=0.10, top=0.95)
    save_figure(fig, out, "Fig3c_grand_average_ERP_at_Pz")

    return source


# =============================================================================
# 7. Fig. 3d -- alpha-band scalp topographies
# =============================================================================

def make_fig3d(participants, electrode_positions, alpha_records):
    out = ensure_dir(OUTPUT_ROOT / "Fig3d")

    point_subject_maps = []
    area_subject_maps = []
    for pid in participants:
        point_subject_maps.append(
            (alpha_records[pid][1]["diff_point"] + alpha_records[pid][2]["diff_point"]) / 2.0
        )
        area_subject_maps.append(
            (alpha_records[pid][1]["diff_area"] + alpha_records[pid][2]["diff_area"]) / 2.0
        )

    point_subject_maps = np.stack(point_subject_maps, axis=0)
    area_subject_maps = np.stack(area_subject_maps, axis=0)
    point_group = np.mean(point_subject_maps, axis=0)
    area_group = np.mean(area_subject_maps, axis=0)

    source = pd.DataFrame({
        "electrode_index": np.arange(1, len(point_group) + 1),
        "position_x": electrode_positions[:, 0],
        "position_y": electrode_positions[:, 1],
        "point_contactor_post_minus_pre_uV2": point_group,
        "area_contactor_post_minus_pre_uV2": area_group,
    })
    source.to_csv(out / "Fig3d_source_data.csv", index=False, encoding="utf-8-sig")

    # Participant-level values are also saved for transparent reproduction.
    subj_rows = []
    for i, pid in enumerate(participants):
        for electrode_idx in range(point_subject_maps.shape[1]):
            subj_rows.append({
                "participant_id": pid,
                "electrode_index": electrode_idx + 1,
                "point_contactor_post_minus_pre_uV2": point_subject_maps[i, electrode_idx],
                "area_contactor_post_minus_pre_uV2": area_subject_maps[i, electrode_idx],
            })
    pd.DataFrame(subj_rows).to_csv(
        out / "Fig3d_individual_subject_data.csv", index=False, encoding="utf-8-sig"
    )

    all_data = np.concatenate([point_group, area_group])
    vmax_abs = float(max(abs(np.min(all_data)), abs(np.max(all_data)))) or 1e-12

    fig, axes = plt.subplots(1, 2, figsize=(5.0, 2.35))
    fig.subplots_adjust(left=0.02, right=0.86, bottom=0.18, top=0.80, wspace=0.10)

    im1, _ = mne.viz.plot_topomap(
        point_group, electrode_positions, axes=axes[0], cmap="coolwarm",
        sensors=True, contours=8, vlim=(-vmax_abs, vmax_abs), show=False
    )
    im2, _ = mne.viz.plot_topomap(
        area_group, electrode_positions, axes=axes[1], cmap="coolwarm",
        sensors=True, contours=8, vlim=(-vmax_abs, vmax_abs), show=False
    )
    axes[0].text(0.5, -0.10, "point contactor", transform=axes[0].transAxes,
                 ha="center", va="top", fontsize=8)
    axes[1].text(0.5, -0.10, "area contactor", transform=axes[1].transAxes,
                 ha="center", va="top", fontsize=8)
    fig.suptitle("Average α band (8-13 Hz) power change", fontsize=9.2, y=0.96)
    cax = fig.add_axes([0.88, 0.18, 0.025, 0.62])
    cbar = fig.colorbar(im1, cax=cax)
    cbar.ax.tick_params(labelsize=7)
    cbar.set_label("Power change (μV²)", fontsize=8)
    save_figure(fig, out, "Fig3d_alpha_topography")

    return source


# =============================================================================
# 8. Fig. 3e -- point/area identification confusion matrix
# =============================================================================

def make_fig3e(behavior_df):
    out = ensure_dir(OUTPUT_ROOT / "Fig3e")

    df = behavior_df.copy()
    df["response_label_inferred"] = df.apply(infer_response_label, axis=1)
    valid = df[(df["valid_response"] == 1) & (df["response_label_inferred"].isin(["S1", "S2"]))].copy()

    counts = pd.crosstab(valid["stim_type"], valid["response_label_inferred"]).reindex(
        index=["S1", "S2"], columns=["S1", "S2"], fill_value=0
    )
    percentages = counts.div(counts.sum(axis=1), axis=0) * 100.0

    rows = []
    mapping = {"S1": "point contactor", "S2": "area contactor"}
    for true_label in ("S1", "S2"):
        for pred_label in ("S1", "S2"):
            rows.append({
                "true_contactor": mapping[true_label],
                "predicted_contactor": mapping[pred_label],
                "trial_count": int(counts.loc[true_label, pred_label]),
                "row_percent": float(percentages.loc[true_label, pred_label]),
            })
    source = pd.DataFrame(rows)
    source.to_csv(out / "Fig3e_source_data.csv", index=False, encoding="utf-8-sig")

    matrix = counts.to_numpy()
    matrix_percent = percentages.to_numpy()

    fig, ax = plt.subplots(figsize=(3.15, 3.05))
    im = ax.imshow(matrix, cmap="Blues")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Trial count", fontsize=8)
    cbar.ax.tick_params(labelsize=7)

    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["point", "area"], fontsize=7.5)
    ax.set_yticklabels(["point", "area"], fontsize=7.5)
    ax.set_xlabel("Predicted contactor", fontsize=8)
    ax.set_ylabel("True contactor", fontsize=8)

    max_val = matrix.max() if matrix.size else 1
    for i in range(2):
        for j in range(2):
            count = matrix[i, j]
            pct = matrix_percent[i, j]
            ax.text(
                j, i, f"{count}\n{pct:.1f}%", ha="center", va="center",
                color="white" if count > max_val / 2 else "black",
                fontsize=8.2
            )
    style_closed_frame(ax, linewidth=0.7)
    fig.tight_layout(pad=0.4)
    save_figure(fig, out, "Fig3e_confusion_matrix")

    accuracy_point = 100.0 * counts.loc["S1", "S1"] / counts.loc["S1"].sum()
    accuracy_area = 100.0 * counts.loc["S2", "S2"] / counts.loc["S2"].sum()
    return source, float(accuracy_point), float(accuracy_area)


# =============================================================================
# 9. Fig. 3f -- response-time distributions
# =============================================================================

def make_fig3f(behavior_df):
    out = ensure_dir(OUTPUT_ROOT / "Fig3f")

    rt = behavior_df[
        (behavior_df["valid_response"] == 1) &
        (behavior_df["correct"] == 1) &
        behavior_df["rt_s"].notna() &
        (behavior_df["rt_s"] >= RT_LOWER_S) &
        (behavior_df["rt_s"] <= RT_UPPER_S)
    ].copy()

    rt["contactor"] = rt["stim_type"].map({"S1": "point contactor", "S2": "area contactor"})
    source_cols = [
        "subject_id", "experiment_id", "trial_index_in_file", "contactor", "rt_s"
    ]
    source = rt[source_cols].rename(columns={"subject_id": "participant_id"})
    source.to_csv(out / "Fig3f_source_data.csv", index=False, encoding="utf-8-sig")

    point = rt.loc[rt["stim_type"] == "S1", "rt_s"].to_numpy(dtype=float)
    area = rt.loc[rt["stim_type"] == "S2", "rt_s"].to_numpy(dtype=float)

    # Descriptive values reported in the manuscript are trial-level mean ± s.d.
    point_mean = float(np.mean(point))
    point_sd = float(np.std(point, ddof=1))
    area_mean = float(np.mean(area))
    area_sd = float(np.std(area, ddof=1))

    # Significance is evaluated at the participant level to avoid treating trials
    # from the same participant as independent observations.
    participant_means = rt.groupby(["subject_id", "stim_type"])["rt_s"].mean().unstack()
    participant_means = participant_means.reindex(columns=["S1", "S2"]).dropna()
    if len(participant_means) != EXPECTED_N:
        raise RuntimeError(
            f"RT participant-level paired comparison expected N={EXPECTED_N}, "
            f"found N={len(participant_means)}"
        )
    t_res = stats.ttest_rel(participant_means["S1"], participant_means["S2"])
    p_paired = float(t_res.pvalue)

    stats_table = pd.DataFrame([{
        "N_participants": len(participant_means),
        "point_trials_n": len(point),
        "point_mean_s": point_mean,
        "point_sd_s": point_sd,
        "area_trials_n": len(area),
        "area_mean_s": area_mean,
        "area_sd_s": area_sd,
        "paired_participant_t": float(t_res.statistic),
        "paired_participant_p_two_sided": p_paired,
    }])
    stats_table.to_csv(out / "Fig3f_statistics.csv", index=False, encoding="utf-8-sig")
    participant_means.rename(columns={"S1": "point_mean_s", "S2": "area_mean_s"}).reset_index().rename(
        columns={"subject_id": "participant_id"}
    ).to_csv(out / "Fig3f_participant_means.csv", index=False, encoding="utf-8-sig")

    fig, ax = plt.subplots(figsize=(2.75, 3.05))
    vp = ax.violinplot(
        [point, area], positions=[1, 2], widths=0.70,
        showmeans=False, showmedians=False, showextrema=False
    )
    for body in vp["bodies"]:
        body.set_facecolor("#7FB3D5")
        body.set_edgecolor("none")
        body.set_alpha(0.82)

    ax.scatter([1, 2], [point_mean, area_mean], s=16, marker="s", color="black", zorder=5)
    ax.set_xticks([1, 2])
    ax.set_xticklabels(["point\ncontactor", "area\ncontactor"], fontsize=7.5)
    ax.set_ylabel("Response time (s)", fontsize=8)
    ax.set_xlim(0.55, 2.45)
    ax.set_ylim(0.45, 2.12)

    y = 2.00
    h = 0.035
    ax.plot([1, 1, 2, 2], [y, y + h, y + h, y], color="black", lw=0.75)
    ax.text(1.5, y + h + 0.015, significance_label(p_paired), ha="center", va="bottom", fontsize=7.5)

    style_closed_frame(ax, linewidth=0.7)
    ax.tick_params(labelsize=7.2)
    fig.tight_layout(pad=0.5)
    save_figure(fig, out, "Fig3f_response_time_violin")

    return source, stats_table.iloc[0].to_dict()


# =============================================================================
# 10. Extended Data Fig. 5e -- participant-level paired ERP
# =============================================================================

def window_mean(times, waveform, window=ERP_WINDOW_S):
    mask = (times >= window[0]) & (times <= window[1])
    if not np.any(mask):
        raise ValueError(f"Window {window} is outside the ERP time axis")
    return float(np.mean(np.asarray(waveform, dtype=float)[mask]))


def make_edfig5e(participants, erp_records):
    out = ensure_dir(OUTPUT_ROOT / "EDFig5e")
    rows = []

    for pid in participants:
        s1 = erp_records[pid][1]
        s2 = erp_records[pid][2]
        times = s1["times"]
        point_erp = (s1["point"] + s2["point"]) / 2.0
        area_erp = (s1["area"] + s2["area"]) / 2.0
        point_value = window_mean(times, point_erp)
        area_value = window_mean(times, area_erp)
        rows.append({
            "participant_id": pid,
            "point_contactor_mean_uV": point_value,
            "area_contactor_mean_uV": area_value,
            "point_minus_area_uV": point_value - area_value,
        })

    source = pd.DataFrame(rows).sort_values("participant_id", key=lambda x: x.map(participant_sort_key))
    source.to_csv(out / "EDFig5e_source_data.csv", index=False, encoding="utf-8-sig")

    point_values = source["point_contactor_mean_uV"].to_numpy()
    area_values = source["area_contactor_mean_uV"].to_numpy()
    differences = point_values - area_values
    t_res = stats.ttest_rel(point_values, area_values)
    p_two = float(t_res.pvalue)

    stats_table = pd.DataFrame([{
        "N": len(source),
        "window_start_s": ERP_WINDOW_S[0],
        "window_end_s": ERP_WINDOW_S[1],
        "point_mean_uV": float(np.mean(point_values)),
        "point_sem_uV": float(sem(point_values, axis=0)),
        "area_mean_uV": float(np.mean(area_values)),
        "area_sem_uV": float(sem(area_values, axis=0)),
        "point_minus_area_mean_uV": float(np.mean(differences)),
        "point_minus_area_sem_uV": float(sem(differences, axis=0)),
        "paired_t": float(t_res.statistic),
        "paired_p_two_sided": p_two,
    }])
    stats_table.to_csv(out / "EDFig5e_statistics.csv", index=False, encoding="utf-8-sig")

    # Plot style retained from the final paired-ERP program.
    fig, ax = plt.subplots(figsize=(4.10, 3.25))
    n = len(source)
    point_x = np.zeros(n)
    area_x = np.ones(n)

    for p, a in zip(point_values, area_values):
        ax.plot([0, 1], [p, a], color=PAIR_LINE_COLOR, lw=0.60, alpha=0.68, zorder=0)

    for position, values, color in (
        (0, point_values, POINT_COLOR),
        (1, area_values, AREA_COLOR),
    ):
        ax.boxplot(
            [values], positions=[position], widths=0.38,
            patch_artist=True, showfliers=False, whis=1.5,
            boxprops={"facecolor": "none", "edgecolor": color, "linewidth": 0.75},
            medianprops={"color": color, "linewidth": 1.10},
            whiskerprops={"color": color, "linewidth": 0.70},
            capprops={"color": color, "linewidth": 0.70},
            zorder=1,
        )

    ax.scatter(point_x, point_values, s=20, facecolor=POINT_COLOR, edgecolor="white", linewidth=0.45, zorder=3)
    ax.scatter(area_x, area_values, s=20, facecolor=AREA_COLOR, edgecolor="white", linewidth=0.45, zorder=3)

    all_values = np.concatenate([point_values, area_values])
    value_range = float(np.ptp(all_values))
    if value_range == 0:
        value_range = max(abs(float(np.mean(all_values))), 1.0) * 0.2
    bracket_bottom = float(np.max(all_values) + 0.060 * value_range)
    bracket_height = 0.022 * value_range
    ax.plot(
        [0, 0, 1, 1],
        [bracket_bottom, bracket_bottom + bracket_height, bracket_bottom + bracket_height, bracket_bottom],
        color="black", lw=0.85, clip_on=False,
    )
    ax.text(0.5, bracket_bottom + 1.20 * bracket_height, significance_label(p_two),
            ha="center", va="bottom", fontsize=10)

    ax.set_xlim(-0.42, 1.42)
    ax.set_ylim(float(np.min(all_values) - 0.065 * value_range), bracket_bottom + 2.65 * bracket_height)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Point\ncontactor", "Area\ncontactor"], fontsize=9)
    ax.set_ylabel(f"Mean ERP amplitude at {ERP_CHANNEL} (µV)", fontsize=9)
    style_closed_frame(ax, linewidth=0.8)
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.tick_params(labelsize=8)
    fig.tight_layout(pad=0.65)
    save_figure(fig, out, "EDFig5e_ERP_Pz_point_vs_area_paired_0.60-1.10s")

    return source, stats_table.iloc[0].to_dict()


# =============================================================================
# 11. Extended Data Fig. 5f -- alpha time course
# =============================================================================

def make_edfig5f(participants, time_axis_ms, alpha_records):
    out = ensure_dir(OUTPUT_ROOT / "EDFig5f")

    point_curves = []
    area_curves = []
    for pid in participants:
        # Stored curves are log10 power. Reverse only that final transform,
        # exactly as in the supplied final ED Fig. 5f program.
        s1_point = np.power(10.0, alpha_records[pid][1]["time_point_log10"]) - 1e-12
        s2_point = np.power(10.0, alpha_records[pid][2]["time_point_log10"]) - 1e-12
        s1_area = np.power(10.0, alpha_records[pid][1]["time_area_log10"]) - 1e-12
        s2_area = np.power(10.0, alpha_records[pid][2]["time_area_log10"]) - 1e-12
        point_curves.append((s1_point + s2_point) / 2.0)
        area_curves.append((s1_area + s2_area) / 2.0)

    point_curves = np.asarray(point_curves, dtype=float)
    area_curves = np.asarray(area_curves, dtype=float)
    point_mean = np.mean(point_curves, axis=0)
    point_sem = sem(point_curves, axis=0)
    area_mean = np.mean(area_curves, axis=0)
    area_sem = sem(area_curves, axis=0)

    source = pd.DataFrame({
        "time_ms": time_axis_ms,
        "point_contactor_mean_uV2": point_mean,
        "point_contactor_sem_uV2": point_sem,
        "area_contactor_mean_uV2": area_mean,
        "area_contactor_sem_uV2": area_sem,
    })
    source.to_csv(out / "EDFig5f_source_data.csv", index=False, encoding="utf-8-sig")

    individual = pd.DataFrame({"time_ms": time_axis_ms})
    for i, pid in enumerate(participants):
        individual[f"{pid}_point_uV2"] = point_curves[i]
        individual[f"{pid}_area_uV2"] = area_curves[i]
    individual.to_csv(out / "EDFig5f_individual_subject_data.csv", index=False, encoding="utf-8-sig")

    fig, ax = plt.subplots(figsize=(4.35, 3.35))
    window_grey = "#8F969D"
    ax.axvspan(ALPHA_PRE_WINDOW_MS[0], ALPHA_PRE_WINDOW_MS[1], color=window_grey, alpha=0.075, linewidth=0, zorder=0)
    ax.axvspan(ALPHA_POST_WINDOW_MS[0], ALPHA_POST_WINDOW_MS[1], color=window_grey, alpha=0.075, linewidth=0, zorder=0)

    ax.fill_between(time_axis_ms, point_mean - point_sem, point_mean + point_sem,
                    color=POINT_COLOR, alpha=0.18, linewidth=0, zorder=1)
    ax.fill_between(time_axis_ms, area_mean - area_sem, area_mean + area_sem,
                    color=AREA_COLOR, alpha=0.18, linewidth=0, zorder=1)
    ax.plot(time_axis_ms, point_mean, color=POINT_COLOR, lw=1.8, label="Point contactor", zorder=3)
    ax.plot(time_axis_ms, area_mean, color=AREA_COLOR, lw=1.8, label="Area contactor", zorder=3)

    visible = (time_axis_ms >= ALPHA_XLIM_MS[0]) & (time_axis_ms <= ALPHA_XLIM_MS[1])
    visible_lower = np.concatenate([(point_mean - point_sem)[visible], (area_mean - area_sem)[visible]])
    visible_upper = np.concatenate([(point_mean + point_sem)[visible], (area_mean + area_sem)[visible]])
    y_min = float(np.min(visible_lower))
    y_max = float(np.max(visible_upper))
    y_range = max(y_max - y_min, 1e-12)
    ax.set_ylim(y_min - 0.06 * y_range, y_max + 0.14 * y_range)

    ax.axvline(0, color="#3F3F3F", lw=1.0, ls=(0, (4, 3)), zorder=2)
    ax.axvline(400, color="#777777", lw=0.9, ls=":", zorder=2)

    y0, y1 = ax.get_ylim()
    y_text = y1 - 0.025 * (y1 - y0)
    ax.text(np.mean(ALPHA_PRE_WINDOW_MS), y_text, "Pre window", ha="center", va="top", fontsize=6.5, color="#777777")
    ax.text(np.mean(ALPHA_POST_WINDOW_MS), y_text, "Post window", ha="center", va="top", fontsize=6.5, color="#777777")
    ax.text(-15, y_text - 0.11 * (y1 - y0), "Actuator activation", ha="right", va="top", fontsize=6.3, color="#444444", rotation=90)
    ax.text(415, y_text - 0.11 * (y1 - y0), "Scalp contact", ha="left", va="top", fontsize=6.3, color="#666666", rotation=90)

    style_closed_frame(ax, linewidth=0.8)
    ax.set_xlim(*ALPHA_XLIM_MS)
    ax.set_xlabel("Time (ms)", fontsize=9)
    ax.set_ylabel(r"Alpha-band power ($µV^2$)", fontsize=9)
    ax.tick_params(labelsize=8)
    ax.legend(frameon=False, fontsize=7.5, loc="lower left", title=f"Mean ± s.e.m., N={len(participants)}", title_fontsize=7.5)
    fig.tight_layout(pad=0.5)
    save_figure(fig, out, "EDFig5f_alpha_timecourse_point_area_mean_SEM")

    return source


# =============================================================================
# 12. Manuscript-value checks and summary
# =============================================================================

def check_close(name, calculated, expected, atol):
    if not np.isclose(float(calculated), float(expected), atol=atol, rtol=0):
        raise RuntimeError(
            f"Manuscript validation failed for {name}: calculated={calculated}, "
            f"expected≈{expected} (tolerance {atol})."
        )


def validate_against_manuscript(ed5e_stats, accuracy_point, accuracy_area, fig3f_stats):
    check_close("ERP point mean", ed5e_stats["point_mean_uV"], MANUSCRIPT_CHECKS["erp_point_mean_uV"], 0.01)
    check_close("ERP point SEM", ed5e_stats["point_sem_uV"], MANUSCRIPT_CHECKS["erp_point_sem_uV"], 0.01)
    check_close("ERP area mean", ed5e_stats["area_mean_uV"], MANUSCRIPT_CHECKS["erp_area_mean_uV"], 0.01)
    check_close("ERP area SEM", ed5e_stats["area_sem_uV"], MANUSCRIPT_CHECKS["erp_area_sem_uV"], 0.01)
    check_close("ERP paired t", ed5e_stats["paired_t"], MANUSCRIPT_CHECKS["erp_t"], 0.01)
    check_close("ERP paired P", ed5e_stats["paired_p_two_sided"], MANUSCRIPT_CHECKS["erp_p_two_sided"], 0.001)
    check_close("Point accuracy", accuracy_point, MANUSCRIPT_CHECKS["accuracy_point_percent"], 0.05)
    check_close("Area accuracy", accuracy_area, MANUSCRIPT_CHECKS["accuracy_area_percent"], 0.05)
    check_close("Point RT mean", fig3f_stats["point_mean_s"], MANUSCRIPT_CHECKS["rt_point_mean_s"], 0.0005)
    check_close("Point RT SD", fig3f_stats["point_sd_s"], MANUSCRIPT_CHECKS["rt_point_sd_s"], 0.0005)
    check_close("Area RT mean", fig3f_stats["area_mean_s"], MANUSCRIPT_CHECKS["rt_area_mean_s"], 0.0005)
    check_close("Area RT SD", fig3f_stats["area_sd_s"], MANUSCRIPT_CHECKS["rt_area_sd_s"], 0.0005)


def write_summary(participants, ed5e_stats, accuracy_point, accuracy_area, fig3f_stats):
    path = OUTPUT_ROOT / "reproduction_summary.txt"
    with path.open("w", encoding="utf-8") as f:
        f.write("Public reproduction summary\n")
        f.write("=" * 72 + "\n\n")
        f.write(f"Participants (N={len(participants)}): {', '.join(participants)}\n")
        f.write("No participant exclusion list or participant-level filtering was used.\n\n")
        f.write("ERP / Extended Data Fig. 5e (mean ± s.e.m.)\n")
        f.write(f"Point: {ed5e_stats['point_mean_uV']:.6f} ± {ed5e_stats['point_sem_uV']:.6f} µV\n")
        f.write(f"Area : {ed5e_stats['area_mean_uV']:.6f} ± {ed5e_stats['area_sem_uV']:.6f} µV\n")
        f.write(f"Paired two-sided t-test: t={ed5e_stats['paired_t']:.6f}, P={ed5e_stats['paired_p_two_sided']:.8f}\n\n")
        f.write("Fig. 3e recognition accuracy (valid responses)\n")
        f.write(f"Point: {accuracy_point:.6f}%\n")
        f.write(f"Area : {accuracy_area:.6f}%\n\n")
        f.write("Fig. 3f response time (trial-level descriptive mean ± s.d.)\n")
        f.write(f"Point: {fig3f_stats['point_mean_s']:.6f} ± {fig3f_stats['point_sd_s']:.6f} s; n={int(fig3f_stats['point_trials_n'])}\n")
        f.write(f"Area : {fig3f_stats['area_mean_s']:.6f} ± {fig3f_stats['area_sd_s']:.6f} s; n={int(fig3f_stats['area_trials_n'])}\n")
        f.write(
            "Participant-level paired RT test used for the significance label: "
            f"t={fig3f_stats['paired_participant_t']:.6f}, "
            f"P={fig3f_stats['paired_participant_p_two_sided']:.8f}\n\n"
        )
        f.write("Manuscript numerical validation: PASS\n")
        f.write("All six figure source-data CSV files were written separately.\n")
    return path


# =============================================================================
# 13. Main
# =============================================================================

def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    ensure_dir(OUTPUT_ROOT)

    print("Loading anonymized public data...")
    participants, erp_records = load_all_erp()
    electrode_positions, time_axis_ms, alpha_records = load_all_alpha(participants)
    behavior_df = load_behavior(participants)

    print(f"Validated participant set: N={len(participants)} -> {', '.join(participants)}")
    print("No participant exclusion list is used.")

    print("Generating Fig. 3c...")
    make_fig3c(participants, erp_records)

    print("Generating Fig. 3d...")
    make_fig3d(participants, electrode_positions, alpha_records)

    print("Generating Fig. 3e...")
    _, accuracy_point, accuracy_area = make_fig3e(behavior_df)

    print("Generating Fig. 3f...")
    _, fig3f_stats = make_fig3f(behavior_df)

    print("Generating Extended Data Fig. 5e...")
    _, ed5e_stats = make_edfig5e(participants, erp_records)

    print("Generating Extended Data Fig. 5f...")
    make_edfig5f(participants, time_axis_ms, alpha_records)

    validate_against_manuscript(ed5e_stats, accuracy_point, accuracy_area, fig3f_stats)
    summary_path = write_summary(participants, ed5e_stats, accuracy_point, accuracy_area, fig3f_stats)

    print("\nALL ANALYSES COMPLETED")
    print(f"Output folder: {OUTPUT_ROOT}")
    print(f"Summary: {summary_path}")
    print("Manuscript numerical validation: PASS")


if __name__ == "__main__":
    main()
