# EEG experiment control and data processing

This folder contains the experimental control and EEG-processing code used for the tactile oddball experiment.

## Contents

### `E-Prime/`
Contains the E-Prime 3 experiment used to run the EEG oddball paradigm.

- `EEG_oddball_experiment.es3`: E-Prime experiment source file.
- `EEG_oddball_experiment.ebs3`: generated E-Prime script.

The experiment controls trial presentation, sends stimulation commands, and records participant responses and experimental timing. These are native E-Prime 3 files and should be opened with E-Studio/E-Prime rather than interpreted from the GitHub text preview.

### `STM32_EEG_stimulation_SMA_and_servo_motor_control/`
Contains the STM32 firmware used for tactile stimulation during the EEG experiment.

The controller receives serial commands from the E-Prime experimental setup and controls:
- the SMA-driven bistable tactile contactor; and
- the servo-based switching mechanism used to select the commanded mechanical contact configuration.

The commanded servo/blade position is mapped to predefined PWM values, which drive the servo to the corresponding position.

### `ERP_single_preprocessing.py`
Single-recording preprocessing for ERP analysis.

Main steps include:
- loading BrainVision EEG data;
- cropping the initial recording period;
- setting the standard 10–20 montage;
- bad-channel interpolation;
- TP9/TP10 re-referencing;
- band-pass and 50-Hz notch filtering;
- manual ICA-based artifact rejection;
- S1/S2 epoch extraction and high-amplitude trial rejection;
- calculation of condition-averaged ERPs;
- export of Pz/Cz evoked and single-trial data for group analysis.

The script also plots all-channel ERPs for single-recording quality checking.

### `Alpha_band_single_preprocessing.py`
Single-recording preprocessing for alpha-band analysis.

Main steps include:
- EEG preprocessing and manual artifact inspection;
- S1/S2 epoch extraction;
- calculation of alpha-band (8–13 Hz) power before and after stimulation;
- calculation of post-minus-pre alpha-power changes for scalp topography;
- Morlet-wavelet calculation of alpha-band time courses.

Main outputs are:
- `diff_jiya.npy`
- `diff_fumo.npy`
- `timecourse_jiya.npy`
- `timecourse_fumo.npy`
- `electrode_positions.npy`
- `time_axis_ms.npy`

### `Behavior_all_extraction.py`
Batch extraction of trial-level behavioral information from BrainVision event markers.

The script recursively scans the raw EEG directory, identifies S1/S2 stimulus markers and their corresponding response markers, and extracts:
- stimulus and response codes;
- stimulus and response onset times;
- reaction time;
- valid-response status;
- response label; and
- trial correctness.

The combined trial-level output is saved as:

`all_auto_vhdr_behavior_trials.csv`

## Raw EEG organization

The preprocessing and behavioral-extraction scripts assume anonymized recording folders such as:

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

For the ERP and alpha-band scripts, select the recording to process using the recording ID (for example, `P1_session1`).  
The behavioral-extraction script scans all `.vhdr` files under the specified raw-data directory automatically.

## Requirements

The Python scripts use:
- `mne`
- `numpy`
- `pandas`
- `matplotlib`

E-Prime 3 is required to open and run the E-Prime experiment files.  
The STM32 project should be opened with the corresponding Keil μVision/STM32 development environment used for the firmware.

## Data-analysis workflow

```text
E-Prime experiment
        ↓
STM32 tactile-stimulation control
        ↓
Raw EEG and behavioral markers
        ↓
ERP / alpha-band / behavioral preprocessing
        ↓
Processed EEG and behavioral data
        ↓
Group-level reproduction and figure generation
```
