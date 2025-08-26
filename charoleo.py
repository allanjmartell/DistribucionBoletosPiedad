import os
import subprocess
import io
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# === CONFIGURACIÓN ===
pdf_entrada = "BOLETA_SCRAP_FUNDICION_CARTON.pdf"
pdf_intermedio = "BOLETA_SCRAP_FUNDICION_CARTON.pdf"
salida_ps = "charoleado.ps"
grupo = 5
bandeja_blanca = 1
bandeja_roja = 2

# === FUNCIONES ===

def crear_pagina_roja():
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFillColorRGB(1, 0, 0)
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(300, 400, "HOJA ROJA")
    c.save()
    buffer.seek(0)
    return PdfReader(buffer).pages[0]

# Paso 1: Insertar hoja roja cada 5 páginas
print("🧱 Insertando hojas rojas...")
reader = PdfReader(pdf_entrada)
writer = PdfWriter()
pagina_roja = crear_pagina_roja()

total_paginas = len(reader.pages)
for i, page in enumerate(reader.pages):
    writer.add_page(page)
    if (i + 1) % grupo == 0:
        writer.add_page(pagina_roja)

with open(pdf_intermedio, "wb") as f:
    writer.write(f)

print(f"✅ PDF intermedio guardado como '{pdf_intermedio}'")

# Paso 2: Convertir a PS usando Ghostscript (en Windows)
print("🖨️ Convirtiendo a PostScript con Ghostscript...")
subprocess.run([
    "gswin64c",  # Asegúrate de que Ghostscript esté en tu PATH
    "-dNOPAUSE",
    "-dBATCH",
    "-sDEVICE=ps2write",
    f"-sOutputFile={salida_ps}",
    pdf_intermedio
], check=True)

# Paso 3: Insertar bandejas por página usando pdfmark
print("✏️ Insertando instrucciones de charoleo...")

with open(salida_ps, "r", encoding="latin1") as f:
    lines = f.readlines()

page_num = 0
for i, line in enumerate(lines):
    if line.startswith("%%Page:"):
        bandeja = bandeja_roja if ((page_num + 1) % (grupo + 1) == 0) else bandeja_blanca
        insert_cmd = f"[/MediaPosition {bandeja} /Setpagedevice pdfmark]\n"
        lines.insert(i + 1, insert_cmd)
        page_num += 1

with open(salida_ps, "w", encoding="latin1") as f:
    f.writelines(lines)

print(f"✅ PostScript corregido compatible con Distiller generado.")
