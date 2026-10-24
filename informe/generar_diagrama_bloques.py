"""
Genera el diagrama de bloques formal de lazo cerrado con Matplotlib.
Diseño vectorial de alta resolución (300 DPI), alineación limpia y estilo académico UTN.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(15, 7.2), dpi=300)
ax.set_xlim(0, 15)
ax.set_ylim(0, 7.5)
ax.axis("off")

# Paleta formal
C_REF = "#FFF3CD"      # Amarillo suave (Setpoint)
C_BLOCK = "#E8F0FE"    # Azul claro institucional
C_BORDER = "#1A73E8"   # Azul UTN
C_SUM = "#FFFFFF"      # Blanco para suma
C_PERT = "#FCE8E6"     # Rojo/rosa suave para perturbaciones
C_PERT_BORDER = "#D93025"
C_OUT = "#E6F4EA"      # Verde suave para salida / carga
C_OUT_BORDER = "#1E8E3E"
C_TEXT = "#202124"
C_ARROW = "#3C4043"

def draw_box(x, y, w, h, title, subtitle="", fill=C_BLOCK, border=C_BORDER, radius=0.15):
    rect = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.08,rounding_size={radius}",
        facecolor=fill, edgecolor=border, linewidth=1.6
    )
    ax.add_patch(rect)
    cx = x + w / 2.0
    if subtitle:
        ax.text(cx, y + h * 0.62, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_TEXT)
        ax.text(cx, y + h * 0.28, subtitle, ha="center", va="center", fontsize=7.8, color="#495057")
    else:
        ax.text(cx, y + h * 0.50, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_TEXT)

def draw_arrow(p1, p2, label="", label_pos=(0, 0), label_above=True, style="-|>", rad=0.0, lw=1.6, ls="-", color=C_ARROW):
    connectionstyle = f"arc3,rad={rad}" if rad != 0.0 else "arc3,rad=0"
    ax.annotate(
        "", xy=p2, xytext=p1,
        arrowprops=dict(
            arrowstyle=style, color=color, lw=lw,
            linestyle=ls, mutation_scale=14,
            shrinkA=0, shrinkB=0,
            connectionstyle=connectionstyle
        )
    )
    if label:
        lx = (p1[0] + p2[0]) / 2.0 + label_pos[0]
        ly = (p1[1] + p2[1]) / 2.0 + label_pos[1]
        va = "bottom" if label_above else "top"
        ax.text(lx, ly, label, ha="center", va=va, fontsize=8.2, fontweight="bold", color=color,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5, alpha=0.9))

# --- TITULO SUPERIOR ---
ax.text(7.5, 7.15, "SISTEMA DE CONTROL DE LAZO CERRADO PARA ADMINISTRACIÓN DE CPU (DVFS)",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0D47A1")
ax.text(7.5, 6.78, "Diagrama de Bloques Funcional Completo con Interconexión Eléctrica e Instrumentación",
        ha="center", va="center", fontsize=9.2, style="italic", color="#5F6368")

# --- BLOQUES PRINCIPALES (Línea directa Y = 3.9) ---
Y_DIR = 3.9

# 1. Entrada / Setpoint
draw_box(0.5, Y_DIR - 0.5, 1.8, 1.0, "Entrada / Setpoint", "θi = 75% (3.75 V)", fill=C_REF, border="#F9AB00")

# 2. Punto Suma (Círculo)
sum_circle = patches.Circle((3.0, Y_DIR), 0.35, facecolor=C_SUM, edgecolor="#202124", linewidth=1.8)
ax.add_patch(sum_circle)
ax.text(3.0, Y_DIR, "Σ", ha="center", va="center", fontsize=13, fontweight="bold", color="#202124")
ax.text(2.68, Y_DIR + 0.15, "+", fontsize=11, fontweight="bold", color="#1E8E3E")
ax.text(2.92, Y_DIR - 0.60, "−", fontsize=13, fontweight="bold", color="#D93025")

# 3. ADC
draw_box(3.8, Y_DIR - 0.5, 1.6, 1.0, "Conversor ADC", "10 bits (0 - 5 V)")

# 4. Controlador PID
draw_box(5.8, Y_DIR - 0.5, 2.0, 1.0, "Controlador Digital PID", "Banda Muerta (±5%)\nKp=0.45, Ki=0.08, Kd=0.25")

# 5. Actuador DVFS
draw_box(8.2, Y_DIR - 0.5, 1.9, 1.0, "Actuador DVFS", "P-States (1.2 a 3.6 GHz)\nPLL + Regulador VRM")

# 6. Planta CPU
draw_box(10.6, Y_DIR - 0.6, 2.1, 1.2, "Planta: CPU Multicore", "Capacidad: f·2500 req/s\nProtección PROCHOT#")

# 7. Salida
draw_box(13.2, Y_DIR - 0.5, 1.4, 1.0, "Salida y(t)", "% CPU instantáneo", fill=C_OUT, border=C_OUT_BORDER)

# --- CARGA (Arriba a la derecha Y = 5.4) ---
draw_box(13.0, 5.4, 1.7, 0.9, "Carga del Sistema", "Peticiones y Usuarios", fill="#F1F3F4", border="#5F6368")

# --- PERTURBACIONES (Arriba de la planta Y = 5.4) ---
draw_box(9.5, 5.4, 1.5, 0.9, "Perturbación P1", "Ataque DoS (+4.5k req)", fill=C_PERT, border=C_PERT_BORDER)
draw_box(11.3, 5.4, 1.5, 0.9, "Perturbación P2", "Throttling (95°C / -40%)", fill=C_PERT, border=C_PERT_BORDER)

# --- RAMA DE REALIMENTACIÓN (Abajo Y = 1.3) ---
Y_FB = 1.3
# Elemento de Medición
draw_box(9.5, Y_FB - 0.5, 2.3, 1.0, "Elemento de Medición", "Contadores MSR / OS\n+ Microcontrolador")

# Transductor DAC
draw_box(5.8, Y_FB - 0.5, 2.1, 1.0, "Transductor DAC H", "MCP4725 (12 bits)\nH = 0.05 V/%  (0 - 5 V)")

# --- CONEXIONES / FLECHAS ---
# Línea directa
draw_arrow((2.3, Y_DIR), (2.65, Y_DIR), "θi (3.75V)", label_pos=(0, 0.18))
draw_arrow((3.35, Y_DIR), (3.8, Y_DIR), "e(t) [V]", label_pos=(0, 0.18))
draw_arrow((5.4, Y_DIR), (5.8, Y_DIR), "e(k)", label_pos=(0, 0.18))
draw_arrow((7.8, Y_DIR), (8.2, Y_DIR), "u(k) [GHz]", label_pos=(0, 0.18))
draw_arrow((10.1, Y_DIR), (10.6, Y_DIR), "f_cpu", label_pos=(0, 0.18))
draw_arrow((12.7, Y_DIR), (13.2, Y_DIR), "y(t)", label_pos=(0, 0.18))

# Conexión hacia Carga
ax.plot([13.9, 13.9], [Y_DIR + 0.5, 5.4], color=C_ARROW, lw=1.6)
ax.annotate("", xy=(13.9, 5.4), xytext=(13.9, Y_DIR + 0.5),
            arrowprops=dict(arrowstyle="-|>", color=C_ARROW, lw=1.6, mutation_scale=14))

# Conexiones de Perturbaciones hacia Planta
ax.annotate("", xy=(11.1, Y_DIR + 0.6), xytext=(10.25, 5.4),
            arrowprops=dict(arrowstyle="-|>", color=C_PERT_BORDER, lw=1.5, linestyle="--", mutation_scale=12))
ax.annotate("", xy=(11.8, Y_DIR + 0.6), xytext=(12.05, 5.4),
            arrowprops=dict(arrowstyle="-|>", color=C_PERT_BORDER, lw=1.5, linestyle="--", mutation_scale=12))

# Realimentación: Salida -> Medición -> DAC -> Suma
# Bajada desde salida
ax.plot([13.9, 13.9], [Y_DIR - 0.5, Y_FB], color=C_ARROW, lw=1.6)
ax.plot([13.9, 11.8], [Y_FB, Y_FB], color=C_ARROW, lw=1.6)
ax.annotate("", xy=(11.8, Y_FB), xytext=(12.0, Y_FB),
            arrowprops=dict(arrowstyle="-|>", color=C_ARROW, lw=1.6, mutation_scale=14))

# Medición a DAC
draw_arrow((9.5, Y_FB), (7.9, Y_FB), "Dato digital %CPU", label_pos=(0, 0.16))

# DAC a Punto Suma
ax.plot([5.8, 3.0], [Y_FB, Y_FB], color=C_ARROW, lw=1.6)
ax.plot([3.0, 3.0], [Y_FB, Y_DIR - 0.35], color=C_ARROW, lw=1.6)
ax.annotate("", xy=(3.0, Y_DIR - 0.35), xytext=(3.0, Y_DIR - 0.6),
            arrowprops=dict(arrowstyle="-|>", color=C_ARROW, lw=1.6, mutation_scale=14))
ax.text(3.15, 2.5, "f(t) [V]\n(Realimentación)", ha="left", va="center", fontsize=8.5, fontweight="bold", color="#D93025")

plt.tight_layout()
plt.savefig("informe/fig_bloques.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print("Diagrama de bloques mejorado en informe/fig_bloques.png")
