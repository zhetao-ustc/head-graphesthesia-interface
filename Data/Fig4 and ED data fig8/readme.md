# Fig. 4 and Extended Data Fig. 8: Indoor blind navigation

This folder contains the motion-capture data, processed data, source data and analysis code supporting Fig. 4 and Extended Data Fig. 8.

Ten blind participants are anonymized as BP1–BP10.

## Folder structure

### Raw_data
Original 120-Hz optical motion-capture recordings.

- `Turning/`: 20 recordings, 10 participants × interface/voice.
- `Straight_path/`: 60 recordings, 10 participants × 3 obstacle arrangements × interface/white cane.
- `Maze/`: 20 recordings, 10 participants × interface/white cane.

### Processed_data
Fixed analysis intervals used for reproducible trajectory processing.

- `Turning_fixed_intervals.xlsx`
- `Straight_path_fixed_intervals.xlsx`
- `Maze_fixed_intervals.xlsx`

### Source_data
Data underlying the plotted results.

- `EDFig8a_turning_source_data.csv`: individual yaw trajectories and analysed turning intervals.
- `Fig4b_turning_source_data.xlsx`: turning error and angular-velocity data.
- `Fig4d_EDFig8b_straight_trajectory_source_data.xlsx`: straight-path trajectories.
- `Fig4e_straight_path_source_data.xlsx`: straight-path speed, path length, straightness and collision data.
- `Fig4g_EDFig8c_maze_trajectory_source_data.xlsx`: maze trajectories.
- `Fig4h_maze_source_data.xlsx`: maze speed, path length and collision data.

### Analysis_code
Python scripts used to reproduce the representative trajectories, group-level plots and statistical analyses for Fig. 4 and Extended Data Fig. 8.

- `Turning/`: Fig. 4a,b and Extended Data Fig. 8a.
- `Straight_path/`: Fig. 4d,e and Extended Data Fig. 8b.
- `Maze/`: Fig. 4g,h and Extended Data Fig. 8c.
- `navigation_statistics_analysis.py`: verification of the group-level statistical comparisons reported in Fig. 4.

The fixed analysis intervals are provided so that the trajectory analyses can be reproduced without manual selection of start and end times.