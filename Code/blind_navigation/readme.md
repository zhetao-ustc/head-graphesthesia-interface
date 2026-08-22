# Indoor navigation experiment control

This folder contains the real-time motion-capture programs used during the indoor blind-navigation experiments.

## real_time_turning_angle_monitor.py

Reads the yaw angle of the tracked rigid body from the Motar motion-capture system through `LuMoSDKClient` and displays the heading in real time.

The GUI provides:

- real-time yaw-angle display;
- eight egocentric directions at 45° intervals;
- ±10° direction ranges used in the in-place turning experiment;
- zero-heading calibration, allowing the current orientation to be defined as the forward direction.

This program was used to monitor participant orientation during the in-place turning task.

## indoor_navigation_motion_capture_controller.py

Provides real-time experimental control for the straight-path obstacle-avoidance and unfamiliar-maze tasks.

The program:

- receives real-time position and yaw data from the motion-capture system;
- compares the participant position with predefined spatial trigger regions;
- selects the corresponding navigation command;
- sends the tactile command to the head interface through a serial connection;
- records navigation events and trigger information to CSV logs.

The predefined tasks include the three straight-path obstacle arrangements and the unfamiliar indoor maze.

## Requirements

Python 3 with `LuMoSDKClient`, `pyserial` and Tkinter is required.

The default configuration uses:

`MOTION_SERVER = "127.0.0.1"`

`SERIAL_PORT = "COM3"`

`BAUD_RATE = 115200`

The serial-port setting should be changed if the head-interface controller is assigned to a different port.