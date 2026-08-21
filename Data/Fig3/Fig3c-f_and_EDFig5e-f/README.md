# Fig. 3c–f and Extended Data Fig. 5e–f

This folder contains the anonymized EEG/behavioral data, Source Data, and analysis code for **Fig. 3c–f** and **Extended Data Fig. 5e–f**. These panels come from the same EEG experiment and are therefore provided together.

## Contents

- `result_P300_delay_all/`  
  Anonymized participant-level ERP data for **Fig. 3c** and **Extended Data Fig. 5e**.  
  Includes two sessions for each participant (`P15`–`P26`).

- `results_aerfa_delay/`  
  Anonymized participant-level alpha-band data for **Fig. 3d** and **Extended Data Fig. 5f**.

- `behavior_data/`  
  Anonymized trial-level behavioral data for **Fig. 3e** and **Fig. 3f**.

- `EEG_Source_data/`  
  CSV Source Data underlying each displayed panel:
  `Fig3c`, `Fig3d`, `Fig3e`, `Fig3f`, `EDFig5e`, and `EDFig5f`.

- `EEG_behavior_public_reproduction.py`  
  Unified analysis and plotting code for all six panels. The script directly reads the complete anonymized dataset (`P15`–`P26`); no participant exclusion list is used.

## Raw and Source Data

Acquisition-level raw EEG recordings are not included in this GitHub folder. The repository provides the anonymized participant-level processed EEG data and trial-level behavioral data used for the final analyses.

For the numerical data underlying the published panels, see:

```text
EEG_Source_data/
```

## Reproduction

Run from this folder:

```bash
python EEG_behavior_public_reproduction.py
```

The script reproduces **Fig. 3c–f** and **Extended Data Fig. 5e–f**, exports the corresponding numerical outputs, and checks the principal values reported in the manuscript.
