import os
import win32com.client

ruta_origen = r"E:\MACRO1"
ruta_destino = r"E:\MACRO2"

word = win32com.client.Dispatch("Word.Application")
word.Visible = False
word.DisplayAlerts = False

procesados = 0
fallidos = 0

for archivo in os.listdir(ruta_origen):
    if archivo.lower().endswith((".doc", ".docx")):
        origen = os.path.join(ruta_origen, archivo)
        destino = os.path.join(ruta_destino, archivo)

        try:
            doc = word.Documents.Open(origen, ReadOnly=True)
            doc.SaveAs(destino, FileFormat=16)  # 16 = DOCX limpio
            doc.Close(False)
            procesados += 1
        except Exception as e:
            fallidos += 1

word.Quit()

print("PROCESO TERMINADO")
print(f"Archivos procesados correctamente: {procesados}")
print(f"Archivos fallidos: {fallidos}")
