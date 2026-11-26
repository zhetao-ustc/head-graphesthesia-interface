# A head interface for sensory substitution via graphesthesia encoding

This repository contains the **source data, analysis code, and selected experimental-control software** associated with:

> **A head interface for sensory substitution via graphesthesia encoding**

The study develops a wearable head interface that uses graphesthesia encoding to convey spatial and heterogeneous sensory information through spatiotemporal tactile trajectories on the scalp.

## Manuscript version and figure numbering

Figure and table references in this README follow the Science Advances submission. Some directory and file names retain the earlier “ED” labels to preserve compatibility with the existing acquisition and analysis workflows. These names refer to the same experimental material under the current supplementary figure numbering; they do not denote a separate set of figures in the submitted manuscript.

| Earlier label | Current manuscript item | Existing repository location |
| --- | --- | --- |
| Extended Data Fig. 1 | Fig. S1 | `Data/ED data fig1/` |
| Extended Data Fig. 2 | Fig. S2 | `Data/ED data fig2/` |
| Extended Data Fig. 5E–F | Fig. S5E–F | `Data/Fig3/Fig3c-f_and_EDFig5e-f/` |
| Extended Data Fig. 8 | Fig. S8 | `Data/Fig4 and ED data fig8/` |
| Extended Data Table 1 | Table S1 | `Data/Fig1/Fig1c/` |

The existing repository paths below are retained intentionally. Use the current manuscript labels in the tables and descriptions to locate the corresponding data and code.

## Quick guide

Use this table to locate the material associated with each part of the manuscript.

| **Manuscript item**             | **Repository location**            | **Main contents**                                                |
| ------------------------------- | ---------------------------------- | ---------------------------------------------------------------- |
| **Fig. 1C; Table S1**                     | `Data/Fig1/Fig1c/`                 | Literature-comparison spreadsheet and plotting code              |
| **Fig. 2A**                     | `Data/Fig2/Fig2a/`                 | Head-versus-palm graphesthesia recognition                       |
| **Fig. 2B**                     | `Data/Fig2/Fig2b/`                 | Stimulus-area perception, discriminability and comfort           |
| **Fig. 2C**                     | `Data/Fig2/Fig2c/`                 | Frontal-scalp indentation / compression measurements             |
| **Fig. 2E**                     | `Data/Fig2/Fig2e/`                 | Abaqus finite-element model                                      |
| **Fig. 2F**                     | `Data/Fig2/Fig2f/`                 | Snap-through force versus installation span                      |
| **Fig. 2G**                     | `Data/Fig2/Fig2g/`                 | Force-displacement characterization                              |
| **Fig. 2K**                     | `Data/Fig2/Fig2k/`                 | Repeated contactor switching                                     |
| **Fig. S1**                   | `Data/ED data fig1/`               | Chinese-character and uppercase-letter graphesthesia recognition |
| **Fig. S2**                   | `Data/ED data fig2/`               | Scalp-location and stimulus-area compression measurements        |
| **Fig. 3B**                     | `Data/Fig3/Fig3b/`                 | Scalp two-point threshold and contactor spacing                  |
| **Fig. 3C–F; Fig. S5E–F**     | `Data/Fig3/Fig3c-f_and_EDFig5e-f/` | EEG and behavioral results, Source Data and reproduction code    |
| **Fig. 3H**                     | `Data/Fig3/Fig3h/`                 | Alphanumeric-recognition confusion matrices                      |
| **Fig. 4; Fig. S8**           | `Data/Fig4 and ED data fig8/`      | Indoor blind-navigation motion-capture data and analyses         |
| **Fig. 5B**                     | `Data/Fig5/Fig5b/`                 | Prosthetic object-size experiment                                |
| **Fig. 5C**                     | `Data/Fig5/Fig5c/`                 | Prosthetic grasp-force experiment                                |
| **Fig. 5D**                     | `Data/Fig5/Fig5d/`                 | Prosthetic temperature experiment                                |
| **EEG control / preprocessing** | `Code/eeg/`                        | E-Prime experiment and Python preprocessing scripts              |
| **Indoor-navigation control**   | `Code/blind_navigation/`           | Real-time motion-capture and navigation-control programs         |

Panels that are photographs, schematics, protocol diagrams, graphical encoding libraries, or other non-quantitative illustrations do not have separate numerical data folders.

---

## Repository structure

| Directory | Contents |
| --- | --- |
| `Code/blind_navigation/` | Real-time turning-angle monitor and indoor-navigation motion-capture controller |
| `Code/eeg/` | E-Prime experiment files and EEG/behavioral preprocessing scripts |
| `Data/Fig1/Fig1c/` | Literature-comparison data and plotting code for Fig. 1C and Table S1 |
| `Data/Fig2/` | Psychophysical and contactor-mechanics datasets for Fig. 2 |
| `Data/ED data fig1/` | Head-versus-palm graphesthesia data for Fig. S1 |
| `Data/ED data fig2/` | Scalp-compression data for Fig. S2 |
| `Data/Fig3/Fig3b/` | Two-point discrimination and contactor-spacing data |
| `Data/Fig3/Fig3c-f_and_EDFig5e-f/` | EEG and behavioral datasets and reproduction code for Fig. 3C–F and Fig. S5E–F |
| `Data/Fig3/Fig3h/` | Alphanumeric-recognition confusion-matrix data |
| `Data/Fig4 and ED data fig8/` | Indoor-navigation datasets and analyses for Fig. 4 and Fig. S8 |
| `Data/Fig5/` | Prosthetic object-size, grasp-force and temperature datasets |


The exact internal structure differs slightly between experiments because the original acquisition and analysis workflows were different. Where applicable, folders contain raw or participant-level data, Source Data, and analysis/plotting code.

---

## Figure-specific notes

### Figure 1

**Fig. 1A–B** are conceptual/system panels and do not have separate quantitative datasets.

**Fig. 1C** compares the present head interface with representative wearable tactile interfaces from the literature.

```
Data/Fig1/Fig1c/

```

This folder contains the comparison spreadsheet used for the plotted data points and the script used to reproduce the Fig. 1C comparison plot. The same literature comparison is summarized in **Table S1** of the manuscript.

### Figure 2 and Supplementary Figures S1–S2

`Data/Fig2/` contains the psychophysical and mechanical datasets used for Fig. 2.\
`Data/ED data fig1/` contains stroke-count graphesthesia-recognition analyses.\
`Data/ED data fig2/` contains additional scalp-location and stimulus-area compression measurements.

Structural panels such as Fig. 2D and Fig. 2H–J do not have separate numerical Source Data folders.

### Figure 3 and Supplementary Figure S5

```
Data/Fig3/Fig3b/
Data/Fig3/Fig3c-f_and_EDFig5e-f/
Data/Fig3/Fig3h/

```

The EEG directory contains the processed participant-level ERP/alpha data, trial-level behavioral data, Source Data, and a unified public reproduction script for Fig. 3C–F and Fig. S5E–F.

Acquisition-level raw BrainVision EEG recordings are not included. The anonymized processed data required to reproduce the reported analyses and displayed numerical results are provided instead.

### Figure 4 and Supplementary Figure S8

```
Data/Fig4 and ED data fig8/

```

This directory contains the indoor-navigation datasets for:

- in-place turning;
- straight-path obstacle avoidance;
- unfamiliar maze navigation.

Raw trajectories, processed data, Source Data and analysis code are grouped together because Fig. 4 and Fig. S8 use the same motion-capture recordings.

### Figure 5

`Fig. 5A` documents real-world blind-navigation demonstrations and has no dedicated quantitative motion-capture dataset.

The prosthetic sensory-substitution datasets are provided under:

```
Data/Fig5/Fig5b/
Data/Fig5/Fig5c/
Data/Fig5/Fig5d/

```

These folders contain the object-size, grasp-force and temperature data together with the corresponding plotting code.

---

## Experimental-control code

### EEG

```
Code/eeg/

```

Contains:

- the E-Prime 3 oddball experiment files;
- `ERP_single_preprocessing.py`;
- `Alpha_band_single_preprocessing.py`;
- `Behavior_all_extraction.py`.

These scripts document the preprocessing workflows used to generate the public processed EEG and behavioral datasets.

### Indoor blind navigation

```
Code/blind_navigation/

```

Contains the real-time programs used during the indoor navigation experiments.

- `real_time_turning_angle_monitor.py` reads real-time yaw from the motion-capture system and displays the predefined egocentric direction ranges used for in-place turning.
- `indoor_navigation_motion_capture_controller.py` receives position and yaw, evaluates spatial trigger regions, selects navigation commands, sends them to the head interface and records command events.

Post hoc trajectory processing and statistical analysis are provided separately under:

```
Data/Fig4 and ED data fig8/Analysis_code/

```

---

## Data organization

Quantitative folders document the acquisition and analysis workflow:

Raw measurements are processed into participant-level datasets, analysed with the accompanying scripts, and summarized in Source Data and manuscript figures.

Where these stages are stored separately, the folders are named `Raw_data/`, `Processed_data/`, `Source_data/` and `Analysis_code/`.

Not every manuscript panel has a dedicated data folder. Photographs, system schematics, conceptual diagrams, protocol diagrams and graphical encoding libraries are not treated as missing quantitative datasets.

---

## Software requirements

Depending on the analysis, Python scripts may require:

```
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
- **Abaqus** for the finite-element model in Fig. 2E;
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

> **A head interface for sensory substitution via graphesthesia encoding**\
> Citation details will be added after publication.

## License

Please refer to the license included in this repository for reuse terms.

## Contact

For questions about the data, analysis code or reproduction of the reported results, please contact the corresponding authors of the associated publication or open an issue in this repository.