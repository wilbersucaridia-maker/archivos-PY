import ctypes
import sys
import subprocess
import tkinter as tk
from tkinter import filedialog
import keyboard
import time
import os
import psutil

# ==========================
# EJECUTAR COMO ADMIN
# ==========================
if not ctypes.windll.shell32.IsUserAnAdmin():
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )
    sys.exit()

# ==========================
# TECLAS A BLOQUEAR
# ==========================
todas_las_teclas = [
    "esc", "f1","f2","f3","f4","f5","f6","f7","f8","f9","f10","f11","f12",
    "alt", "alt+tab", "alt+f4", "alt+esc",
    "ctrl+esc", "ctrl+shift+esc", "ctrl+alt+del",
    "win", "left windows", "right windows",
    "ctrl+t","ctrl+w","ctrl+l","ctrl+r","ctrl+n",
    "ctrl+shift+n","ctrl+shift+t",
    "home","end","page up","page down",
    "insert","delete"
]

teclas_permitidas = ["up","down","left","right","space","enter","tab","backspace"]

def activar_bloqueo_teclas():
    for tecla in todas_las_teclas:
        if tecla not in teclas_permitidas:
            try: keyboard.block_key(tecla)
            except: pass

def desactivar_bloqueo_teclas():
    for tecla in todas_las_teclas:
        try: keyboard.unblock_key(tecla)
        except: pass

# ==========================
# OCULTAR / MOSTRAR BARRA DE TAREAS
# ==========================
def ocultar_barra_tareas():
    SW_HIDE = 0
    hwnd = ctypes.windll.user32.FindWindowW("Shell_TrayWnd", None)
    ctypes.windll.user32.ShowWindow(hwnd, SW_HIDE)

def mostrar_barra_tareas():
    SW_SHOW = 5
    hwnd = ctypes.windll.user32.FindWindowW("Shell_TrayWnd", None)
    ctypes.windll.user32.ShowWindow(hwnd, SW_SHOW)

# ==========================
# LISTA BLANCA DE PROCESOS
# ==========================
PERMITIDOS = [
    "chrome.exe",
    "winword.exe",
    "excel.exe",
    "acrord32.exe",
    "powerpnt.exe",  # PowerPoint
    "python.exe",
    "pythonw.exe"
]

# ==========================
# CERRAR PROCESOS NO PERMITIDOS
# ==========================
def cerrar_no_permitidos():
    for proc in psutil.process_iter(['pid','name']):
        try:
            name = proc.info['name'].lower()
        except:
            continue
        if name not in PERMITIDOS:
            try: proc.kill()
            except: pass

# ==========================
# ABRIR ARCHIVOS
# ==========================
def abrir_archivo(ruta):
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".pdf":
        # Chrome kiosko
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        if not os.path.exists(chrome):
            chrome = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        return subprocess.Popen([chrome, "--kiosk", ruta])
    elif ext in [".docx", ".doc"]:
        return subprocess.Popen(["winword", ruta])
    elif ext in [".xlsx", ".xls"]:
        return subprocess.Popen(["excel", ruta])
    elif ext in [".pptx", ".ppt"]:
        return subprocess.Popen(["powerpnt", ruta])
    else:
        # abrir con default
        return subprocess.Popen(["start", ruta], shell=True)

# ==========================
# MODO ESTUDIO PRINCIPAL
# ==========================
def iniciar_estudio():
    try: horas = int(entry_horas.get())
    except: horas = 0
    try: minutos = int(entry_min.get())
    except: minutos = 0

    total_segundos = horas*3600 + minutos*60
    if total_segundos <= 0:
        label_estado.config(text="Ingresa un tiempo válido")
        return

    ventana_time.destroy()

    # Seleccionar archivo
    root = tk.Tk()
    root.withdraw()
    archivo = filedialog.askopenfilename(
        title="Select file to study",
        filetypes=[("PDF","*.pdf"),("Word","*.docx"),("PowerPoint","*.pptx"),("Excel","*.xlsx"),("All files","*.*")]
    )
    root.destroy()
    if not archivo: sys.exit()

    # Activar bloqueo
    activar_bloqueo_teclas()
    ocultar_barra_tareas()

    proceso = abrir_archivo(archivo)

    # Ventana fullscreen con temporizador
    ventana = tk.Tk()
    ventana.attributes("-fullscreen", True)
    ventana.overrideredirect(True)
    ventana.configure(bg="black")
    ventana.bind("<Button-3>", lambda e: "break")  # bloquear clic derecho

    label = tk.Label(ventana, text="", font=("Arial", 40, "bold"), fg="lime", bg="black")
    label.pack(pady=50)

    segundos = total_segundos
    while segundos >= 0:
        m = segundos // 60
        s = segundos % 60
        label.config(text=f"{m:02d}:{s:02d}")
        ventana.update()
        cerrar_no_permitidos()  # cerrar procesos no permitidos constantemente
        time.sleep(1)
        segundos -= 1

    # Termina modo estudio
    try: proceso.kill()
    except: pass
    desactivar_bloqueo_teclas()
    mostrar_barra_tareas()
    ventana.destroy()
    sys.exit()

# ==========================
# VENTANA INICIAL
# ==========================
ventana_time = tk.Tk()
ventana_time.title("Set Study Time")
ventana_time.geometry("400x300")

tk.Label(ventana_time, text="Hours:", font=("Arial",18)).pack(pady=5)
entry_horas = tk.Entry(ventana_time, font=("Arial",18), justify="center")
entry_horas.pack(pady=5)

tk.Label(ventana_time, text="Minutes:", font=("Arial",18)).pack(pady=5)
entry_min = tk.Entry(ventana_time, font=("Arial",18), justify="center")
entry_min.pack(pady=5)

tk.Button(ventana_time, text="Start", font=("Arial",18), command=iniciar_estudio).pack(pady=15)

label_estado = tk.Label(ventana_time, text="", fg="red", font=("Arial",14))
label_estado.pack()

ventana_time.mainloop()
