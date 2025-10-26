import tkinter as tk
import threading
import time
import pyautogui
import mss

# --- Configuration ---
target_colors = [
    (27, 207, 0),    # unscoped
    (33, 255, 0)     # scoped
]
check_interval = 0.1
click_interval = 0.2

# --- State ---
stop_event = threading.Event()
thread = None

# --- Screen capture ---
def get_center_pixel_mss(offset=(0,0)):
    with mss.mss() as sct:
        screen_width, screen_height = pyautogui.size()
        center_x = screen_width // 2 + offset[0]
        center_y = screen_height // 2 + offset[1]
        monitor = {"top": center_y, "left": center_x, "width": 1, "height": 1}
        img = sct.grab(monitor)
        return img.pixel(0, 0)

# --- GUI status update ---
def update_status(message, color):
    status_label.config(text=message, fg=color)

# --- Monitoring thread ---
def monitor(offset=(0,0)):
    update_status("Script running", "green")
    while not stop_event.is_set():
        color = get_center_pixel_mss(offset)
        if color in target_colors:
            print(f"Target color {color} detected! Clicking...")
            pyautogui.click()
            time.sleep(click_interval)
        time.sleep(check_interval)
    update_status("Script inactive", "gray")

def start_monitoring():
    global thread
    if thread is None or not thread.is_alive():
        stop_event.clear()

        # --- Read RGB from entry ---
        user_input = rgb_entry.get()  # e.g. "255,0,0"
        try:
            rgb_value = tuple(int(x.strip()) for x in user_input.split(','))
            if len(rgb_value) != 3 or not all(0 <= x <= 255 for x in rgb_value):
                raise ValueError
        except ValueError:
            monitor_label.config(text="Invalid RGB value!", fg="red")
            return

        # Update target colors dynamically
        global target_colors
        target_colors = [rgb_value]

        # --- Read pixel offset ---
        try:
            offset_x = int(offset_x_entry.get())
            offset_y = int(offset_y_entry.get())
        except ValueError:
            monitor_label.config(text="Invalid offset!", fg="red")
            return

        # Update monitoring label
        monitor_label.config(text=f"Monitoring for: {rgb_value} at offset ({offset_x},{offset_y})", fg="blue")

        # Pass offset to the monitor thread
        thread = threading.Thread(target=lambda: monitor(offset=(offset_x, offset_y)), daemon=True)
        thread.start()
        print("Started monitoring.")

def stop_monitoring():
    stop_event.set()
    monitor_label.config(text="Monitoring for: None")
    print("Stopping...")

# --- GUI Setup ---
root = tk.Tk()
root.title("Pixel Clicker")
root.geometry("500x350")  # slightly taller to fit extra text

input_label = tk.Label(root, text="Enter RGB value (R,G,B):", font=("Arial", 10))
input_label.pack(pady=5)

rgb_entry = tk.Entry(root, width=20)
rgb_entry.pack(pady=5)

monitor_label = tk.Label(root, text="Monitoring for: None", fg="blue", font=("Arial", 10))
monitor_label.pack(pady=5)

offset_label = tk.Label(
    root, 
    text="Pixel monitoring offset (X,Y) from center [default 0,0]:", 
    font=("Arial", 10)
)
offset_label.pack(pady=5)

offset_frame = tk.Frame(root)
offset_frame.pack(pady=5)

offset_x_entry = tk.Entry(offset_frame, width=5)
offset_x_entry.pack(side="left", padx=5)
offset_x_entry.insert(0, "0")  # default value

offset_y_entry = tk.Entry(offset_frame, width=5)
offset_y_entry.pack(side="left", padx=5)
offset_y_entry.insert(0, "0")  # default value

start_button = tk.Button(root, text="Start", command=start_monitoring, width=15, bg="green", fg="white")
start_button.pack(pady=10)

stop_button = tk.Button(root, text="Stop", command=stop_monitoring, width=15, bg="red", fg="white")
stop_button.pack(pady=10)

status_label = tk.Label(root, text="Script inactive", fg="gray", font=("Arial", 12, "bold"))
status_label.pack(pady=10)

exit_button = tk.Button(root, text="Exit", command=root.destroy, width=15)
exit_button.pack(pady=10)

root.mainloop()
