import os
import zipfile
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image

# =========================
# UTILIDADES
# =========================

def seleccionar_archivo(tipos):
    return filedialog.askopenfilename(title="Seleccionar archivo", filetypes=tipos)

def seleccionar_archivos(tipos):
    return filedialog.askopenfilenames(title="Seleccionar archivos", filetypes=tipos)

def seleccionar_carpeta():
    return filedialog.askdirectory(title="Seleccionar carpeta")

# =========================
# IMÁGENES
# =========================

def cambiar_formato_imagen():
    archivo = seleccionar_archivo([("Imágenes","*.jpg *.png *.webp")])
    if not archivo: return

    formato = messagebox.askquestion(
        "Formato",
        "¿Convertir a PNG?\n(Sí = PNG | No = JPG)"
    )

    nuevo = "png" if formato == "yes" else "jpg"
    carpeta = seleccionar_carpeta()
    if not carpeta: return

    img = Image.open(archivo)
    nombre = os.path.splitext(os.path.basename(archivo))[0]
    salida = os.path.join(carpeta, f"{nombre}.{nuevo}")
    img.save(salida)

    messagebox.showinfo("Listo", f"Imagen creada:\n{salida}")

def imagenes_a_pdf():
    archivos = seleccionar_archivos([("Imágenes","*.jpg *.png")])
    if not archivos: return

    carpeta = seleccionar_carpeta()
    if not carpeta: return

    imagenes = [Image.open(a).convert("RGB") for a in archivos]
    salida = os.path.join(carpeta, "imagenes.pdf")
    imagenes[0].save(salida, save_all=True, append_images=imagenes[1:])

    messagebox.showinfo("Listo", f"PDF creado:\n{salida}")

# =========================
# VIDEO / AUDIO
# =========================

def video_a_audio():
    archivo = seleccionar_archivo([("Videos","*.mp4 *.mkv *.avi")])
    if not archivo: return

    carpeta = seleccionar_carpeta()
    if not carpeta: return

    nombre = os.path.splitext(os.path.basename(archivo))[0]
    salida = os.path.join(carpeta, nombre + ".mp3")

    subprocess.run(["ffmpeg", "-i", archivo, salida])
    messagebox.showinfo("Listo", f"Audio creado:\n{salida}")

def audio_a_video():
    # 1️⃣ Seleccionar AUDIO primero
    audio = filedialog.askopenfilename(
        title="Seleccionar archivo de AUDIO (MP3, WAV, etc.)",
        filetypes=[("Todos los archivos", "*.*")]
    )
    if not audio:
        return

    if not audio.lower().endswith((".mp3", ".wav", ".aac", ".ogg", ".m4a", ".flac")):
        messagebox.showerror(
            "Error",
            "El archivo seleccionado NO es un audio válido."
        )
        return

    # 2️⃣ Seleccionar IMAGEN
    imagen = filedialog.askopenfilename(
        title="Seleccionar IMAGEN para el video",
        filetypes=[("Imágenes", "*.jpg *.png")]
    )
    if not imagen:
        return

    # 3️⃣ Seleccionar carpeta destino
    carpeta = filedialog.askdirectory(
        title="Seleccionar carpeta de destino"
    )
    if not carpeta:
        return

    # 4️⃣ Crear video
    nombre = os.path.splitext(os.path.basename(audio))[0]
    salida = os.path.join(carpeta, nombre + ".mp4")

    subprocess.run([
        "ffmpeg",
        "-loop", "1",
        "-i", imagen,
        "-i", audio,
        "-c:v", "libx264",
        "-c:a", "aac",
        "-shortest",
        salida
    ])

    messagebox.showinfo(
        "Proceso terminado",
        f"🎬 Video creado correctamente:\n\n{salida}"
    )



# =========================
# ZIP
# =========================

def carpeta_a_zip():
    carpeta = seleccionar_carpeta()
    if not carpeta: return

    destino = filedialog.asksaveasfilename(
        defaultextension=".zip",
        filetypes=[("ZIP","*.zip")]
    )
    if not destino: return

    with zipfile.ZipFile(destino, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(carpeta):
            for file in files:
                ruta = os.path.join(root, file)
                zipf.write(ruta, arcname=os.path.relpath(ruta, carpeta))

    messagebox.showinfo("Listo", f"ZIP creado:\n{destino}")

def zip_a_carpeta():
    archivo = seleccionar_archivo([("ZIP","*.zip")])
    if not archivo: return

    carpeta = seleccionar_carpeta()
    if not carpeta: return

    with zipfile.ZipFile(archivo, 'r') as zipf:
        zipf.extractall(carpeta)

    messagebox.showinfo("Listo", f"ZIP extraído en:\n{carpeta}")

# =========================
# INTERFAZ
# =========================

root = tk.Tk()
root.title("Conversor de Utilidades")
root.geometry("420x480")

tk.Label(root, text="CONVERSOR DE UTILIDADES", font=("Arial",16,"bold")).pack(pady=10)

tk.Button(root, text="Cambiar formato de imagen", width=35, command=cambiar_formato_imagen).pack(pady=5)
tk.Button(root, text="Imágenes → PDF", width=35, command=imagenes_a_pdf).pack(pady=5)
tk.Button(root, text="Video → Audio (MP3)", width=35, command=video_a_audio).pack(pady=5)
tk.Button(root, text="Audio → Video", width=35, command=audio_a_video).pack(pady=5)
tk.Button(root, text="Carpeta → ZIP", width=35, command=carpeta_a_zip).pack(pady=5)
tk.Button(root, text="ZIP → Carpeta", width=35, command=zip_a_carpeta).pack(pady=5)

tk.Button(root, text="Salir", width=35, command=root.quit).pack(pady=20)

root.mainloop()
