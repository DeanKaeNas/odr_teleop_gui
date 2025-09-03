import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk
import paho.mqtt.client as mqtt
import threading

# === MQTT Setup ===
BROKER = "broker.hivemq.com"  # public test broker, replace with your IP later
TOPIC_CMD = "odr/teleop/cmd"

client = mqtt.Client()
client.connect(BROKER, 1883, 60)

def send_command(cmd):
    """Publish command to MQTT broker"""
    print(f"[MQTT] Sending: {cmd}")
    client.publish(TOPIC_CMD, cmd)

# === Camera Thread ===
cap = cv2.VideoCapture(0)  # 0 = local webcam; replace with RTSP/URL for robot cam

def update_frame():
    ret, frame = cap.read()
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)
        video_label.imgtk = imgtk
        video_label.configure(image=imgtk)
    video_label.after(30, update_frame)

# === Tkinter GUI ===
root = tk.Tk()
root.title("ODR Teleop GUI")
root.geometry("800x600")

# Camera Frame
video_label = ttk.Label(root)
video_label.pack(side="top", fill="both", expand=True)

# Control Buttons
controls = ttk.Frame(root)
controls.pack(side="bottom", pady=10)

Python Tkinter Teleop GUI Code (teleop_gui.py)

ttk.Button(controls, text="Forward", command=lambda: send_command("FWD")).grid(row=0, column=1)
ttk.Button(controls, text="Left", command=lambda: send_command("LEFT")).grid(row=1, column=0)
ttk.Button(controls, text="Stop", command=lambda: send_command("STOP")).grid(row=1, column=1)
ttk.Button(controls, text="Right", command=lambda: send_command("RIGHT")).grid(row=1, column=2)
ttk.Button(controls, text="Backward", command=lambda: send_command("BACK")).grid(row=2, column=1)

# Keyboard Bindings
root.bind("<Up>", lambda e: send_command("FWD"))
root.bind("<Down>", lambda e: send_command("BACK"))
root.bind("<Left>", lambda e: send_command("LEFT"))
root.bind("<Right>", lambda e: send_command("RIGHT"))
root.bind("<space>", lambda e: send_command("STOP"))

# Start camera update loop
update_frame()

# Start MQTT loop in background
threading.Thread(target=client.loop_forever, daemon=True).start()

root.mainloop()
cap.release()

RUN IN GITBASH
cd /c/users/A/projects/odr_teleop_gui
source venv/Scripts/activate
python teleop_gui.py

//Robot Side (ESP32 or Raspberry Pi)
On the robot, you’d run MicroPython / CircuitPython / Python script that:
Subscribes to odr/teleop/cmd //

pip install pygame
import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk
import paho.mqtt.client as mqtt
import threading
import pygame

# === MQTT Setup ===
BROKER = "broker.hivemq.com"  # replace with your broker IP later
TOPIC_CMD = "odr/teleop/cmd"

client = mqtt.Client()
client.connect(BROKER, 1883, 60)

def send_command(cmd):
    """Publish command to MQTT broker"""
    print(f"[MQTT] Sending: {cmd}")
    client.publish(TOPIC_CMD, cmd)

# === Camera Setup ===
cap = cv2.VideoCapture(0)  # Local webcam; replace with RTSP/URL for robot cam

def update_frame():
    ret, frame = cap.read()
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)
        video_label.imgtk = imgtk
        video_label.configure(image=imgtk)
    video_label.after(30, update_frame)

# === Tkinter GUI ===
root = tk.Tk()
root.title("ODR Teleop GUI with Joystick")
root.geometry("800x600")

# Camera Frame
video_label = ttk.Label(root)
video_label.pack(side="top", fill="both", expand=True)

# Control Buttons
controls = ttk.Frame(root)
controls.pack(side="bottom", pady=10)

ttk.Button(controls, text="Forward", command=lambda: send_command("FWD")).grid(row=0, column=1)
ttk.Button(controls, text="Left", command=lambda: send_command("LEFT")).grid(row=1, column=0)
ttk.Button(controls, text="Stop", command=lambda: send_command("STOP")).grid(row=1, column=1)
ttk.Button(controls, text="Right", command=lambda: send_command("RIGHT")).grid(row=1, column=2)
ttk.Button(controls, text="Backward", command=lambda: send_command("BACK")).grid(row=2, column=1)

# Keyboard Bindings
root.bind("<Up>", lambda e: send_command("FWD"))
root.bind("<Down>", lambda e: send_command("BACK"))
root.bind("<Left>", lambda e: send_command("LEFT"))
root.bind("<Right>", lambda e: send_command("RIGHT"))
root.bind("<space>", lambda e: send_command("STOP"))

# === Joystick Setup ===
pygame.init()
pygame.joystick.init()

joystick_count = pygame.joystick.get_count()
if joystick_count > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    print(f"[Joystick] Connected: {joystick.get_name()}")
else:
    joystick = None
    print("[Joystick] No joystick detected")

def joystick_loop():
    """Continuously poll joystick input"""
    while True:
        pygame.event.pump()
        if joystick:
            x_axis = joystick.get_axis(0)  # left/right
            y_axis = joystick.get_axis(1)  # forward/back
            button_a = joystick.get_button(0)  # example button (A)

            if y_axis < -0.5:
                send_command("FWD")
            elif y_axis > 0.5:
                send_command("BACK")
            elif x_axis < -0.5:
                send_command("LEFT")
            elif x_axis > 0.5:
                send_command("RIGHT")
            elif button_a:
                send_command("STOP")

        pygame.time.wait(200)  # check every 200ms

# Start joystick loop in background thread
threading.Thread(target=joystick_loop, daemon=True).start()

# Start camera update loop
update_frame()

# Start MQTT loop in background
threading.Thread(target=client.loop_forever, daemon=True).start()

root.mainloop()
cap.release()

//If you plug in a USB joystick/gamepad, it will automatically get detected.

Joystick axes:
Forward/back = Y-axis (axis 1)
Left/right = X-axis (axis 0)
Button A = Stop
You can remap other buttons easily by checking joystick.get_button(n)//
cd /c/users/A/projects/odr_teleop_gui
source venv/Scripts/activate
python teleop_gui.py

//shows live camera stream,accepts keyboard inputs,accepts GUI button presses & accepts joystick/gamepad input//
