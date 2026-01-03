import tkinter as tk
import time

# Ventana
root = tk.Tk()
root.title("Reloj Pomodoro")
root.attributes("-topmost", True)  # Siempre encima
root.overrideredirect(True)        # Sin bordes
root.configure(bg="black")

# Texto
label = tk.Label(root, font=("Arial", 28, "bold"), fg="lime", bg="black")
label.pack()

modo = "hora"   # hora | cronometro | pomodoro
corriendo = False
tiempo_inicio = 0
pomodoro_restante = 25 * 60  # 25 minutos

def actualizar():
    global pomodoro_restante
    if modo == "hora":
        label.config(text=time.strftime("%H:%M:%S"))
    
    elif modo == "cronometro":
        if corriendo:
            t = time.time() - tiempo_inicio
            label.config(text=time.strftime("%H:%M:%S", time.gmtime(t)))
    
    elif modo == "pomodoro":
        if corriendo and pomodoro_restante > 0:
            pomodoro_restante -= 1
            m = pomodoro_restante // 60
            s = pomodoro_restante % 60
            label.config(text=f"{m:02d}:{s:02d}")

    root.after(1000, actualizar)

def iniciar_cronometro(event):
    global modo, corriendo, tiempo_inicio
    modo = "cronometro"
    tiempo_inicio = time.time()
    corriendo = True

def iniciar_pomodoro(event):
    global modo, corriendo, pomodoro_restante
    modo = "pomodoro"
    pomodoro_restante = 25 * 60
    corriendo = True

def mostrar_hora(event):
    global modo, corriendo
    modo = "hora"
    corriendo = False

# Controles con el teclado
root.bind("c", iniciar_cronometro)   # iniciar cronometro
root.bind("p", iniciar_pomodoro)     # iniciar pomodoro
root.bind("h", mostrar_hora)         # mostrar hora
root.bind("<Escape>", lambda e: root.destroy())  # cerrar

actualizar()
root.mainloop()
