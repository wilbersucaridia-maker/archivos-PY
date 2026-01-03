import tkinter as tk
import win32gui, win32con
import threading
import time
import keyboard

# --- Configuración ---
TEXT = "Te Amo Laurita"
FONT = ("Vivaldi", 100, "bold")
COLOR = "black"
ALPHA = 0.15        # transparencia general 0.05 - 0.5
MOVE_SPEED = 0.05  # menor = más suave
STEP = 1            # pixeles por movimiento
TRANSPARENT_COLOR = "#ff00ff"  # color “invisible” en Windows

# --- Crear ventana ---
root = tk.Tk()
root.title("MarcaDeAgua")
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-alpha", ALPHA)
root.config(bg=TRANSPARENT_COLOR)
root.attributes("-transparentcolor", TRANSPARENT_COLOR)

# --- Texto ---
label = tk.Label(root, text=TEXT, font=FONT, fg=COLOR, bg=TRANSPARENT_COLOR)
label.pack()

# --- Centrar ventana ---
root.update_idletasks()
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
width = label.winfo_reqwidth()
height = label.winfo_reqheight()
x = (screen_width // 2) - (width // 2)
y = (screen_height // 2) - (height // 2)
root.geometry(f"+{x}+{y}")

# --- Mover ventana con mouse ---
def start_move(e):
    root.x = e.x
    root.y = e.y

def move_window(e):
    x = e.x_root - root.x
    y = e.y_root - root.y
    root.geometry(f"+{x}+{y}")

label.bind("<Button-1>", start_move)
label.bind("<B1-Motion>", move_window)

# --- Click-through ---
root.update_idletasks()
hwnd = win32gui.FindWindow(None, "MarcaDeAgua")
style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
style |= win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT
win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, style)

# --- Movimiento automático suave ---
def smooth_move():
    global x, y
    dx, dy = STEP, STEP
    while True:
        x += dx
        y += dy
        if x + width > screen_width or x < 0:
            dx = -dx
        if y + height > screen_height or y < 0:
            dy = -dy
        root.geometry(f"+{x}+{y}")
        time.sleep(MOVE_SPEED)

threading.Thread(target=smooth_move, daemon=True).start()

# --- Ocultar / mostrar con F9 ---
visible = True
def toggle_visibility():
    global visible
    visible = not visible
    if visible:
        root.deiconify()
    else:
        root.withdraw()

keyboard.add_hotkey("F9", toggle_visibility)

root.mainloop()
