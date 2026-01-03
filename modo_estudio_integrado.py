# modo_estudio_integrado.py
# Requiere: psutil, keyboard
# Ejecutar como administrador.

import ctypes
import sys
import os
import subprocess
import time
import threading
import tkinter as tk
from tkinter import messagebox, filedialog
import psutil
import keyboard

# -------------------------
# WinAPI helpers via ctypes
# -------------------------
user32 = ctypes.WinDLL('user32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

CreateDesktopW = user32.CreateDesktopW
CreateDesktopW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p,
                           ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p]
CreateDesktopW.restype = ctypes.c_void_p

OpenDesktopW = user32.OpenDesktopW
OpenDesktopW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_bool, ctypes.c_uint]
OpenDesktopW.restype = ctypes.c_void_p

SwitchDesktop = user32.SwitchDesktop
SwitchDesktop.argtypes = [ctypes.c_void_p]
SwitchDesktop.restype = ctypes.c_bool

CloseDesktop = user32.CloseDesktop
CloseDesktop.argtypes = [ctypes.c_void_p]
CloseDesktop.restype = ctypes.c_bool

# --- FIX COMPLETO PARA OBTENER EL DESKTOP CORRECTO ---
GetThreadDesktop = user32.GetThreadDesktop
GetThreadDesktop.argtypes = [ctypes.c_uint]
GetThreadDesktop.restype = ctypes.c_void_p

GetCurrentThreadId = kernel32.GetCurrentThreadId
GetCurrentThreadId.restype = ctypes.c_uint
# ------------------------------------------------------


# -------------------------
# Comprueba elevación
# -------------------------
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if not is_admin():
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
    sys.exit()

# -------------------------
# Configuración
# -------------------------
DESKTOP_NAME = "StudyDesktop_1"
PERMITIDOS = {
    "chrome.exe",
    "winword.exe",
    "excel.exe",
    "powerpnt.exe",
    "acrord32.exe",
    "msedge.exe"
}
TECLAS_PERMITIDAS = {"up","down","left","right","space","enter","tab","backspace"}
TECLAS_BLOQUEAR = [
    "win", "alt+tab", "alt", "alt+f4", "ctrl+esc", "ctrl+shift+esc",
    "ctrl+alt+del", "win+tab"
]

# -------------------------
# Bloqueo de teclas
# -------------------------
def activar_bloqueo_teclas():
    for k in TECLAS_BLOQUEAR:
        try: keyboard.block_key(k)
        except: pass

    def hook(e):
        name = e.name
        if name is None:
            return
        name = name.lower()
        if name in TECLAS_PERMITIDAS:
            return
        return False  
    keyboard.hook(hook)

def desactivar_bloqueo_teclas():
    try: keyboard.unhook_all()
    except: pass
    for k in TECLAS_BLOQUEAR:
        try: keyboard.unblock_key(k)
        except: pass

# -------------------------
# Administrar procesos
# -------------------------
def cerrar_no_permitidos():
    for p in psutil.process_iter(['pid','name']):
        try:
            name = p.info['name']
            if not name:
                continue
            if name.lower() in {"python.exe", "pythonw.exe"}:
                continue
            if name.lower() not in PERMITIDOS:
                try: p.kill()
                except: pass
        except:
            pass

# -------------------------
# Desktop aislado
# -------------------------
def crear_y_switch_desktop(name):
    hDesk = CreateDesktopW(name, None, None, 0, 0x000F, None)
    if not hDesk:
        raise RuntimeError("No se pudo crear el desktop.")
    ok = SwitchDesktop(hDesk)
    if not ok:
        CloseDesktop(hDesk)
        raise RuntimeError("No se pudo cambiar al desktop.")
    return hDesk

def volver_desktop_original(hOld):
    if hOld:
        try: SwitchDesktop(hOld)
        except: pass

# -------------------------
# Ejecutar programa en desktop
# -------------------------
def run_in_desktop(cmd_list, desktop_name):
    si = subprocess.STARTUPINFO()
    si.lpDesktop = desktop_name
    try:
        return subprocess.Popen(cmd_list, startupinfo=si)
    except:
        return None

# -------------------------
# Mostrar/ocultar explorer
# -------------------------
def ocultar_explorer():
    for p in psutil.process_iter(['pid','name']):
        try:
            if p.info['name'] and p.info['name'].lower() == 'explorer.exe':
                p.kill()
        except: pass

def mostrar_explorer():
    try:
        subprocess.Popen("explorer.exe")
    except:
        pass

# -------------------------
# Temporizador
# -------------------------
class TimerWindow:
    def __init__(self, total_seconds):
        self.root = tk.Tk()
        self.root.title("Study Mode Timer")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="black")
        self.label = tk.Label(self.root, font=("Arial", 48, "bold"), fg="lime", bg="black")
        self.label.pack(expand=True)
        self.total = total_seconds
        self.update_label()
        w = self.root.winfo_screenwidth()
        h = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+0+0")

    def update_label(self):
        m = self.total // 60
        s = self.total % 60
        self.label.config(text=f"{m:02d}:{s:02d}")
        if self.total <= 0:
            self.root.quit()
            return
        self.total -= 1
        self.root.after(1000, self.update_label)

    def start(self):
        self.root.mainloop()
        try: self.root.destroy()
        except: pass

# -------------------------
# Flujo principal
# -------------------------
def modo_estudio_integrado(total_seconds, archivo):

    # --- FIX IMPORTANTE ---
    hCurrent = GetThreadDesktop(GetCurrentThreadId())
    # -----------------------

    hNew = crear_y_switch_desktop(DESKTOP_NAME)

    try:
        ocultar_explorer()
        activar_bloqueo_teclas()

        stop_flag = threading.Event()

        def vigilancia_loop():
            while not stop_flag.is_set():
                cerrar_no_permitidos()
                time.sleep(0.5)

        threading.Thread(target=vigilancia_loop, daemon=True).start()

        ext = os.path.splitext(archivo)[1].lower()
        proc = None

        if ext == ".pdf":
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
            ]
            chrome = next((p for p in chrome_paths if os.path.exists(p)), None)
            if chrome:
                proc = run_in_desktop([chrome, "--kiosk", archivo], DESKTOP_NAME)
        elif ext in (".docx", ".doc"):
            proc = run_in_desktop(["winword", archivo], DESKTOP_NAME)
        elif ext in (".xlsx", ".xls"):
            proc = run_in_desktop(["excel", archivo], DESKTOP_NAME)
        elif ext in (".pptx", ".ppt"):
            proc = run_in_desktop(["powerpnt", archivo], DESKTOP_NAME)
        else:
            proc = run_in_desktop([archivo], DESKTOP_NAME)

        timer = TimerWindow(total_seconds)
        timer.start()

        stop_flag.set()
        time.sleep(0.5)

        try:
            if proc and proc.poll() is None:
                proc.terminate()
                time.sleep(1)
                if proc.poll() is None:
                    proc.kill()
        except:
            pass

    finally:
        try: volver_desktop_original(hCurrent)
        except: pass
        mostrar_explorer()
        desactivar_bloqueo_teclas()
        try: CloseDesktop(hNew)
        except: pass

# -------------------------
# GUI inicial
# -------------------------
def seleccionar_y_iniciar():
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo("Study Mode", "Selecciona el archivo que abrirás en modo estudio (PDF, Word, PowerPoint, Excel).")
    archivo = filedialog.askopenfilename(
        title="Seleccionar archivo",
        filetypes=[
            ("PDF","*.pdf"),
            ("Word","*.docx"),
            ("PowerPoint","*.pptx"),
            ("Excel","*.xlsx"),
            ("All files","*.*")
        ])
    root.destroy()

    if not archivo:
        print("No file chosen; exiting.")
        return

    win = tk.Tk()
    win.title("Set Study Time")
    tk.Label(win, text="Minutes:", font=("Arial",14)).pack(padx=10,pady=6)

    ent = tk.Entry(win, font=("Arial",14), justify="center")
    ent.insert(0,"25")
    ent.pack(padx=10,pady=6)

    def on_ok():
        try:
            mins = int(ent.get())
            win.destroy()
            modo_estudio_integrado(mins*60, archivo)
        except Exception as e:
            messagebox.showerror("Error real:", str(e))

    tk.Button(win, text="Start", command=on_ok, font=("Arial",12)).pack(pady=10)
    win.mainloop()

if __name__ == "__main__":
    seleccionar_y_iniciar()
