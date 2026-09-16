# A head interface for sensory substitution via graphesthesia encoding

This repository contains the **source data, analysis code, and selected experimental-control software** associated with:

> **A head interface for sensory substitution via graphesthesia encoding**

The study develops a wearable head interface that uses graphesthesia encoding to convey spatial and heterogeneous sensory information through spatiotemporal tactile trajectories on the scalp.

## Quick guide

Use this table to locate the material associated with each part of the manuscript.

| Manuscript item | Repository location | Main contents |
| --- | --- | --- |
| **Fig. 1c** | `Data/Fig1/Fig1c/` | Literature-comparison spreadsheet and plotting code |
| **Fig. 2a** | `Data/Fig2/Fig2a/` | Head-versus-palm graphesthesia recognition |
| **Fig. 2b** | `Data/Fig2/Fig2b/` | Stimulus-area perception, discriminability and comfort |
| **Fig. 2c** | `Data/Fig2/Fig2c/` | Frontal-scalp indentation / compression measurements |
| **Fig. 2e** | `Data/Fig2/Fig2e/` | Abaqus finite-element model |
| **Fig. 2f** | `Data/Fig2/Fig2f/` | Snap-through force versus installation span |
| **Fig. 2g** | `Data/Fig2/Fig2g/` | Force-displacement characterization |
| **Fig. 2k** | `Data/Fig2/Fig2k/` | Repeated contactor switching |
| **ED Fig. 1** | `Data/ED data fig1/` | Chinese-character and uppercase-letter graphesthesia recognition |
| **ED Fig. 2** | `Data/ED data fig2/` | Scalp-location and stimulus-area compression measurements |
| **Fig. 3b** | `Data/Fig3/Fig3b/` | Scalp two-point threshold and contactor spacing |
| **Fig. 3c-f; ED Fig. 5e-f** | `Data/Fig3/Fig3c-f_and_EDFig5e-f/` | EEG and behavioral results, Source Data and reproduction code |
| **Fig. 3h** | `Data/Fig3/Fig3h/` | Alphanumeric-recognition confusion matrices |
| **Fig. 4; ED Fig. 8** | `Data/Fig4 and ED data fig8/` | Indoor blind-navigation motion-capture data and analyses |
| **Fig. 5b** | `Data/Fig5/Fig5b/` | Prosthetic object-size experiment |
| **Fig. 5c** | `Data/Fig5/Fig5c/` | Prosthetic grasp-force experiment |
| **Fig. 5d** | `Data/Fig5/Fig5d/` | Prosthetic temperature experiment |
| **EEG control / preprocessing** | `Code/eeg/` | E-Prime experiment and Python preprocessing scripts |
| **Indoor-navigation control** | `Code/blind_navigation/` | Real-time motion-capture and navigation-control programs |

Panels that are photographs, schematics, protocol diagrams, graphical encoding libraries, or other non-quantitative illustrations do not have separate numerical data folders.

---

## Repository structure

```text
head-graphesthesia-interface/
├── Code/
│   ├── blind_navigation/
│   │   ├── real_time_turning_angle_monitor.py
│   │   ├── indoor_navigation_motion_capture_controller.py
│   │   └── readme.md
│   └── eeg/
│       ├── E-Prime/
│       ├── ERP_single_preprocessing.py
│       ├── Alpha_band_single_preprocessing.py
│       ├── Behavior_all_extraction.py
│       └── README.md
│
├── Data/
│   ├── Fig1/
│   │   └── Fig1c/
│   ├── Fig2/
│   │   ├── Fig2a/
│   │   ├── Fig2b/
│   │   ├── Fig2c/
│   │   ├── Fig2e/
│   │   ├── Fig2f/
│   │   ├── Fig2g/
│   │   └── Fig2k/
│   ├── ED data fig1/
│   ├── ED data fig2/
│   ├── Fig3/
│   │   ├── Fig3b/
│   │   ├── Fig3c-f_and_EDFig5e-f/
│   │   └── Fig3h/
│   ├── Fig4 and ED data fig8/
│   └── Fig5/
│       ├── Fig5b/
│       ├── Fig5c/
│       └── Fig5d/
│
└── README.md
```

The exact internal structure differs slightly between experiments because the original acquisition and analysis workflows were different. Where applicable, folders contain raw or participant-level data, Source Data, and analysis/plotting code.

---

## Figure-specific notes

### Figure 1

**Fig. 1a-b** are conceptual/system panels and do not have separate quantitative datasets.

**Fig. 1c** compares the present head interface with representative wearable tactile interfaces from the literature.

```text
Data/Fig1/Fig1c/
```

This folder contains the comparison spreadsheet used for the plotted data points and the script used to reproduce the Fig. 1c comparison plot. The same literature comparison is summarized in **Extended Data Table 1** of the manuscript.

### Figure 2 and Extended Data Figures 1-2

`Data/Fig2/` contains the psychophysical and mechanical datasets used for Fig. 2.  
`Data/ED data fig1/` contains stroke-count graphesthesia-recognition analyses.  
`Data/ED data fig2/` contains additional scalp-location and stimulus-area compression measurements.

Structural panels such as Fig. 2d and Fig. 2h-j do not have separate numerical Source Data folders.

### Figure 3 and Extended Data Figure 5

```text
Data/Fig3/Fig3b/
Data/Fig3/Fig3c-f_and_EDFig5e-f/
Data/Fig3/Fig3h/
```

The EEG directory contains the processed participant-level ERP/alpha data, trial-level behavioral data, Source Data, and a unified public reproduction script for Fig. 3c-f and Extended Data Fig. 5e-f.

Acquisition-level raw BrainVision EEG recordings are not included. The anonymized processed data required to reproduce the reported analyses and displayed numerical results are provided instead.

### Figure 4 and Extended Data Figure 8

```text
Data/Fig4 and ED data fig8/
```

This directory contains the indoor-navigation datasets for:
- in-place turning;
- straight-path obstacle avoidance;
- unfamiliar maze navigation.

Raw trajectories, processed data, Source Data and analysis code are grouped together because Fig. 4 and Extended Data Fig. 8 use the same motion-capture recordings.

### Figure 5

`Fig. 5a` documents real-world blind-navigation demonstrations and has no dedicated quantitative motion-capture dataset.

The prosthetic sensory-substitution datasets are provided under:

```text
Data/Fig5/Fig5b/
Data/Fig5/Fig5c/
Data/Fig5/Fig5d/
```

These folders contain the object-size, grasp-force and temperature data together with the corresponding plotting code.

---

## Experimental-control code

### EEG

```text
Code/eeg/
```

Contains:
- the E-Prime 3 oddball experiment files;
- `ERP_single_preprocessing.py`;
- `Alpha_band_single_preprocessing.py`;
- `Behavior_all_extraction.py`.

These scripts document the preprocessing workflows used to generate the public processed EEG and behavioral datasets.

### Indoor blind navigation

```text
Code/blind_navigation/
```

Contains the real-time programs used during the indoor navigation experiments.

- `real_time_turning_angle_monitor.py` reads real-time yaw from the motion-capture system and displays the predefined egocentric direction ranges used for in-place turning.
- `indoor_navigation_motion_capture_controller.py` receives position and yaw, evaluates spatial trigger regions, selects navigation commands, sends them to the head interface and records command events.

Post hoc trajectory processing and statistical analysis are provided separately under:

```text
Data/Fig4 and ED data fig8/Analysis_code/
```

---

## Data organization

Most quantitative folders follow one of these patterns:

```text
Raw data
→ processed / participant-level data
→ analysis code
→ Source Data
→ manuscript figure
```

or

```text
Raw_data/
Processed_data/
Source_data/
Analysis_code/
```

Not every manuscript panel has a dedicated data folder. Photographs, system schematics, conceptual diagrams, protocol diagrams and graphical encoding libraries are not treated as missing quantitative datasets.

---

## Software requirements

Depending on the analysis, Python scripts may require:

```text
numpy
pandas
matplotlib
scipy
mne
openpyxl
pyserial
```

Additional software:
- **MATLAB** for several analysis and plotting scripts;
- **Abaqus** for the finite-element model in Fig. 2e;
- **E-Prime 3** for the EEG oddball experiment;
- **LuMoSDKClient** and local motion-capture configuration for the indoor-navigation control programs.

Hardware-dependent programs may require local serial-port, motion-capture-server or device settings to be changed on another computer.

---

## Human-participant data

Public participant data use anonymized identifiers. The repository does not include personally identifying information, consent documents, contact information or other private participant records.

---

## Scope

This repository provides the data and analysis chain underlying the principal quantitative results of the study, together with selected EEG and indoor-navigation experimental-control software.

General wearable-interface firmware/software and prosthetic sensor-acquisition/control software are not included in the public release.

---

## Citation

If you use the data or code in this repository, please cite:

> **A head interface for sensory substitution via graphesthesia encoding**  
> Citation details will be added after publication.

## License

Please refer to the license included in this repository for reuse terms.

## Contact

For questions about the data, analysis code or reproduction of the reported results, please contact the corresponding authors of the associated publication or open an issue in this repository.
