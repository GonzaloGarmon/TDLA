"""
Compilador del Informe Formal Académico (Estilo LaTeX / Typst).
Compila 'informe_formal.typ' generando el PDF final de alta calidad académica:
- Tipografía Computer Modern
- Fórmulas matemáticas en notación vectorial nativa
- Tablas y figuras académicas
- Índice sincronizado automáticamente
"""
import os
import subprocess
import shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
TYP_PATH = os.path.join(AQUI, "informe_formal.typ")
PDF_PATH = os.path.join(RAIZ, "k4521 - Garmon G, Fernandez Cruz M - TFI 2026-II.pdf")

def compilar():
    typst_bin = shutil.which("typst") or "/opt/homebrew/bin/typst"
    if not os.path.exists(typst_bin):
        raise FileNotFoundError(f"No se encontró el binario de Typst en: {typst_bin}")
        
    print(f"Compilando informe académico desde: {TYP_PATH}")
    cmd = [typst_bin, "compile", TYP_PATH, PDF_PATH]
    subprocess.run(cmd, check=True)
    
    size_mb = os.path.getsize(PDF_PATH) / (1024 * 1024)
    print(f"✓ PDF compilado exitosamente: {PDF_PATH} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    compilar()
