"""Indoor straight-course and maze navigation controller."""

import csv
import math
import queue
import threading
import time
from datetime import datetime
from pathlib import Path

import tkinter as tk
from tkinter import messagebox, ttk

import LuMoSDKClient
import serial


# --------------------------- Hardware settings ---------------------------

SERIAL_PORT = "COM3"
BAUD_RATE = 115200
MOTION_SERVER = "127.0.0.1"

ACTIVATE_TIME_S = 0.30
HOLD_TIME_S = 0.50
RESET_TIME_S = 0.30

# Rows: top to bottom, 1-8. Columns: right to left, 1-5.
COMMAND_POINT = {
    "upper_left": (1, 5),
    "left": (5, 5),
    "lower_left": (8, 5),
    "back": (8, 3),
    "lower_right": (8, 1),
    "right": (5, 1),
    "upper_right": (1, 1),
    "left_foot_probe": (8, 4),
    "right_foot_probe": (8, 2),
    "crouch_down": (7, 3),
    "go_straight": (2, 3),
}

# Ground-obstacle cue used in the straight-course experiment.
FOOT_PROBE_COMMAND = "left_foot_probe"


# --------------------------- Navigation settings -------------------------

# Coordinates are in the Motar world coordinate system (mm).
TASKS = {
    "Straight round 1": [
        ("Block 3", "left", 250, -1300, 200),
        ("Block 1", "crouch_down", 150, -400, 200),
        ("Block 4", "right", -350, 600, 200),
        ("Block 2", FOOT_PROBE_COMMAND, 250, 1550, 200),
    ],
    "Straight round 2": [
        ("Block 4", "right", -100, -1300, 200),
        ("Block 2", FOOT_PROBE_COMMAND, -200, -400, 200),
        ("Block 1", "crouch_down", -550, 600, 200),
        ("Block 3", "left", 250, 1550, 200),
    ],
    "Straight round 3": [
        ("Block 1", "crouch_down", -150, -1350, 200),
        ("Block 2", FOOT_PROBE_COMMAND, -100, -450, 200),
        ("Block 3", "left", 200, 450, 200),
        ("Block 4", "right", 250, 1450, 200),
    ],
    "Maze": [
        ("I", "left", 1050, -2200, 800),
        ("II", "right", -950, -2100, 300),
        ("III", "route_iii", -950, -150, 550),
        ("Turn zone", "route_turn", 650, 1050, 600),
        ("Overhead exit", "crouch_down", -1300, 1500, 250),
    ],
}

ORTHOGONAL_TURN_DEG = 80.0
ORTHOGONAL_STRAIGHT_MM = 800.0
LOG_DIRECTORY = Path(__file__).resolve().parent / "navigation_logs"


def angle_change(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def point_frame(row, column, code):
    states = [1] * 40
    states[(row - 1) * 5 + column - 1] = code
    return bytes([0xCC, *states, 0xFE])


class Helmet:
    def __init__(self, event_queue):
        self.event_queue = event_queue
        self.port = serial.Serial()
        self.port.port = SERIAL_PORT
        self.port.baudrate = BAUD_RATE
        self.port.bytesize = serial.EIGHTBITS
        self.port.parity = serial.PARITY_NONE
        self.port.stopbits = serial.STOPBITS_ONE
        self.port.timeout = 0.2
        self.lock = threading.Lock()

    def open(self):
        if not self.port.is_open:
            self.port.open()

    def close(self):
        if self.port.is_open:
            self.port.close()

    def send(self, command):
        row, column = COMMAND_POINT[command]
        sequence = (
            (point_frame(row, column, 3), ACTIVATE_TIME_S),
            (point_frame(row, column, 1), HOLD_TIME_S),
            (point_frame(row, column, 2), RESET_TIME_S),
            (point_frame(row, column, 1), 0.0),
        )
        with self.lock:
            for frame, delay_s in sequence:
                self.port.write(frame)
                self.port.flush()
                time.sleep(delay_s)
        self.event_queue.put(("sent", command))


class NavigationApp:
    def __init__(self, root):
        self.root = root
        self.events = queue.Queue()
        self.helmet = Helmet(self.events)

        self.running = True
        self.trial_active = False
        self.command_busy = False
        self.pose_ready = False
        self.pose = (0.0, 0.0, 0.0, 0.0)
        self.step_index = 0
        self.pending_phase = ""
        self.pending_yaw = 0.0
        self.pending_x = 0.0
        self.pending_y = 0.0
        self.log_open = False

        self.task_name = tk.StringVar(value="Straight round 1")
        self.maze_route = tk.StringVar(value="Diagonal")

        self.build_gui()
        self.update_next_label()
        self.root.after(20, self.process_events)
        threading.Thread(target=self.motion_loop, daemon=True).start()

    def build_gui(self):
        self.root.title("Indoor blind navigation")
        self.root.geometry("760x500")

        controls = ttk.Frame(self.root, padding=12)
        controls.pack(fill=tk.X)

        ttk.Label(controls, text="Task").grid(row=0, column=0, padx=5)
        task_box = ttk.Combobox(
            controls, textvariable=self.task_name,
            values=list(TASKS), state="readonly", width=20
        )
        task_box.grid(row=0, column=1, padx=5)
        task_box.bind("<<ComboboxSelected>>", self.reset_trial)

        ttk.Label(controls, text="Maze route").grid(row=0, column=2, padx=5)
        ttk.Combobox(
            controls, textvariable=self.maze_route,
            values=("Diagonal", "Orthogonal"), state="readonly", width=12
        ).grid(row=0, column=3, padx=5)

        ttk.Button(controls, text="Start", command=self.start_trial).grid(row=1, column=0, pady=10)
        ttk.Button(controls, text="Stop", command=self.stop_trial).grid(row=1, column=1, pady=10)
        ttk.Button(controls, text="Reset", command=self.reset_trial).grid(row=1, column=2, pady=10)

        self.pose_label = ttk.Label(self.root, text="Waiting for L-arm data")
        self.pose_label.pack(anchor=tk.W, padx=16, pady=6)
        self.next_label = ttk.Label(self.root, font=("Arial", 14, "bold"))
        self.next_label.pack(anchor=tk.W, padx=16, pady=6)
        self.status_label = ttk.Label(self.root, text="Ready")
        self.status_label.pack(anchor=tk.W, padx=16, pady=6)

        self.log_box = tk.Text(self.root, height=17, state=tk.DISABLED)
        self.log_box.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

    def write_screen_log(self, text):
        stamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.log_box.configure(state=tk.NORMAL)
        self.log_box.insert(tk.END, f"[{stamp}] {text}\n")
        self.log_box.see(tk.END)
        self.log_box.configure(state=tk.DISABLED)

    def start_trial(self):
        try:
            self.helmet.open()
        except Exception as error:
            messagebox.showerror("Serial error", str(error))
            return

        self.step_index = 0
        self.pending_phase = ""
        self.open_log()
        self.trial_active = True
        self.status_label.configure(text="Running")
        self.write_screen_log(f"Started: {self.task_name.get()} / {self.maze_route.get()}")
        self.update_next_label()

    def stop_trial(self):
        self.trial_active = False
        self.close_log()
        self.helmet.close()
        self.status_label.configure(text="Stopped")
        self.write_screen_log("Stopped")

    def reset_trial(self, event=""):
        self.step_index = 0
        self.pending_phase = ""
        self.update_next_label()
        self.write_screen_log("Task reset")

    def open_log(self):
        self.close_log()
        LOG_DIRECTORY.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        task = self.task_name.get().replace(" ", "_").lower()
        route = self.maze_route.get().lower()
        path = LOG_DIRECTORY / f"{stamp}_{task}_{route}.csv"
        self.log_file = path.open("w", newline="", encoding="utf-8-sig")
        self.log_writer = csv.writer(self.log_file)
        self.log_writer.writerow(
            ["time", "task", "route", "x_mm", "y_mm", "z_mm", "yaw_deg",
             "step", "distance_mm", "command"]
        )
        self.log_open = True

    def close_log(self):
        if self.log_open:
            self.log_file.close()
            self.log_open = False

    def update_next_label(self):
        if self.pending_phase:
            self.next_label.configure(text=f"Next: {self.pending_phase}")
            return
        steps = TASKS[self.task_name.get()]
        if self.step_index >= len(steps):
            self.next_label.configure(text="Task complete")
        else:
            self.next_label.configure(text=f"Next: {steps[self.step_index][0]}")

    def motion_loop(self):
        try:
            LuMoSDKClient.Init()
            LuMoSDKClient.Connnect(MOTION_SERVER)
            self.events.put(("status", "Motion capture connected"))
            while self.running:
                frame = LuMoSDKClient.ReceiveData(0)
                if not frame:
                    continue
                for rigid in frame.rigidBodys:
                    if rigid.IsTrack:
                        position = rigid.position
                        self.events.put((
                            "pose", float(position.X), float(position.Y), float(position.Z),
                            float(rigid.eulerAngle.Z)
                        ))
                        break
        except Exception as error:
            self.events.put(("status", f"Motion-capture error: {error}"))
        finally:
            LuMoSDKClient.Close()

    def process_events(self):
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break

            if event[0] == "pose":
                self.handle_pose(event[1], event[2], event[3], event[4])
            elif event[0] == "sent":
                self.command_busy = False
                self.write_screen_log(f"Sent: {event[1]}")
            elif event[0] == "status":
                self.status_label.configure(text=event[1])

        if self.running:
            self.root.after(20, self.process_events)

    def handle_pose(self, x, y, z, yaw):
        self.pose_ready = True
        self.pose = (x, y, z, yaw)
        self.pose_label.configure(text=f"X {x:.0f} mm   Y {y:.0f} mm   Yaw {yaw:.1f}°")

        if not self.trial_active or self.command_busy:
            return

        if self.pending_phase:
            self.handle_pending_route(x, y, yaw)
            return

        steps = TASKS[self.task_name.get()]
        if self.step_index >= len(steps):
            return

        step_name, command, trigger_x, trigger_y, radius = steps[self.step_index]
        distance = math.hypot(x - trigger_x, y - trigger_y)
        if distance > radius:
            return

        if command == "route_iii":
            selected = "upper_right" if self.maze_route.get() == "Diagonal" else "right"
            self.trigger(step_name, selected, distance)
            self.step_index += 1
        elif command == "route_turn":
            if self.maze_route.get() == "Diagonal":
                self.trigger(step_name, "lower_left", distance)
                self.step_index += 1
            else:
                self.trigger(step_name, "left", distance)
                self.pending_phase = "turn left, then go straight"
                self.pending_yaw = yaw
                self.pending_x = x
                self.pending_y = y
                self.step_index += 1
        else:
            self.trigger(step_name, command, distance)
            self.step_index += 1

        self.update_next_label()

    def handle_pending_route(self, x, y, yaw):
        if self.pending_phase == "turn left, then go straight":
            if angle_change(yaw, self.pending_yaw) >= ORTHOGONAL_TURN_DEG:
                self.trigger("Turn zone", "go_straight", 0.0)
                self.pending_phase = "go straight, then turn left"
                self.pending_x = x
                self.pending_y = y
                self.update_next_label()
            return

        travelled = math.hypot(x - self.pending_x, y - self.pending_y)
        if travelled >= ORTHOGONAL_STRAIGHT_MM:
            self.trigger("Turn zone", "left", travelled)
            self.pending_phase = ""
            self.update_next_label()

    def trigger(self, step_name, command, distance):
        self.command_busy = True
        x, y, z, yaw = self.pose
        if self.log_open:
            self.log_writer.writerow([
                datetime.now().isoformat(timespec="milliseconds"),
                self.task_name.get(), self.maze_route.get(),
                f"{x:.3f}", f"{y:.3f}", f"{z:.3f}", f"{yaw:.3f}",
                step_name, f"{distance:.3f}", command
            ])
            self.log_file.flush()
        self.write_screen_log(f"{step_name}: {command}")
        threading.Thread(target=self.helmet.send, args=(command,), daemon=True).start()

    def close(self):
        self.running = False
        self.trial_active = False
        self.close_log()
        self.helmet.close()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = NavigationApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
