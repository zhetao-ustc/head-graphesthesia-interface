# Head Graphesthesia Interface

This repository contains the code, device-control programs, and experimental data associated with a wearable **head graphesthesia interface** for sensory substitution.

The project uses spatiotemporal tactile trajectories rendered on the scalp to represent conventional and task-relevant information, including alphanumeric characters, directional and obstacle cues, landmarks, and prosthetic-hand sensory information. The interface integrates 40 independently addressable mechanical contactors in an 8 × 5 array and combines shape-memory-alloy (SMA) actuation with bistable mechanisms to repeatedly render tactile patterns on the head.

## Project overview

Sensory substitution systems must convey information that can differ substantially across applications. In this project, graphesthesia is used as a general encoding strategy: heterogeneous information is translated into familiar spatial or symbolic tactile trajectories that can be interpreted through the skin.

The head was selected as the stimulation site because it provides a relatively large wearable surface, remains available regardless of upper-limb condition, and naturally aligns with an egocentric visuospatial reference frame.

The repository supports the main experimental components of the study:

- characterization of scalp tactile perception and contactor design;
- mechanical and actuator characterization of the bistable tactile units;
- control of the 40-contactor wearable head interface;
- electroencephalographic characterization of responses to head-interface stimulation;
- recognition of uppercase letters, digits, and other tactile symbols;
- indoor and real-world navigation experiments with blind participants;
- prosthetic sensory-substitution experiments for object size, grasp force, and temperature.

## Repository structure

```text
head-graphesthesia-interface/
├── Code/
│   ├── device_control/
│   │   ├── haptic_helmet_interfaceV8_0820_upload.mlapp
│   │   ├── command_configs.txt
│   │   ├── command_config_huicheng_0616new.txt
│   │   ├── command_config_navigation.txt
│   │   ├── Fig2k_single_contactor_response_control.m
│   │   ├── Fig2g_AD7606_force_sensor_data_acquisition/
│   │   ├── Fig2g_stepper_motor_force_displacement_control/
│   │   ├── STM32_head_interface_40_SMA_bistable_contactor_control/
│   │   ├── Paxini_force_sensor_acquisition.zip
│   │   ├── prosthetic_joint_angle_serial_logger.py
│   │   └── [graphical resources used by the MATLAB App]
│   └── ...
├── Data/
│   └── source data and analysis/plotting resources organized by experiment or figure
└── README.md
```

The exact contents may be expanded as additional source-data and analysis files are added.

## Device-control software

### Wearable head-interface control

`Code/device_control/haptic_helmet_interfaceV8_0820_upload.mlapp` is the MATLAB App Designer host-control application used to operate the wearable interface.

It provides functions for:

- serial communication with the head-interface controller;
- selection and transmission of tactile patterns;
- control of character and graphesthesia sequences;
- navigation-related tactile commands;
- prosthetic object-size feedback;
- prosthetic grasp-force feedback;
- prosthetic temperature feedback;
- display of contactor and sensor states;
- emergency stopping and experimental data recording.

The App uses the accompanying tactile-command configuration files:

- `command_configs.txt`
- `command_config_huicheng_0616new.txt`
- `command_config_navigation.txt`

These files should remain in the same working directory as the MATLAB App unless the file-loading paths are modified.

The App also uses a graphical image of the head-interface layout for its user interface. This image should likewise remain available in the application directory.

### STM32 control of the 40-contactor interface

`STM32_head_interface_40_SMA_bistable_contactor_control/` contains the embedded control code used for the 40 independently addressable SMA/bistable contactors.

The tactile command frame contains the state of all 40 contactors and is transmitted from the host computer to the embedded controller through the serial communication interface.

### Single-contactor response testing

`Fig2k_single_contactor_response_control.m` contains the MATLAB control program used for the cyclic response characterization of an individual contactor.

### Force-displacement characterization

The directories

- `Fig2g_AD7606_force_sensor_data_acquisition/`
- `Fig2g_stepper_motor_force_displacement_control/`

contain the acquisition and motion-control programs used during force-displacement characterization of the tactile contactor/mechanical system.

### Prosthetic sensory acquisition

`Paxini_force_sensor_acquisition.zip` contains the embedded acquisition program used to read the prosthetic fingertip force sensors. The sensor controller outputs six force-related values through the serial interface for subsequent monitoring and tactile-feedback control.

`prosthetic_joint_angle_serial_logger.py` records joint-angle information transmitted by the prosthetic-hand controller through a serial port and stores the measurements in timestamped text files.

Temperature measurements used in the prosthetic temperature-feedback experiments were acquired through the AD7606-based acquisition system provided in this repository.

## Tactile information encoding

The wearable interface contains **40 contactors arranged in an 8 × 5 array**. Tactile information is represented by spatial locations and spatiotemporal trajectories across these contactors.

The command libraries include patterns used for:

- uppercase English letters;
- Arabic digits;
- directional cues;
- obstacle-avoidance and movement cues;
- geometric and symbolic patterns;
- navigation information;
- prosthetic object-size levels;
- grasp-force warnings;
- temperature information.

For sequential graphesthesia patterns, the host-control software sends the corresponding contactor commands according to the predefined command configuration files.

## Prosthetic sensory-substitution control

Three prosthetic sensory-feedback experiments are implemented as separate experimental tasks.

### Object size

The prosthetic index-finger joint angle is combined with fingertip-force information. Once the fingertip force remains at or above **1 N for 0.5 s**, the current joint angle is mapped to one of four object-size levels and the corresponding tactile pattern is automatically rendered on the head interface.

The four angle ranges are:

| Joint angle | Size level | Head-interface pattern |
|---|---:|---|
| 67.5° ≤ θ < 90° | 1 | second-row central pattern |
| 45° ≤ θ < 67.5° | 2 | fourth-row central pattern |
| 22.5° ≤ θ < 45° | 3 | sixth-row central pattern |
| 0° ≤ θ < 22.5° | 4 | eighth-row central pattern |

### Grasp force

The force-feedback task continuously monitors fingertip force. A tactile warning cue is rendered when the measured index-finger force reaches a preset object-specific warning threshold.

The experimental warning thresholds are:

| Object | Warning threshold | Failure force |
|---|---:|---:|
| Potato chip | 0.6 N | 1.0 N |
| Cake | 1.0 N | 4.5 N |
| Boiled egg | 4.0 N | 6.0 N |

The response time measured during preliminary characterization was used when determining the warning thresholds; it is not an additional online triggering condition during the formal experiment.

### Temperature

Temperature samples are evaluated using a 1-s stability window. At a sampling rate of 20 Hz, the first 20-sample window with a temperature range of **≤ 0.85 °C** is considered stable. The final sample in that window is used as the stable temperature, and its tens digit is converted into the corresponding tactile digit pattern for automatic rendering.

## Data

The `Data/` directory contains source data and associated processing or plotting resources used for the figures and quantitative analyses in the study.

Where possible, data are organized according to the corresponding main or extended-data figure. Individual analysis folders may contain:

- raw or processed experimental measurements;
- participant-level or trial-level numerical data;
- statistical summaries;
- MATLAB or Python analysis scripts;
- plotting scripts used to generate manuscript figures.

Human-participant data included in the public repository are provided in de-identified form.

## Software and hardware requirements

Different parts of the repository require different environments.

Typical software used in the project includes:

- MATLAB and MATLAB App Designer;
- Python 3 with `pyserial` for serial logging;
- STM32 development tools for embedded firmware;
- Keil MDK or compatible ARM development tools for STM32 projects.

Hardware-dependent programs require the corresponding experimental electronics, sensors, serial interfaces, and head-interface controller. Serial-port names and other hardware-specific communication settings may need to be changed for a different computer.

## Reproducibility notes

The repository includes code used for device operation, acquisition, analysis, and figure preparation. Some programs interact directly with custom experimental hardware and therefore cannot be reproduced without the corresponding electronics and mechanical system.

For the MATLAB head-interface application, the associated command configuration files and user-interface resources should be kept together with the `.mlapp` file. Embedded projects should be compiled for the corresponding STM32 hardware configuration.

Code and data are organized to reflect the experimental workflow described in the associated manuscript rather than as a general-purpose software package.

## Associated study

This repository accompanies a research study on a wearable head graphesthesia interface for versatile sensory substitution.

The study investigates tactile information encoding, scalp perception, neural responses, alphanumeric recognition, blind navigation, and prosthetic sensory feedback using a common head-worn tactile interface.

Citation information will be added when the associated manuscript is published.

## Data and privacy

Only research data intended for public scientific dissemination should be included in this repository. Personally identifying participant information, consent documents, private contact information, and other sensitive records are not part of the public repository.

## License and reuse

Please check the repository for the applicable license and reuse terms. If no explicit license is provided, the absence of a license should not be interpreted as permission for unrestricted reuse.

## Contact

For questions about the repository, experimental setup, or associated study, please open a GitHub issue or contact the repository authors through the information provided with the associated publication.
