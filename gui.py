import tkinter as tk
import math

state = "idle"

# UI widgets
canvas = None
status_label = None
log_label = None
emotion_label = None
last_transcript = None
mic_button = None
stop_button = None

pulse = 0
direction = 1


def init_gui(root):
    global canvas, status_label, log_label, emotion_label, last_transcript, mic_button, stop_button

    root.title("AI Voice Assistant")
    root.geometry("700x420")
    root.configure(bg="#0f0f0f")
    root.resizable(False, False)

    # Canvas for animated status
    canvas = tk.Canvas(root, width=320, height=240, bg="#0f0f0f", highlightthickness=0)
    canvas.place(x=30, y=30)

    status_label = tk.Label(root, text="Idle", fg="white", bg="#0f0f0f", font=("Arial", 20, "bold"))
    status_label.place(x=380, y=50)

    emotion_label = tk.Label(root, text="Emotion: Neutral", fg="#cbd5e1", bg="#0f0f0f", font=("Arial", 12))
    emotion_label.place(x=380, y=100)

    last_transcript = tk.Label(root, text="Last: -", fg="#9ca3af", bg="#0f0f0f", font=("Arial", 11), wraplength=320, justify="left")
    last_transcript.place(x=30, y=290)

    log_label = tk.Label(root, text="Assistant Ready", fg="#9ca3af", bg="#0f0f0f", font=("Arial", 10), wraplength=320, justify="left")
    log_label.place(x=380, y=140)

    mic_button = tk.Button(root, text="Start Listening", width=16, bg="#111827", fg="black", command=lambda: set_state("listening"))
    mic_button.place(x=380, y=200)

    stop_button = tk.Button(root, text="Stop", width=16, bg="#111827", fg="black", command=lambda: set_state("idle"))
    stop_button.place(x=380, y=240)

    animate(root)


def set_start_callback(fn):
    """Set the function to call when Start button is pressed."""
    global mic_button
    if mic_button:
        mic_button.config(command=fn)


def set_stop_callback(fn):
    """Set the function to call when Stop button is pressed."""
    global stop_button
    if stop_button:
        stop_button.config(command=fn)


def set_state(new_state):
    global state, status_label, mic_button

    state = new_state

    color_map = {
        "idle": ("Idle", "#94a3b8"),
        "listening": ("Listening", "#60a5fa"),
        "thinking": ("Thinking", "#c084fc"),
        "speaking": ("Speaking", "#34d399")
    }

    label, col = color_map.get(new_state, (new_state.capitalize(), "#94a3b8"))

    if status_label:
        status_label.config(text=label, fg=col)

    if mic_button:
        if new_state == "listening":
            mic_button.config(text="Listening…")
        else:
            mic_button.config(text="Start Listening")


def gui_log(text):
    global log_label, last_transcript
    if log_label:
        log_label.config(text=text)
    if last_transcript and text.startswith("User:"):
        # show last user transcript briefly
        last_transcript.config(text=f"Last: {text[6:]}" )


def set_emotion_label(emotion):
    global emotion_label
    if emotion_label:
        emotion_label.config(text=f"Emotion: {emotion}")


def animate(root):
    global pulse, direction, canvas

    if not canvas:
        root.after(60, lambda: animate(root))
        return

    canvas.delete("all")

    w = int(canvas.cget("width"))
    h = int(canvas.cget("height"))
    cx = w // 2
    cy = h // 2

    base = 50

    if state == "idle":
        canvas.create_oval(cx - base, cy - base, cx + base, cy + base, fill="#1f1f1f", outline="#334155", width=3)
    elif state == "listening":
        pulse += direction * 2
        if pulse > 18:
            direction = -1
        if pulse < 0:
            direction = 1
        r = base + pulse
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#0ea5e9", outline="#60a5fa", width=4)
    elif state == "thinking":
        pulse += direction * 1.5
        if pulse > 15:
            direction = -1
        if pulse < 0:
            direction = 1
        r = base + pulse
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#7c3aed", outline="#c084fc", width=4)
        for i in range(6):
            angle = math.radians(i * 60 + pulse * 3)
            x = cx + math.cos(angle) * (r + 40)
            y = cy + math.sin(angle) * (r + 40)
            canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#d8b4fe", outline="")
    elif state == "speaking":
        pulse += direction * 3
        if pulse > 22:
            direction = -1
        if pulse < 0:
            direction = 1
        canvas.create_oval(cx - base, cy - base, cx + base, cy + base, fill="#10b981", outline="#6ee7b7", width=4)
        for i in range(3):
            r2 = base + 12 + i * 18 + pulse
            canvas.create_oval(cx - r2, cy - r2, cx + r2, cy + r2, outline="#34d399", width=2)

    root.after(30, lambda: animate(root))