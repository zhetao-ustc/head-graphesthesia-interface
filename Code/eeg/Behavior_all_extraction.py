# -*- coding: utf-8 -*-
"""
Batch extraction of S1/S2 behavioral trials from BrainVision .vhdr files.

Expected anonymous folder structure:
raw_EEG/
├─ P1_session1/
│  ├─ Untitled.vhdr
│  ├─ Untitled.eeg
│  └─ Untitled.vmrk
├─ P1_session2/
│  └─ ...
└─ P2_session1/
   └─ ...

Marker logic:
Stimulus/S  1 = S1 stimulus
Stimulus/S  2 = S2 stimulus
Stimulus/S  3 = empty stimulus

Stimulus/S 31 = S1 correct response
Stimulus/S 32 = S2 correct response
Stimulus/S 33 = empty correct response

Stimulus/S 41 = S1 incorrect response
Stimulus/S 42 = S2 incorrect response
Stimulus/S 43 = empty incorrect response

The script recursively scans all .vhdr files, extracts S1/S2 trial-level
behavioral data, and saves all_auto_vhdr_behavior_trials.csv.
"""

import os
import re
import numpy as np
import pandas as pd
import mne


# ============================================================
# 1. Path settings
# ============================================================

EEG_DATA_DIR = r"path/to/raw_EEG"

SAVE_ROOT = os.path.join(EEG_DATA_DIR, "RT_behavior_trial_level_results")
SAVE_DIR = os.path.join(SAVE_ROOT, "auto_all_vhdr_RT_boxplot")
os.makedirs(SAVE_DIR, exist_ok=True)


# ============================================================
# 2. Automatic scan settings
# ============================================================

AUTO_FIND_ALL_VHDR = True

SKIP_DIR_KEYWORDS = [
    "RT_behavior_trial_level_results",
    "__pycache__",
    ".git",
]

STOP_RESPONSE_SEARCH_AT_NEXT_STIMULUS = True


# ============================================================
# 3. Marker definitions
# ============================================================

STIM_CODES = {
    1: "S1",
    2: "S2",
    3: "Empty",
}

RESPONSE_CODES = {
    31: "S1_correct",
    32: "S2_correct",
    33: "Empty_correct",
    41: "S1_incorrect",
    42: "S2_incorrect",
    43: "Empty_incorrect",
}

VALID_STIM_CODES = set(STIM_CODES.keys())
VALID_RESPONSE_CODES = set(RESPONSE_CODES.keys())

TARGET_STIM_CODES = {1, 2}


# ============================================================
# 4. Utility functions
# ============================================================

def should_skip_dir(dir_path):
    """Return True if a directory should be skipped during recursive scanning."""
    norm = dir_path.replace("\\", "/")
    return any(key in norm for key in SKIP_DIR_KEYWORDS)


def find_all_vhdr_files(root_dir):
    """Recursively find all .vhdr files under root_dir."""
    vhdr_files = []

    for current_root, dirs, files in os.walk(root_dir):
        dirs[:] = [
            d for d in dirs
            if not should_skip_dir(os.path.join(current_root, d))
        ]

        if should_skip_dir(current_root):
            continue

        for file in files:
            if file.lower().endswith(".vhdr"):
                vhdr_files.append(os.path.join(current_root, file))

    vhdr_files = sorted(vhdr_files)
    return vhdr_files


def parse_marker_code(description):
    """
    Extract the numeric marker code from a BrainVision annotation description.

    Examples:
    'Stimulus/S  1' -> 1
    'Stimulus/S 31' -> 31
    'Response/R  1' -> 1
    """
    desc = str(description)

    m = re.search(r"S\s*([0-9]+)", desc)
    if m:
        return int(m.group(1))

    m = re.search(r"R\s*([0-9]+)", desc)
    if m:
        return int(m.group(1))

    nums = re.findall(r"[0-9]+", desc)
    if nums:
        return int(nums[-1])

    return None


def get_experiment_and_subject_id(vhdr_path):
    """
    Generate experiment_id and subject_id from the anonymous recording folder.

    Expected folder format:
    P1_session1, P1_session2, P2_session1, ...

    Example:
    P15_session2 -> experiment_id='P15_session2', subject_id='P15'
    """
    experiment_id = os.path.basename(os.path.dirname(vhdr_path))

    match = re.fullmatch(r"(P[0-9]+)_session[0-9]+", experiment_id)
    if match is None:
        raise ValueError(
            f"Unexpected recording folder name: {experiment_id}. "
            "Expected format such as P1_session1."
        )

    subject_id = match.group(1)
    return experiment_id, subject_id


def infer_response_from_code(stim_code, response_code):
    """
    Infer response_label and correctness from stimulus and response codes.
    """
    if response_code is None or pd.isna(response_code):
        return "No response", 0

    try:
        response_code = int(response_code)
    except Exception:
        return "No response", 0

    if stim_code == 1:
        if response_code == 31:
            return "S1", 1
        elif response_code == 41:
            return "S2", 0
        else:
            return "Other", 0

    if stim_code == 2:
        if response_code == 32:
            return "S2", 1
        elif response_code == 42:
            return "S1", 0
        else:
            return "Other", 0

    return "Other", 0


# ============================================================
# 5. Extract trials from one .vhdr file
# ============================================================

def extract_behavior_trials_from_vhdr(vhdr_path):
    """
    Extract S1/S2 trial-level behavioral information from one .vhdr file.
    """
    experiment_id, subject_id = get_experiment_and_subject_id(vhdr_path)

    print(f"\nReading: {experiment_id}")
    print(vhdr_path)

    raw = mne.io.read_raw_brainvision(
        vhdr_path,
        preload=False,
        verbose=False
    )

    annotations = raw.annotations

    events = []
    for onset, duration, desc in zip(
        annotations.onset,
        annotations.duration,
        annotations.description
    ):
        code = parse_marker_code(desc)
        events.append({
            "onset_s": float(onset),
            "duration_s": float(duration),
            "description": str(desc),
            "code": code,
        })

    events_df = pd.DataFrame(events)
    events_df = events_df.sort_values("onset_s").reset_index(drop=True)

    trials = []
    trial_idx = 0

    for i, row in events_df.iterrows():
        stim_code = row["code"]

        if stim_code not in TARGET_STIM_CODES:
            continue

        trial_idx += 1
        stim_onset = float(row["onset_s"])
        stim_type = STIM_CODES.get(stim_code, "Unknown")

        response_code = np.nan
        response_marker = ""
        response_onset = np.nan
        rt_s = np.nan
        valid_response = 0

        next_stim_onset = np.inf
        if STOP_RESPONSE_SEARCH_AT_NEXT_STIMULUS:
            for j in range(i + 1, len(events_df)):
                next_code = events_df.loc[j, "code"]
                if next_code in VALID_STIM_CODES:
                    next_stim_onset = float(events_df.loc[j, "onset_s"])
                    break

        for j in range(i + 1, len(events_df)):
            candidate_code = events_df.loc[j, "code"]
            candidate_onset = float(events_df.loc[j, "onset_s"])

            if STOP_RESPONSE_SEARCH_AT_NEXT_STIMULUS and candidate_onset >= next_stim_onset:
                break

            if candidate_code in VALID_RESPONSE_CODES:
                response_code = int(candidate_code)
                response_marker = str(events_df.loc[j, "description"])
                response_onset = candidate_onset
                rt_s = response_onset - stim_onset
                valid_response = 1
                break

        response_label, correct = infer_response_from_code(
            stim_code,
            response_code
        )

        trials.append({
            "subject_id": subject_id,
            "experiment_id": experiment_id,
            "vhdr_path": vhdr_path,
            "trial_index_in_file": trial_idx,
            "stim_code": stim_code,
            "stim_type": stim_type,
            "stim_onset_s": stim_onset,
            "response_code": response_code,
            "response_marker": response_marker,
            "response_onset_s": response_onset,
            "rt_s": rt_s,
            "valid_response": valid_response,
            "response_label": response_label,
            "correct": correct,
        })

    trials_df = pd.DataFrame(trials)

    print(f"  Extracted S1/S2 trials: {len(trials_df)}")

    if len(trials_df) > 0:
        print(trials_df["stim_type"].value_counts().sort_index())

    return trials_df


# ============================================================
# 6. Automatically read all .vhdr files
# ============================================================

if AUTO_FIND_ALL_VHDR:
    VHDR_FILES = find_all_vhdr_files(EEG_DATA_DIR)
else:
    VHDR_FILES = []

print("\n===== Automatically found .vhdr files =====")
print(f"Number of files: {len(VHDR_FILES)}")

for p in VHDR_FILES:
    print(p)

if len(VHDR_FILES) == 0:
    raise RuntimeError(
        "No .vhdr files were found. Please check EEG_DATA_DIR."
    )


# ============================================================
# 7. Batch extraction
# ============================================================

all_trials = []
failed_files = []

for vhdr_path in VHDR_FILES:
    try:
        trials_df = extract_behavior_trials_from_vhdr(vhdr_path)
        all_trials.append(trials_df)

    except Exception as e:
        print("\nFailed to read:")
        print(vhdr_path)
        print(e)
        failed_files.append({
            "vhdr_path": vhdr_path,
            "error": str(e),
        })

if len(all_trials) == 0:
    raise RuntimeError(
        "All .vhdr files failed to load; no trials were extracted."
    )

df_all = pd.concat(all_trials, ignore_index=True)


# ============================================================
# 8. Save the trial-level behavioral data
# ============================================================

all_trials_csv = os.path.join(
    SAVE_DIR,
    "all_auto_vhdr_behavior_trials.csv"
)

df_all.to_csv(
    all_trials_csv,
    index=False,
    encoding="utf-8-sig"
)

print("\n===== Trial extraction complete =====")
print(f"Total trials: {len(df_all)}")
print(f"Saved: {all_trials_csv}")

if len(failed_files) > 0:
    print(f"Warning: {len(failed_files)} .vhdr file(s) failed to load.")
