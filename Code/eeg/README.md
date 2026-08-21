# EEG preprocessing and behavioral extraction

This folder contains the single-recording preprocessing and behavioral extraction scripts used for the EEG experiments.

## Files

### `ERP_single_preprocessing.py`
Preprocesses one BrainVision EEG recording for ERP analysis.

Main steps include:
- loading the `.vhdr` recording;
- cropping the initial recording period;
- setting the standard 10–20 montage;
- bad-channel interpolation and TP9/TP10 re-referencing;
- band-pass and 50-Hz notch filtering;
- manual ICA-based artifact rejection;
- epoch extraction for S1 and S2;
- rejection of high-amplitude trials;
- calculation of condition-averaged ERPs;
- export of Pz/Cz evoked and single-trial data for subsequent group analysis.

The script also plots all-channel ERPs for single-recording quality checking.

### `Alpha_band_single_preprocessing.py`
Preprocesses one BrainVision EEG recording for alpha-band analysis.

Main steps include:
- the same basic EEG preprocessing and manual artifact inspection;
- extraction of S1 and S2 epochs;
- calculation of alpha-band (8–13 Hz) power before and after stimulation;
- calculation of post-minus-pre alpha-power changes for scalp topography;
- Morlet-wavelet calculation of alpha-band time courses;
- export of the processed alpha data used for subsequent group analysis.

Main outputs include:
- `diff_jiya.npy`
- `diff_fumo.npy`
- `timecourse_jiya.npy`
- `timecourse_fumo.npy`
- `electrode_positions.npy`
- `time_axis_ms.npy`

### `Behavior_all_extraction.py`
Batch-extracts trial-level behavioral information from the BrainVision event markers.

The script recursively scans the raw EEG directory, identifies S1/S2 stimulus markers and their corresponding response markers, and extracts:
- stimulus and response codes;
- stimulus and response onset times;
- reaction time;
- valid-response status;
- response label;
- trial correctness.

The combined trial-level output is saved as:

`all_auto_vhdr_behavior_trials.csv`

## Input organization

The scripts use anonymized recording folders such as:

```text
raw_EEG/
├─ P1_session1/
│  ├─ Untitled.vhdr
│  ├─ Untitled.eeg
│  └─ Untitled.vmrk
├─ P1_session2/
│  └─ ...
└─ P2_session1/
   └─ ...
```

For the single-recording ERP and alpha scripts, change the recording ID to select the recording to process. For the behavioral script, all `.vhdr` files under the specified raw-data directory are scanned automatically.

## Requirements

Python packages used by these scripts include:

- `mne`
- `numpy`
- `pandas`
- `matplotlib`

These scripts generate the processed EEG and behavioral inputs used by the downstream group-level reproduction code.
