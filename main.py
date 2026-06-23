import tkinter as tk
from gui import init_gui, set_start_callback, set_stop_callback
import assistant
import threading

root = tk.Tk()

init_gui(root)

# wire GUI buttons to assistant control functions
set_start_callback(assistant.start_listening)
set_stop_callback(assistant.stop_listening)

threading.Thread(target=assistant.assistant_loop, daemon=True).start()

root.mainloop()