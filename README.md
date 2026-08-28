# A head interface for sensory substitution via graphesthesia encoding

This repository contains the **source data, analysis code, and selected experimental-control software** associated with the study:

> **A head interface for sensory substitution via graphesthesia encoding**

The study develops a wearable head interface that uses **graphesthesia encoding** to translate heterogeneous information into spatial cues and spatiotemporal tactile trajectories on the scalp. The interface contains an 8 × 5 array of 40 independently addressable contactors and was evaluated through scalp psychophysics, mechanical characterization, electroencephalography (EEG), alphanumeric recognition, indoor blind navigation, real-world navigation, and prosthetic sensory-substitution demonstrations.

The public repository is organized around two main components:

- **`Data/`** — experimental data, Source Data, analysis code, and plotting code corresponding to the quantitative results in the manuscript.
- **`Code/`** — selected experimental-control and preprocessing software for the EEG and indoor blind-navigation experiments.

General wearable-interface device-control firmware/software and prosthetic sensor-acquisition software are **not included** in this public repository.

---

## Repository structure

```text
head-graphesthesia-interface/
├── Code/
│   ├── blind_navigation/
│   │   ├── real_time_turning_angle_monitor.py
│   │   ├── indoor_navigation_motion_capture_controller.py
│   │   └── readme.md
│   │
│   └── eeg/
│       ├── E-Prime/
│       │   ├── EEG_oddball_experiment.es3
│       │   └── EEG_oddball_experiment.ebs3
│       ├── ERP_single_preprocessing.py
│       ├── Alpha_band_single_preprocessing.py
│       ├── Behavior_all_extraction.py
│       └── README.md
│
├── Data/
│   ├── Fig2/
│   │   ├── Fig2a/
│   │   ├── Fig2b/
│   │   ├── Fig2c/
│   │   ├── Fig2e/
│   │   ├── Fig2f/
│   │   ├── Fig2g/
│   │   └── Fig2k/
│   │
│   ├── ED data fig1/
│   ├── ED data fig2/
│   │
│   ├── Fig3/
│   │   ├── Fig3b/
│   │   ├── Fig3c-f_and_EDFig5e-f/
│   │   └── Fig3h/
│   │
│   ├── Fig4 and ED data fig8/
│   │
│   └── Fig5/
│       ├── Fig5b/
│       ├── Fig5c/
│       └── Fig5d/
│
└── README.md
```

The exact internal structure differs slightly between experiments because the original acquisition and analysis workflows were different. Where appropriate, folders are separated into raw data, Source Data, and analysis code.

---

# Manuscript-to-repository correspondence

The following section maps the principal figures and Extended Data figures in the manuscript to the corresponding public repository materials.

## Figure 1 — Head graphesthesia interface for versatile sensory substitution

**Fig. 1a–c** presents the overall interface concept, graphesthesia encoding strategy, sensory-substitution framework, and comparison with representative tactile interfaces.

There is no dedicated `Data/Fig1/` directory because Fig. 1 is primarily a conceptual/system figure rather than a quantitative experimental-data figure.

Relevant quantitative or experimental components shown conceptually in Fig. 1 are supported by later datasets in the repository:

- graphesthesia recognition and scalp perception → `Data/Fig2/`, `Data/ED data fig1/`, and `Data/ED data fig2/`;
- 40-contactor system integration and spacing → `Data/Fig3/Fig3b/`;
- EEG validation → `Data/Fig3/Fig3c-f_and_EDFig5e-f/`;
- indoor blind navigation → `Data/Fig4 and ED data fig8/`;
- prosthetic sensory substitution → `Data/Fig5/`.

The literature-based comparison summarized in Fig. 1c is expanded in **Extended Data Table 1** in the manuscript and is not provided as a separate experimental dataset.

---

## Figure 2 — Bistable contactor design based on head tactile perception

### Fig. 2a — Head versus palm graphesthesia recognition

```text
Data/Fig2/Fig2a/
```

Contains participant-level graphesthesia-recognition data, Source Data, and analysis code for the 45 Chinese-character head-versus-palm comparison.

The related stroke-count analyses for both Chinese characters and uppercase English letters are provided separately under:

```text
Data/ED data fig1/
```

### Fig. 2b — Stimulus-area perception

```text
Data/Fig2/Fig2b/
```

Contains the raw participant responses, Source Data, and MATLAB analysis/plotting code for frontal-scalp perception of stimulus heads from 1 to 250 mm², including perceived stimulus mode, discriminability, and comfort.

### Fig. 2c — Single-point scalp compression

```text
Data/Fig2/Fig2c/
```

Contains the participant-level scalp-indentation measurements, Source Data, and analysis/plotting code for the 5-mm² frontal-scalp compression experiment.

The dataset includes indentation depth, force, and the four perceptual events used to define the operating range of the point stimulus.

Related measurements at additional scalp locations and contact-head areas are provided in:

```text
Data/ED data fig2/
```

### Fig. 2d — Bistable-beam structure and snap-through mechanism

Fig. 2d is a structural/mechanical schematic and therefore has no separate numerical Source Data directory.

### Fig. 2e — Finite-element analysis

```text
Data/Fig2/Fig2e/
```

Contains the Abaqus model/input files used for the finite-element analysis of the bistable buckled beam.

### Fig. 2f — Snap-through force versus installation span

```text
Data/Fig2/Fig2f/
```

Contains the measured data, Source Data, and analysis code for the dependence of the critical snap-through force on installation span.

### Fig. 2g — Force–displacement characterization

```text
Data/Fig2/Fig2g/
```

Contains the raw force–displacement measurements across the tested installation spans, processed/Source Data, and analysis code used to generate the mechanical force–displacement comparison.

### Fig. 2h–j — Contactor configuration and actuation mechanism

These panels describe the physical point/area stimulus heads, integrated contactor, antagonistic SMA actuation, roller–cable transmission, and state-sensing architecture. They are primarily structural and schematic panels and do not have separate quantitative Source Data folders in this repository.

### Fig. 2k — Repeated contactor switching

```text
Data/Fig2/Fig2k/
```

Contains the experimental data and analysis code for the repeated single-contactor switching test at the reported operating condition.

---

## Extended Data Figure 1 — Graphesthesia recognition on the head and hand

```text
Data/ED data fig1/
```

Contains:

- participant-level Chinese-character graphesthesia data;
- participant-level uppercase-English-letter graphesthesia data;
- stroke-count-level Source Data;
- analysis code for recognition accuracy as a function of stroke count.

These data support the quantitative panels of Extended Data Fig. 1 and complement Fig. 2a.

---

## Extended Data Figure 2 — Single-point compression at different scalp locations and stimulus-head areas

```text
Data/ED data fig2/
```

Contains raw data, Source Data, and analysis code for:

- representative quasi-static force–displacement responses on the vertex and frontal scalp;
- initial-perception force across stimulus-head areas;
- discomfort force across stimulus-head areas.

These measurements complement the frontal-scalp 5-mm² results shown in Fig. 2c.

---

## Extended Data Figures 3 and 4 — Contactor geometry, control, and integrated hardware

Extended Data Figs. 3 and 4 primarily contain structural drawings, photographs, control schematics, thermal images, and system architecture.

They do not have dedicated quantitative data directories in the public repository.

General wearable-interface device-control firmware/software is not part of this public release.

---

# Figure 3 — System integration and perceptual validation

## Fig. 3a — Integrated wearable interface

Fig. 3a is a system photograph/schematic and has no standalone numerical dataset.

## Fig. 3b — Contactor spacing and scalp two-point compression threshold

```text
Data/Fig3/Fig3b/
```

Contains the Source Data and analysis/plotting code for scalp two-point compression thresholds and their relation to the contactor spacing used in the integrated interface.

## Fig. 3c–f and Extended Data Fig. 5e–f — EEG and behavioral results

```text
Data/Fig3/Fig3c-f_and_EDFig5e-f/
```

**Important:** Extended Data Fig. 5e–f are stored inside the Fig. 3 EEG directory because **Fig. 3c–f and Extended Data Fig. 5e–f originate from the same EEG experiment and the same participant dataset**. Keeping them together avoids duplicating the EEG data and makes the analysis chain explicit.

This directory contains:

```text
Fig3c-f_and_EDFig5e-f/
├── result_P300_delay_all/
├── results_aerfa_delay/
├── behavior_data/
├── EEG_Source_data/
│   ├── Fig3c/
│   ├── Fig3d/
│   ├── Fig3e/
│   ├── Fig3f/
│   ├── EDFig5e/
│   └── EDFig5f/
├── EEG_behavior_public_reproduction.py
└── README.md
```

The correspondence is:

| Manuscript panel | Repository content |
| --- | --- |
| Fig. 3c | Grand-average Pz ERP waveforms |
| Fig. 3d | Post-minus-pre alpha-band scalp topographies |
| Fig. 3e | Point/area stimulus-identification confusion matrix |
| Fig. 3f | Behavioral reaction-time distributions |
| Extended Data Fig. 5e | Participant-level Pz mean amplitudes |
| Extended Data Fig. 5f | Time-resolved alpha-band power |

`EEG_behavior_public_reproduction.py` provides a unified public reproduction workflow for all six panels.

Acquisition-level raw BrainVision EEG recordings are not included in the public `Data/` directory. Instead, the repository provides the anonymized participant-level processed ERP/alpha data and trial-level behavioral data required to reproduce the reported analyses and displayed numerical results.

## Fig. 3g — Representative tactile rendering

Fig. 3g is a representative visualization/photograph of tactile character rendering and has no separate quantitative dataset.

## Fig. 3h — Alphanumeric recognition

```text
Data/Fig3/Fig3h/
```

Contains raw recognition results, Source Data, and MATLAB analysis code for the uppercase-letter and digit confusion matrices.

The reported experiment includes 26 uppercase English letters and 10 digits tested in five untrained participants.

---

# Extended Data Figure 5 — EEG experiment and participant-level neural responses

Extended Data Fig. 5 belongs to the same EEG experiment as Fig. 3c–f.

### Extended Data Fig. 5a–d

These panels describe the experimental architecture, physical setup, oddball protocol, and single-trial timing.

Relevant experimental-control and preprocessing material is provided under:

```text
Code/eeg/
```

The E-Prime experiment files define the oddball experiment and event timing, while the Python scripts provide the single-recording ERP, alpha-band, and behavioral preprocessing workflows.

### Extended Data Fig. 5e–f

The numerical data and public reproduction code are stored with the main EEG results under:

```text
Data/Fig3/Fig3c-f_and_EDFig5e-f/
```

This placement is intentional because the Extended Data panels and the corresponding Fig. 3 panels are derived from the same EEG dataset.

---

# Extended Data Figure 6 — Alphanumeric tactile encoding library

Extended Data Fig. 6 presents the complete spatial/temporal encoding patterns for uppercase letters A–Z and digits 0–9.

The behavioral recognition results for these character classes are provided in:

```text
Data/Fig3/Fig3h/
```

The encoding-library panel itself is a graphical description of the tactile patterns and does not have a separate numerical Source Data directory in this repository.

---

# Figure 4 and Extended Data Figure 8 — Indoor blind navigation

All motion-capture data for the indoor navigation experiments are grouped together under:

```text
Data/Fig4 and ED data fig8/
```

This directory contains:

```text
Fig4 and ED data fig8/
├── Raw_data/
│   ├── Turning/
│   ├── Straight_path/
│   └── Maze/
├── Processed_data/
├── Source_data/
└── Analysis_code/
    ├── Turning/
    ├── Straight_path/
    ├── Maze/
    └── navigation_statistics_analysis.py
```

The same underlying motion-capture recordings support both the main Fig. 4 analyses and the individual trajectories shown in Extended Data Fig. 8.

### Fig. 4a–b — In-place turning

The turning folders contain the raw motion-capture recordings, fixed analysis intervals, Source Data, and analysis/plotting code for:

- representative yaw trajectories;
- direction-specific absolute errors;
- participant-level mean absolute error;
- mean angular velocity.

### Fig. 4c–e — Straight-path obstacle avoidance

The straight-path folders contain the raw motion-capture trajectories and analysis resources for the three obstacle arrangements, including:

- representative trajectories;
- walking speed;
- path length;
- path straightness;
- collisions.

### Fig. 4f–h — Unfamiliar maze navigation

The maze folders contain raw trajectories and analysis resources for:

- representative maze trajectories;
- planar walking speed;
- planar path length;
- collisions.

### Extended Data Fig. 8a–c

Extended Data Fig. 8 shows participant-level trajectories for the same three indoor tasks:

- in-place turning;
- straight-path obstacle avoidance;
- unfamiliar maze navigation.

For this reason, Extended Data Fig. 8 is stored with Fig. 4 rather than duplicated into a separate data directory.

---

# Code for the indoor blind-navigation experiments

```text
Code/blind_navigation/
```

contains the real-time programs used during indoor navigation.

### `real_time_turning_angle_monitor.py`

Reads the tracked rigid-body yaw angle from the Motar motion-capture system through `LuMoSDKClient`, defines the current heading as the zero/forward direction, and displays participant orientation and the predefined egocentric direction ranges used in the in-place turning task.

### `indoor_navigation_motion_capture_controller.py`

Provides real-time experimental control for the straight-path obstacle-avoidance and unfamiliar-maze tasks. It:

- receives real-time position and yaw from the motion-capture system;
- evaluates predefined spatial trigger regions;
- selects the corresponding navigation command;
- sends the command to the head interface through a serial connection;
- records command/trigger events.

The three straight-path layouts use 200-mm trigger regions, corresponding to the 0.20-m triggering distance described in the Methods.

The `Code/blind_navigation/` programs are **experimental-control software**. The post hoc trajectory processing, statistical analysis, and figure generation are provided separately in:

```text
Data/Fig4 and ED data fig8/Analysis_code/
```

---

# Extended Data Figure 7 — Navigation and prosthetic encoding workflows

Extended Data Fig. 7 is primarily a schematic description of command generation and tactile encoding for navigation and prosthetic sensory substitution.

For indoor navigation, the real-time motion-capture triggering logic is represented by:

```text
Code/blind_navigation/
```

and the corresponding navigation data and analyses are provided in:

```text
Data/Fig4 and ED data fig8/
```

For real-world navigation, commands were selected by an accompanying experimenter based on direct observation of the environment; therefore there is no automated environmental-sensing dataset corresponding to Fig. 5a.

General head-interface pattern-generation/device-control software and prosthetic-feedback device-control software are not included in this public repository.

---

# Figure 5 — Real-world navigation and prosthetic sensory substitution

## Fig. 5a — Real-world blind navigation

Fig. 5a documents real-world navigation activities performed by blind participants.

These are primarily real-world demonstrations rather than a quantitative motion-capture dataset, so there is no dedicated numerical `Data/Fig5/Fig5a/` folder.

## Fig. 5b — Prosthetic object-size perception

```text
Data/Fig5/Fig5b/
```

Contains the object-size experiment data and plotting code. The data include the prosthetic joint-angle trajectories and stimulus events for the four tested object diameters.

## Fig. 5c — Prosthetic grasp-force perception

```text
Data/Fig5/Fig5c/
```

Contains the force traces and plotting code for the potato-chip, cake, and boiled-egg grasp-force experiments, including the tactile cue events and measured force responses.

## Fig. 5d — Prosthetic temperature perception

```text
Data/Fig5/Fig5d/
```

Contains the temperature traces, recorded feedback events, and plotting code for the hot- and cool-water experiments.

The feedback events in this dataset correspond to the online experimental feedback that had already been triggered during the experiment; the plotting script visualizes these recorded events rather than retrospectively re-determining the online feedback time.

---

# Extended Data Tables

## Extended Data Table 1

Extended Data Table 1 compares representative tactile interfaces from the literature by body site, actuator/contact number, actuation method, information type, and participation of people with sensory loss.

Because this is a literature-based comparison rather than a dataset generated by the present experiments, it is not provided as a separate raw-data folder.

## Extended Data Table 2

Extended Data Table 2 reports characteristics of participants with sensory loss.

The public experimental datasets use anonymized participant identifiers. A separate demographic/clinical participant database is not included in the repository.

---

# EEG experiment-control and preprocessing code

```text
Code/eeg/
```

contains the released software associated with EEG experiment control and preprocessing.

### E-Prime experiment

```text
Code/eeg/E-Prime/
```

contains the native E-Prime 3 experiment files used for the tactile oddball experiment.

These files define the experimental sequence, trial presentation, response collection, and synchronized event timing.

### `ERP_single_preprocessing.py`

Performs single-recording ERP preprocessing, including BrainVision loading, initial-recording cropping, montage assignment, bad-channel interpolation, TP9/TP10 re-referencing, filtering, manual ICA-based artifact removal, epoching, trial rejection, and export of participant-level ERP data for group analysis.

### `Alpha_band_single_preprocessing.py`

Performs the corresponding single-recording alpha-band processing, including pre/post 8–13-Hz power analysis, post-minus-pre scalp-topography values, and Morlet-wavelet time-resolved alpha-band power.

### `Behavior_all_extraction.py`

Extracts trial-level behavioral data from BrainVision event markers, including stimulus/response codes, timing, reaction time, validity, response labels, and correctness.

The outputs of these preprocessing workflows correspond to the anonymized processed EEG and behavioral data released under:

```text
Data/Fig3/Fig3c-f_and_EDFig5e-f/
```

---

# Data organization and reproducibility

Most figure-specific folders follow one of the following patterns:

```text
1_Raw data/
2_Source data/
3_Analysis code/
```

or an equivalent organization using `Raw_data/`, `Processed_data/`, `Source_data/`, and `Analysis_code/`.

The intended relationship is:

```text
experimental measurement
        ↓
raw or participant-level data
        ↓
processing / analysis code
        ↓
Source Data
        ↓
manuscript figure or reported numerical result
```

Not every manuscript panel has a dedicated data folder. Photographs, system schematics, conceptual diagrams, protocol diagrams, graphical encoding libraries, and literature-based comparisons are identified above and should not be interpreted as missing quantitative data.

---

# Source Data

Where applicable, the repository includes numerical Source Data corresponding to the displayed manuscript panels.

Examples include:

- psychophysical participant responses and summary values;
- mechanical force–displacement data;
- scalp two-point thresholds;
- participant-level and group-level EEG results;
- trial-level behavioral responses;
- motion-capture trajectories and navigation metrics;
- prosthetic joint-angle, grasp-force, and temperature traces.

For EEG, acquisition-level raw `.vhdr/.eeg/.vmrk` recordings are not released in `Data/`; anonymized processed participant-level data and trial-level behavioral data required for the reported analyses are provided instead.

---

# Software requirements

Different parts of the repository use different software environments.

### Python

Python scripts may require, depending on the analysis:

```text
numpy
pandas
matplotlib
scipy
mne
openpyxl
pyserial
```

Indoor motion-capture experiment control additionally requires:

```text
LuMoSDKClient
Tkinter
```

### MATLAB

MATLAB is required for the `.m` analysis/plotting scripts included in several mechanical, psychophysical, recognition, and prosthetic-feedback folders.

### Abaqus

Abaqus is required to open or rerun the finite-element model provided for Fig. 2e.

### E-Prime

E-Prime 3 is required to open and run the EEG oddball experiment files under `Code/eeg/E-Prime/`.

Hardware-dependent experimental-control programs require the corresponding experimental hardware and local communication configuration. Serial-port assignments and motion-capture server settings may therefore need to be changed on another computer.

---

# Human-participant data

All public participant data are organized using anonymized participant identifiers.

The repository does not include personally identifying information, consent documents, contact information, or other private participant records.

Acquisition-level data that are not required for the public reproduction workflow, including the original raw EEG recordings, are not included.

---

# Scope of this repository

This repository is intended to provide the data and analysis chain underlying the principal quantitative results of the study, together with selected experimental-control software necessary to document the EEG and indoor-navigation workflows.

It is **not** intended to be a complete hardware-development repository. In particular, general wearable-interface device-control software/firmware and prosthetic sensor-acquisition/control software are outside the scope of this public release.

Supplementary movies, manuscript photographs, and publication-layout graphics are also not duplicated here unless they are directly required for a quantitative analysis.

---

# Citation

If you use the data or code in this repository, please cite the associated article:

> **A head interface for sensory substitution via graphesthesia encoding**  
> Citation details will be added after publication.

---

# License

Please refer to the license provided with this repository for the terms governing reuse of the code and data.

If no explicit license is present, the absence of a license should not be interpreted as permission for unrestricted reuse.

---

# Contact

For questions about the data, analysis code, or reproduction of the reported results, please contact the corresponding authors of the associated publication or open an issue in this repository.
