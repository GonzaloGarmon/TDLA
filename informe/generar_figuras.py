"""
Genera las figuras y métricas del informe a partir de simulacion.py.
Usa una semilla fija para que los números del informe coincidan con los gráficos.
Ejecutar desde la carpeta informe/:  uv run python generar_figuras.py
"""
import json
import os
import sys
import subprocess

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
os.chdir(AQUI)  # simulacion.py escribe tablero_control.txt y simulacion_cpu.png en el cwd

import simulacion as sim  # noqa: E402

SEMILLA = 2026
np.random.seed(SEMILLA)
r = sim.ejecutar_simulacion(interactive_log=False, delay=0.0)

t = r["tiempos"]
cpu = r["cpu_usage"]
f = r["frecuencia_cpu"]
sp, tol = sim.SETPOINT_CPU_PCT, sim.MARGEN_TOLERANCIA_PCT
en_banda = np.abs(cpu - sp) <= tol


def recuperacion(fin_evento):
    """Primer instante >= fin_evento a partir del cual la CPU permanece 5 ciclos en banda."""
    for k in range(fin_evento, len(t) - 5):
        if en_banda[k:k + 5].all():
            return int(k)
    return None


def resumen_evento(nombre, ini, fin):
    tramo = slice(ini, fin + 1)
    rec = recuperacion(fin + 1)
    post = slice(fin + 1, (rec or fin + 1) + 1)
    return {
        "evento": nombre,
        "inicio": ini,
        "fin": fin,
        "cpu_max": round(float(cpu[tramo].max()), 1),
        "ciclos_cpu_100": int((cpu[tramo] >= 99.9).sum()),
        "f_antes": round(float(f[ini - 1]), 2),
        "f_max": round(float(f[tramo].max()), 2),
        "t_f_max": int(ini + np.argmax(f[tramo])),
        "cpu_min_post": round(float(cpu[post].min()), 1),
        "recupera_en": rec,
        "t_recuperacion": (rec - fin) if rec is not None else None,
    }


normal = np.ones(len(t), dtype=bool)
for a, b in [(80, 120), (140, 175), (200, 240)]:
    normal[a:b] = False

metricas = {
    "semilla": SEMILLA,
    "pct_tiempo_en_banda": round(100 * float(en_banda.mean()), 1),
    "pct_tiempo_en_banda_regimen_normal": round(100 * float(en_banda[normal].mean()), 1),
    "cpu_media_regimen_normal": round(float(cpu[normal].mean()), 2),
    "cpu_desvio_regimen_normal": round(float(cpu[normal].std()), 2),
    "error_medio_regimen_normal": round(float((cpu[normal] - sp).mean()), 2),
    "f_media_regimen_normal": round(float(f[normal].mean()), 2),
    "ciclos_con_actuacion_regimen_normal": int((np.abs(r["señal_control"][normal]) > 0).sum()),
    "ciclos_regimen_normal": int(normal.sum()),
    "eventos": [
        resumen_evento("DoS 1", 80, 90),
        resumen_evento("Throttling", 140, 160),
        resumen_evento("DoS 2", 200, 210),
    ],
}
with open("metricas.json", "w", encoding="utf-8") as fh:
    json.dump(metricas, fh, indent=2, ensure_ascii=False)
print(json.dumps(metricas, indent=2, ensure_ascii=False))

# ---------------------------------------------------------------- Figura zoom DoS 1
fig, ax1 = plt.subplots(figsize=(11, 4.2))
z = slice(70, 125)
ax1.plot(t[z], cpu[z], color="#1f77b4", lw=2, label="% CPU (salida)")
ax1.axhline(sp, color="red", ls="--", label="Setpoint 75 %")
ax1.axhspan(sp - tol, sp + tol, color="orange", alpha=0.12, label="Banda muerta ±5 %")
ax1.axvspan(80, 90, color="#6f42c1", alpha=0.10, label="Ataque DoS")
ax1.set_ylabel("% CPU")
ax1.set_xlabel("Tiempo [ciclos de scan = s]")
ax1.set_ylim(40, 105)
ax2 = ax1.twinx()
ax2.step(t[z], f[z], where="post", color="#28a745", lw=2, label="Frecuencia DVFS")
ax2.set_ylabel("Frecuencia [GHz]", color="#28a745")
ax2.set_ylim(1.0, 4.0)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="lower right", fontsize=8, framealpha=0.95)
ax1.grid(ls="--", alpha=0.4)
ax1.set_title("Detalle del primer ataque DoS (t = 80 a 90 s)", fontweight="bold")
fig.tight_layout()
fig.savefig("fig_zoom_dos.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- Figura zoom throttling
fig, ax1 = plt.subplots(figsize=(11, 4.2))
z = slice(130, 175)
ax1.plot(t[z], cpu[z], color="#1f77b4", lw=2, label="% CPU (salida)")
ax1.axhline(sp, color="red", ls="--", label="Setpoint 75 %")
ax1.axhspan(sp - tol, sp + tol, color="orange", alpha=0.12, label="Banda muerta ±5 %")
ax1.axvspan(140, 160, color="#dc3545", alpha=0.10, label="Throttling (T ≥ 90 °C)")
ax1.set_ylabel("% CPU")
ax1.set_xlabel("Tiempo [ciclos de scan = s]")
ax1.set_ylim(40, 105)
ax2 = ax1.twinx()
ax2.step(t[z], f[z], where="post", color="#28a745", lw=2, label="Frecuencia DVFS")
ax2.axhline(2.6, color="#28a745", ls=":", label="Tope en contingencia 2,6 GHz")
ax2.set_ylabel("Frecuencia [GHz]", color="#28a745")
ax2.set_ylim(1.0, 4.0)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="lower right", fontsize=8, framealpha=0.95)
ax1.grid(ls="--", alpha=0.4)
ax1.set_title("Detalle de la falla térmica (t = 140 a 160 s): saturación del actuador", fontweight="bold")
fig.tight_layout()
fig.savefig("fig_zoom_throttling.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- Diagrama de bloques (Graphviz)
dot = r"""
digraph G {
  rankdir=LR; splines=spline; nodesep=0.55; ranksep=0.5; newrank=true;
  node [shape=box, style="rounded,filled", fillcolor="#eef3fb", color="#2b4c7e", fontname="Helvetica", fontsize=11];
  edge [color="#2b4c7e", fontname="Helvetica", fontsize=9];
  ref  [label="Entrada θi\n75 % ≙ 3,75 V", shape=box, fillcolor="#fff4e0"];
  sum  [label="Σ\n(+ / −)", shape=circle, fillcolor="#ffffff", width=0.7, fixedsize=true];
  adc  [label="ADC 10 bits\n(0–5 V)"];
  ctl  [label="Controlador PID\n+ banda muerta ±5 %\n(Gc)"];
  act  [label="Actuador DVFS\nP-states 1,2–3,6 GHz\n(PLL + VRM)"];
  pla  [label="Proceso / Planta\nCPU multinúcleo\n(Gp)"];
  out  [label="Salida\n% uso de CPU", shape=box, fillcolor="#e8f6ec"];
  car  [label="Carga\nusuarios / tareas", shape=box, fillcolor="#e8f6ec"];
  med  [label="Medición\ncontadores HW (MSR)\n+ μC"];
  dac  [label="DAC 12 bits\nMCP4725\n(H = 0,05 V/%)"];
  p1   [label="P1 externa\nAtaque DoS", shape=note, fillcolor="#f3e8ff"];
  p2   [label="P2 interna\nThermal throttling", shape=note, fillcolor="#fde8ea"];

  ref -> sum [label="θi"];
  sum -> adc [label="e(t)"];
  adc -> ctl [label="e[k]"];
  ctl -> act [label="u[k]"];
  act -> pla [label="f_cpu"];
  pla -> out;
  out -> car;
  out -> med [weight=0];
  dac -> med [dir=back, label="%CPU digital"];
  sum -> dac [dir=back, label="f(t) [V]"];
  p1 -> pla [style=dashed];
  p2 -> pla [style=dashed];
  {rank=same; sum; dac_anchor [style=invis, shape=point, width=0];}
  {rank=same; act; p1; p2;}
  {rank=same; ctl; dac;}
  {rank=same; out; med;}
}
"""
with open("diagrama_bloques.dot", "w", encoding="utf-8") as fh:
    fh.write(dot)
subprocess.run(["dot", "-Tpng", "-Gdpi=200", "diagrama_bloques.dot", "-o", "fig_bloques.png"], check=True)
print("Figuras generadas.")
