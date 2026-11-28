"""
===============================================================================
UNIVERSIDAD TECNOLÓGICA NACIONAL - FACULTAD REGIONAL BUENOS AIRES
CÁTEDRA DE TECNOLOGÍAS DE LA AUTOMATIZACIÓN / TEORÍA DE CONTROL (K-4521)
Cátedra Civale

SIMULADOR INTERACTIVO DE ESCRITORIO EN TIEMPO REAL (TKINTER + MATPLOTLIB)
Control de Lazo Cerrado para Administración de CPU Mediante DVFS
Integrantes: Garmon, Gonzalo Gabriel & Fernandez Cruz, Mateo

Características principales:
  - Escala temporal explícita: 1 paso de simulación (Δt = 1.0 s) equivale a
    1.0 segundo real de operación del servidor (modo 1x = Tiempo Real 1:1,
    con opciones 0.5x cámara lenta y 2x..20x acelerado sin alterar Δt).
  - Sintonización en caliente SIN reiniciar la simulación (ni en vivo ni en pausa).
  - Control de ejecución: Iniciar, Pausar, Avanzar paso a paso (+1 s), +60 s,
    Lote 300 s, Reiniciar, Exportar CSV/TXT y Múltiples Ventanas.
  - Comparativa simultánea en vivo (Lazo A vs. Lazo B bajo las mismas
    perturbaciones) y comparativa superpuesta de corridas guardadas (Snapshots).
===============================================================================
"""

import os
import sys
import copy
import datetime
import numpy as np
import pandas as pd

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, simpledialog
except ImportError as exc:
    sys.stderr.write(
        "ERROR: No se encontró el módulo 'tkinter' en esta instalación de Python.\n"
        " - En Windows / instalador oficial de python.org viene incluido por defecto.\n"
        " - En macOS con Homebrew ejecute: brew install python-tk\n"
        " - En Ubuntu/Debian ejecute: sudo apt-get install python3-tk\n"
        f"Detalle: {exc}\n"
    )
    sys.exit(1)

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


# =============================================================================
# CONSTANTES FÍSICAS DEL MODELO (IDÉNTICAS AL INFORME Y A simulacion.py)
# =============================================================================
DELTA_T_SEG = 1.0          # 1 paso discreto = Δt = 1.0 segundo real del proceso
FACTOR_CAPACIDAD_GHZ = 2500.0  # req/s evacuadas por cada GHz al 100% de CPU
TAU_PLANTA = 4.0           # Constante de tiempo de planta Gp(s) = K / (tau*s + 1)
A_ZOH = float(np.exp(-DELTA_T_SEG / TAU_PLANTA))  # Retenedor ZOH: e^(-1/4) ≈ 0.7788
VOLTAJE_MAX = 5.0          # Normalización eléctrica: 0 V = 0% CPU, 5 V = 100% CPU
LIMITE_TERMICO = 90.0      # Disparo de señal de hardware PROCHOT# (°C)
FACTOR_THROTTLING = 0.60   # Degradación al 60% de capacidad en contingencia térmica
TOPE_FREC_THROTTLING = 2.60  # Frecuencia máxima segura bajo Thermal Throttling (GHz)

SPEED_OPTIONS = [
    ("0.5x — Cámara lenta (1 s sim = 2.0 s reales)", 2000, 1, 0.5),
    ("1x — Tiempo Real 1:1 (1 s sim = 1.0 s real)", 1000, 1, 1.0),
    ("2x — Acelerado (1 s sim = 0.50 s reales)", 500, 1, 2.0),
    ("5x — Rápido (1 s sim = 0.20 s reales)", 200, 1, 5.0),
    ("10x — Muy rápido (1 s sim = 0.10 s reales)", 100, 1, 10.0),
    ("20x — Ultra rápido (1 s sim = 0.05 s reales)", 50, 2, 20.0),
]

WINDOW_OPTIONS = [
    ("Últimos 100 s", 100),
    ("Últimos 200 s", 200),
    ("Últimos 300 s", 300),
    ("Todo el historial", 0),
]

COMPARE_PRESETS = {
    "Banda Muerta ±5% (A) vs. Sin Banda Muerta 0% (B — Chattering)": (
        {"setpoint": 75.0, "banda": 5.0, "kp": 0.45, "ki": 0.08, "kd": 0.25},
        {"setpoint": 75.0, "banda": 0.0, "kp": 0.45, "ki": 0.08, "kd": 0.25},
    ),
    "PID Completo (A) vs. Solo Proporcional Kp (B — Error estacionario)": (
        {"setpoint": 75.0, "banda": 5.0, "kp": 0.45, "ki": 0.08, "kd": 0.25},
        {"setpoint": 75.0, "banda": 5.0, "kp": 0.45, "ki": 0.00, "kd": 0.00},
    ),
    "Setpoint 75% (A) vs. Setpoint 60% (B — Mayor reserva dinámica)": (
        {"setpoint": 75.0, "banda": 5.0, "kp": 0.45, "ki": 0.08, "kd": 0.25},
        {"setpoint": 60.0, "banda": 5.0, "kp": 0.45, "ki": 0.08, "kd": 0.25},
    ),
    "PID Nominal (A) vs. PID Agresivo (B — Respuesta subamortiguada)": (
        {"setpoint": 75.0, "banda": 5.0, "kp": 0.45, "ki": 0.08, "kd": 0.25},
        {"setpoint": 75.0, "banda": 1.0, "kp": 1.40, "ki": 0.25, "kd": 0.05},
    ),
}


def format_mmss(seconds: int) -> str:
    mins, secs = divmod(int(seconds), 60)
    return f"{mins:02d}m {secs:02d}s"


# =============================================================================
# MOTOR DE SIMULACIÓN DE UN LAZO CERRADO DVFS + PID
# =============================================================================
class ControlLoopEngine:
    """Encapsula el estado dinámico de un lazo cerrado CPU/DVFS independiente."""

    def __init__(self, frec_base: float = 2.40, setpoint_init: float = 75.0):
        self.reset(frec_base=frec_base, setpoint_init=setpoint_init)

    def reset(self, frec_base: float = 2.40, setpoint_init: float = 75.0):
        self.t = 0
        self.frec = float(frec_base)
        self.int_err = 0.0
        self.prev_err = 0.0
        self.uso_previo = float(setpoint_init)
        self.history = []
        self.param_events = []  # lista de (t, descripcion)
        self.conmutaciones = 0

    def register_param_change(self, description: str):
        if self.t <= 0:
            return
        if self.param_events and self.param_events[-1][0] == self.t:
            self.param_events[-1] = (self.t, description)
        else:
            self.param_events.append((self.t, description))

    def step(
        self,
        params: dict,
        req_total: float,
        temp: float,
        es_dos: bool = False,
    ) -> dict:
        """Avanza exactamente Δt = 1.0 segundo físico usando los parámetros vigentes."""
        t = self.t
        setpoint_cpu = float(params["setpoint"])
        margen_tol = float(params["banda"])
        kp = float(params["kp"])
        ki = float(params["ki"])
        kd = float(params["kd"])
        frec_min = float(params.get("frec_min", 1.20))
        frec_max = float(params.get("frec_max", 3.60))

        # 1. Capacidad efectiva de la planta (con protección térmica PROCHOT#)
        capacidad = self.frec * FACTOR_CAPACIDAD_GHZ
        throttling = temp >= LIMITE_TERMICO
        if throttling:
            capacidad *= FACTOR_THROTTLING

        # 2. Dinámica de la planta discretizada por Retenedor de Orden Cero (ZOH)
        uso_estatico = min(100.0, (req_total / max(capacidad, 1e-6)) * 100.0)
        uso = (A_ZOH * self.uso_previo) + ((1.0 - A_ZOH) * uso_estatico)
        volts = (uso / 100.0) * VOLTAJE_MAX

        # 3. Punto suma: error porcentual respecto del setpoint actual
        err = uso - setpoint_cpu
        en_banda = abs(err) <= margen_tol

        # 4. Controlador PID Digital con Banda Muerta y Anti-Windup
        if en_banda:
            self.int_err *= 0.98
            salida_pid = 0.0
            estado = "NORMAL (BANDA MUERTA)"
        else:
            self.int_err = float(np.clip(self.int_err + err * DELTA_T_SEG, -25.0, 25.0))
            derivada = (err - self.prev_err) / DELTA_T_SEG

            accion_p = kp * (err / 100.0)
            accion_i = ki * (self.int_err / 100.0)
            accion_d = kd * (derivada / 100.0)
            salida_pid = accion_p + accion_i + accion_d

            if err > 0:
                estado = "CRÍTICO (THROTTLING)" if throttling else "ALERTA SOBRECARGA"
            else:
                estado = "SUBUTILIZADO (AHORRO)"

        # 5. Actuador DVFS con saturación física
        lim_sup = min(frec_max, TOPE_FREC_THROTTLING) if throttling else frec_max
        nueva_frec = round(float(np.clip(self.frec + salida_pid, frec_min, lim_sup)), 2)

        conmuto = abs(nueva_frec - self.frec) > 1e-6
        if conmuto:
            self.conmutaciones += 1

        record = {
            "tiempo": t,
            "cpu_usage": uso,
            "volts": volts,
            "setpoint": setpoint_cpu,
            "banda": margen_tol,
            "frecuencia": nueva_frec,
            "peticiones": req_total,
            "temperatura": temp,
            "error": err,
            "salida_pid": salida_pid,
            "estado": estado,
            "en_banda": en_banda,
            "conmuto": conmuto,
            "throttling": throttling,
            "es_dos": es_dos,
        }

        self.history.append(record)
        self.t += 1
        self.frec = nueva_frec
        self.prev_err = err
        self.uso_previo = uso
        return record

    def summary_metrics(self) -> dict:
        if not self.history:
            return {
                "pasos": 0,
                "cpu_actual": 0.0,
                "cpu_media": 0.0,
                "cpu_pico": 0.0,
                "mae": 0.0,
                "pct_banda": 0.0,
                "conmutaciones": 0,
                "frec_actual": self.frec,
                "frec_media": self.frec,
                "pot_relativa_pct": 0.0,
            }
        cpus = np.array([r["cpu_usage"] for r in self.history])
        errs = np.array([abs(r["error"]) for r in self.history])
        bandas = np.array([1.0 if r["en_banda"] else 0.0 for r in self.history])
        frecs = np.array([r["frecuencia"] for r in self.history])
        f_mean = float(np.mean(frecs))
        # Ley cúbica aproximada P ∝ f^3 normalizada respecto a f_max = 3.60 GHz
        pot_rel = float(np.mean((frecs / 3.60) ** 3) * 100.0)
        return {
            "pasos": len(self.history),
            "cpu_actual": float(cpus[-1]),
            "cpu_media": float(np.mean(cpus)),
            "cpu_pico": float(np.max(cpus)),
            "mae": float(np.mean(errs)),
            "pct_banda": float(np.mean(bandas) * 100.0),
            "conmutaciones": int(self.conmutaciones),
            "frec_actual": float(frecs[-1]),
            "frec_media": f_mean,
            "pot_relativa_pct": pot_rel,
        }


class DisturbanceGenerator:
    """Genera perturbaciones de carga (DoS) y térmicas reproducibles por instante t."""

    def __init__(self, use_seed: bool = True, seed: int = 2026):
        self.use_seed = use_seed
        self.seed = seed
        self.rng = np.random.default_rng(seed if use_seed else None)

    def reset(self, use_seed: bool = True, seed: int = 2026):
        self.use_seed = use_seed
        self.seed = seed
        self.rng = np.random.default_rng(seed if use_seed else None)

    def sample(self, t: int, cfg: dict):
        req_base = float(self.rng.uniform(4100.0, 4800.0))
        req_extra = 0.0
        es_dos = False

        if cfg.get("dos_vivo", False):
            es_dos = True
            req_extra = max(req_extra, float(cfg.get("dos_vivo_mag", 4500.0)))

        if cfg.get("dos1_on", False):
            ini = int(cfg.get("dos1_ini", 80))
            dur = int(cfg.get("dos1_dur", 11))
            if ini <= t < ini + dur:
                es_dos = True
                req_extra = max(req_extra, float(cfg.get("dos1_mag", 4500.0)))

        if cfg.get("dos2_on", False):
            ini = int(cfg.get("dos2_ini", 200))
            dur = int(cfg.get("dos2_dur", 11))
            if ini <= t < ini + dur:
                es_dos = True
                req_extra = max(req_extra, float(cfg.get("dos2_mag", 4600.0)))

        req_total = req_base + req_extra

        temp_override = None
        es_thermal = False
        if cfg.get("th_vivo", False):
            es_thermal = True
            temp_override = float(cfg.get("th_vivo_temp", 95.0))

        if cfg.get("th_prog_on", False):
            ini = int(cfg.get("th_prog_ini", 140))
            dur = int(cfg.get("th_prog_dur", 21))
            if ini <= t < ini + dur:
                es_thermal = True
                temp_override = max(temp_override or 0.0, float(cfg.get("th_prog_temp", 95.0)))

        if es_thermal:
            temp = (temp_override or 95.0) + float(self.rng.uniform(-0.5, 1.0))
        else:
            temp = 40.0 + float(self.rng.uniform(-1.5, 1.5))

        return req_total, temp, es_dos


# =============================================================================
# WIDGET AUXILIAR: PANEL CON SCROLL VERTICAL
# =============================================================================
class ScrollableFrame(ttk.Frame):
    def __init__(self, parent, width=320, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.canvas = tk.Canvas(self, width=width, highlightthickness=0, borderwidth=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas)

        self.inner.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(self.window_id, width=e.width),
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Habilitar rueda del mouse solo cuando el cursor está sobre el panel
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _bind_mousewheel(self, _event):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

    def _unbind_mousewheel(self, _event):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _on_mousewheel(self, event):
        delta = -1 * (event.delta if abs(event.delta) < 10 else int(event.delta / 120))
        self.canvas.yview_scroll(delta, "units")


# =============================================================================
# APLICACIÓN PRINCIPAL DE ESCRITORIO (TKINTER)
# =============================================================================
class DVFSSimulatorWindow:
    """Ventana completa del simulador DVFS (puede abrirse en múltiples instancias)."""

    def __init__(self, master, window_index: int = 1, shared_snapshots: list = None):
        self.master = master
        self.window_index = window_index
        self.shared_snapshots = shared_snapshots if shared_snapshots is not None else []
        self._closing = False

        suffix = "" if window_index == 1 else f" — Ventana #{window_index}"
        self.master.title(
            f"Simulador de Control de CPU (DVFS) — UTN FRBA (K-4521 | Cátedra Civale){suffix}"
        )
        self.master.geometry("1380x860")
        self.master.minsize(1120, 700)
        self.master.protocol("WM_DELETE_WINDOW", self._on_close)

        self._setup_styles()

        # Motores independientes: Pestaña 1 (principal) y Pestaña 2 (comparativa A vs B)
        self.engine = ControlLoopEngine(frec_base=2.40, setpoint_init=75.0)
        self.dist_gen = DisturbanceGenerator(use_seed=True, seed=2026)
        self.running = False
        self.after_id = None
        self._step_counter = 0

        self.engine_a = ControlLoopEngine(frec_base=2.40, setpoint_init=75.0)
        self.engine_b = ControlLoopEngine(frec_base=2.40, setpoint_init=75.0)
        self.dist_gen_cmp = DisturbanceGenerator(use_seed=True, seed=2026)
        self.cmp_running = False
        self.cmp_after_id = None
        self._cmp_step_counter = 0

        self._build_header()

        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.tab_main = ttk.Frame(self.notebook)
        self.tab_compare_live = ttk.Frame(self.notebook)
        self.tab_snapshots = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_main, text="  Simulador en Tiempo Real (Lazo Principal)  ")
        self.notebook.add(self.tab_compare_live, text="  Comparativa en Vivo (Lazo A vs. Lazo B)  ")
        self.notebook.add(self.tab_snapshots, text="  Comparativa de Corridas Guardadas (Snapshots)  ")

        self._build_tab_main()
        self._build_tab_compare_live()
        self._build_tab_snapshots()

        self._refresh_main_view()
        self._refresh_cmp_view()
        self._refresh_snapshots_list()

    def _setup_styles(self):
        style = ttk.Style(self.master)
        for theme in ("clam", "aqua", "default"):
            if theme in style.theme_names():
                try:
                    style.theme_use(theme)
                    break
                except tk.TclError:
                    pass
        style.configure("Header.TFrame", background="#1e293b")
        style.configure("HeaderTitle.TLabel", background="#1e293b", foreground="#ffffff", font=("Helvetica", 13, "bold"))
        style.configure("HeaderSub.TLabel", background="#1e293b", foreground="#cbd5e1", font=("Helvetica", 9))
        style.configure("ClockBadge.TLabel", background="#0f172a", foreground="#38bdf8", font=("Helvetica", 9, "bold"), padding=(8, 4))
        style.configure("Section.TLabelframe.Label", font=("Helvetica", 9, "bold"))
        style.configure("KPICard.TFrame", relief="solid", borderwidth=1)
        style.configure("KPITitle.TLabel", font=("Helvetica", 8), foreground="#475569")
        style.configure("KPIVal.TLabel", font=("Helvetica", 12, "bold"), foreground="#0f172a")
        style.configure("KPISub.TLabel", font=("Helvetica", 8), foreground="#64748b")
        style.configure("Accent.TButton", font=("Helvetica", 9, "bold"))

    def _build_header(self):
        hdr = ttk.Frame(self.master, style="Header.TFrame", padding=(12, 8))
        hdr.pack(fill="x")

        left = ttk.Frame(hdr, style="Header.TFrame")
        left.pack(side="left", fill="x", expand=True)
        ttk.Label(
            left,
            text="Control de Lazo Cerrado para Administración de CPU mediante DVFS",
            style="HeaderTitle.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            left,
            text="UTN FRBA — Tecnologías de la Automatización / Teoría de Control (K-4521) | Cátedra Civale | Garmon & Fernandez Cruz",
            style="HeaderSub.TLabel",
        ).pack(anchor="w")

        right = ttk.Frame(hdr, style="Header.TFrame")
        right.pack(side="right")
        ttk.Label(
            right,
            text="Escala física: 1 paso (Δt) = 1.0 s real del servidor | τ = 4.0 s | ZOH a = 0.7788",
            style="ClockBadge.TLabel",
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            right,
            text="Nueva Ventana",
            command=self._open_new_window,
        ).pack(side="left")

    def _open_new_window(self):
        top = tk.Toplevel(self.master)
        DVFSSimulatorWindow(
            top,
            window_index=self.window_index + 1,
            shared_snapshots=self.shared_snapshots,
        )

    def _on_close(self):
        self._closing = True
        self._pause_main()
        self._pause_cmp()
        self.master.destroy()

    # =========================================================================
    # PESTAÑA 1: SIMULADOR EN TIEMPO REAL (LAZO INDIVIDUAL)
    # =========================================================================
    def _build_tab_main(self):
        # 1) Barra superior de ejecución y escala temporal
        ctrl_bar = ttk.Frame(self.tab_main, padding=(8, 6))
        ctrl_bar.pack(fill="x")

        self.btn_play = ttk.Button(ctrl_bar, text="▶ Iniciar / Reanudar", style="Accent.TButton", command=self._start_main)
        self.btn_play.pack(side="left", padx=2)
        self.btn_pause = ttk.Button(ctrl_bar, text="⏸ Pausar", command=self._pause_main)
        self.btn_pause.pack(side="left", padx=2)
        ttk.Button(ctrl_bar, text="⏭ Paso (+1 s)", command=self._step_once_main).pack(side="left", padx=2)
        ttk.Button(ctrl_bar, text="⏩ +60 s", command=lambda: self._advance_batch_main(60)).pack(side="left", padx=2)
        ttk.Button(ctrl_bar, text="⚡ Lote 300 s (t=0)", command=self._run_batch_300_main).pack(side="left", padx=2)
        ttk.Button(ctrl_bar, text="↺ Reiniciar (t=0)", command=self._reset_main).pack(side="left", padx=(6, 2))
        ttk.Separator(ctrl_bar, orient="vertical").pack(side="left", fill="y", padx=6)
        ttk.Button(ctrl_bar, text="📌 Guardar Corrida", command=self._save_main_snapshot).pack(side="left", padx=2)
        ttk.Button(ctrl_bar, text="💾 CSV", command=self._export_csv).pack(side="left", padx=2)
        ttk.Button(ctrl_bar, text="📄 TXT", command=self._export_txt).pack(side="left", padx=2)

        # Selector de velocidad (sin alterar Δt = 1.0 s)
        spd_frame = ttk.Frame(ctrl_bar)
        spd_frame.pack(side="right")
        ttk.Label(spd_frame, text="Velocidad:").pack(side="left", padx=(0, 4))
        self.var_speed = tk.StringVar(value=SPEED_OPTIONS[1][0])  # 1x Tiempo Real 1:1 por defecto
        self.cb_speed = ttk.Combobox(
            spd_frame,
            textvariable=self.var_speed,
            values=[o[0] for o in SPEED_OPTIONS],
            state="readonly",
            width=36,
        )
        self.cb_speed.pack(side="left")
        self.cb_speed.bind("<<ComboboxSelected>>", lambda _e: self._update_status_main())

        # Barra de estado y equivalencia en vivo
        status_bar = ttk.Frame(self.tab_main, padding=(8, 2))
        status_bar.pack(fill="x")
        self.lbl_status_main = ttk.Label(
            status_bar,
            text="LISTO (t = 0 s) — Cambiar parámetros aplica en caliente sin reiniciar la simulación.",
            font=("Helvetica", 9, "bold"),
            foreground="#1d4ed8",
        )
        self.lbl_status_main.pack(side="left")
        self.lbl_clock_detail = ttk.Label(
            status_bar,
            text="1 paso (Δt) = 1.0 s real | Reproducción: 1.0x (1000 ms/paso)",
            font=("Helvetica", 9),
            foreground="#475569",
        )
        self.lbl_clock_detail.pack(side="right")

        # 2) Franja de KPIs en tiempo real
        kpi_bar = ttk.Frame(self.tab_main, padding=(8, 4))
        kpi_bar.pack(fill="x")
        self.kpi_widgets = {}
        kpi_defs = [
            ("tiempo", "Tiempo Simulado (t)", "0 s (00m 00s)", "Δt = 1.0 s/ciclo"),
            ("cpu", "Uso de CPU", "75.0 %", "Error: +0.0 %"),
            ("volts", "Realimentación f(t)", "3.75 V", "Ref θi: 3.75 V"),
            ("frec", "Actuador DVFS", "2.40 GHz", "u(k): +0.000"),
            ("temp", "Temp. Silicio (DTS)", "40.0 °C", "Límite: 90.0 °C"),
            ("conm", "Conmutaciones DVFS", "0 cambios", "En banda: —"),
            ("estado", "Estado del Lazo", "LISTO", "Sin perturbación"),
        ]
        for idx, (key, title, val, sub) in enumerate(kpi_defs):
            card = ttk.Frame(kpi_bar, style="KPICard.TFrame", padding=(8, 4))
            card.grid(row=0, column=idx, sticky="nsew", padx=3)
            kpi_bar.columnconfigure(idx, weight=1)
            ttk.Label(card, text=title, style="KPITitle.TLabel").pack(anchor="w")
            lbl_v = ttk.Label(card, text=val, style="KPIVal.TLabel")
            lbl_v.pack(anchor="w")
            lbl_s = ttk.Label(card, text=sub, style="KPISub.TLabel")
            lbl_s.pack(anchor="w")
            self.kpi_widgets[key] = (lbl_v, lbl_s)

        # 3) Cuerpo principal: Panel izquierdo de parámetros + Panel derecho (Gráficos + Log)
        body = ttk.PanedWindow(self.tab_main, orient="horizontal")
        body.pack(fill="both", expand=True, padx=8, pady=(4, 6))

        # --- Sidebar izquierdo con scroll ---
        left_scroll = ScrollableFrame(body, width=325)
        body.add(left_scroll, weight=0)
        p = left_scroll.inner

        # Aviso de no-reinicio
        info_lbl = ttk.Label(
            p,
            text=(
                "Sintonización en caliente: cualquier parámetro que\n"
                "modifiques se aplica en el próximo ciclo (t + 1)\n"
                "SIN reiniciar el historial ni el reloj t."
            ),
            background="#eff6ff",
            foreground="#1e3a8a",
            padding=6,
            relief="solid",
            borderwidth=1,
            font=("Helvetica", 8),
        )
        info_lbl.pack(fill="x", padx=6, pady=(4, 6))

        # Variables Tkinter del lazo principal
        self.v_sp = tk.DoubleVar(value=75.0)
        self.v_banda = tk.DoubleVar(value=5.0)
        self.v_umbral = tk.DoubleVar(value=85.0)
        self.v_kp = tk.DoubleVar(value=0.45)
        self.v_ki = tk.DoubleVar(value=0.08)
        self.v_kd = tk.DoubleVar(value=0.25)
        self.v_fmin = tk.DoubleVar(value=1.20)
        self.v_fbase = tk.DoubleVar(value=2.40)
        self.v_fmax = tk.DoubleVar(value=3.60)

        self.v_dos_vivo = tk.BooleanVar(value=False)
        self.v_dos_vivo_mag = tk.IntVar(value=4500)
        self.v_th_vivo = tk.BooleanVar(value=False)
        self.v_th_vivo_temp = tk.DoubleVar(value=95.0)

        self.v_dos1_on = tk.BooleanVar(value=True)
        self.v_dos1_ini = tk.IntVar(value=80)
        self.v_dos1_dur = tk.IntVar(value=11)
        self.v_dos1_mag = tk.IntVar(value=4500)

        self.v_dos2_on = tk.BooleanVar(value=True)
        self.v_dos2_ini = tk.IntVar(value=200)
        self.v_dos2_dur = tk.IntVar(value=11)
        self.v_dos2_mag = tk.IntVar(value=4600)

        self.v_th_prog_on = tk.BooleanVar(value=True)
        self.v_th_prog_ini = tk.IntVar(value=140)
        self.v_th_prog_dur = tk.IntVar(value=21)
        self.v_th_prog_temp = tk.DoubleVar(value=95.0)

        self.v_ventana = tk.StringVar(value=WINDOW_OPTIONS[0][0])
        self.v_show_markers = tk.BooleanVar(value=True)
        self.v_use_seed = tk.BooleanVar(value=True)

        # Sección 1: Referencia y Umbrales
        sec1 = ttk.LabelFrame(p, text="1. Referencia (Setpoint) y Umbrales", style="Section.TLabelframe", padding=6)
        sec1.pack(fill="x", padx=6, pady=4)
        self._add_slider(sec1, "Setpoint CPU (%)", self.v_sp, 40.0, 90.0, 1.0, "{:.0f}%", on_change=lambda: self._on_main_param_edited("Setpoint"))
        self.lbl_sp_volts = ttk.Label(sec1, text="Tensión de referencia θi: 3.75 V (0–5 V)", font=("Helvetica", 8, "italic"), foreground="#1e40af")
        self.lbl_sp_volts.pack(anchor="w", pady=(0, 4))
        self._add_slider(sec1, "Banda Muerta (±%)", self.v_banda, 0.0, 10.0, 0.5, "±{:.1f}%", on_change=lambda: self._on_main_param_edited("Banda"))
        self._add_slider(sec1, "Umbral Crítico (%)", self.v_umbral, 80.0, 98.0, 1.0, "{:.0f}%", on_change=self._refresh_main_view)

        # Sección 2: Controlador PID
        sec2 = ttk.LabelFrame(p, text="2. Ganancias del Controlador PID", style="Section.TLabelframe", padding=6)
        sec2.pack(fill="x", padx=6, pady=4)
        self._add_slider(sec2, "Kp (Proporcional)", self.v_kp, 0.0, 2.0, 0.05, "{:.2f}", on_change=lambda: self._on_main_param_edited("Kp"))
        self._add_slider(sec2, "Ki (Integral)", self.v_ki, 0.0, 0.5, 0.01, "{:.2f}", on_change=lambda: self._on_main_param_edited("Ki"))
        self._add_slider(sec2, "Kd (Derivativa)", self.v_kd, 0.0, 1.0, 0.05, "{:.2f}", on_change=lambda: self._on_main_param_edited("Kd"))

        # Sección 3: Límites Físicos DVFS
        sec3 = ttk.LabelFrame(p, text="3. Límites Actuador DVFS (GHz)", style="Section.TLabelframe", padding=6)
        sec3.pack(fill="x", padx=6, pady=4)
        row_f = ttk.Frame(sec3)
        row_f.pack(fill="x")
        for idx, (lbl, var, lo, hi) in enumerate([
            ("Mín:", self.v_fmin, 0.8, 2.0),
            ("Base:", self.v_fbase, 1.5, 3.2),
            ("Máx:", self.v_fmax, 2.5, 5.0),
        ]):
            ttk.Label(row_f, text=lbl, font=("Helvetica", 8)).grid(row=0, column=idx * 2, sticky="w", padx=(2, 1))
            ttk.Spinbox(row_f, textvariable=var, from_=lo, to=hi, increment=0.1, width=5, format="%.2f").grid(
                row=0, column=idx * 2 + 1, padx=(0, 6)
            )

        # Sección 4: Perturbaciones en vivo (Manuales)
        sec4 = ttk.LabelFrame(p, text="4. Perturbaciones Manuales en Vivo", style="Section.TLabelframe", padding=6)
        sec4.pack(fill="x", padx=6, pady=4)
        ttk.Checkbutton(
            sec4,
            text="Inyectar Ataque DoS AHORA",
            variable=self.v_dos_vivo,
            command=lambda: self._on_main_param_edited("DoS manual"),
        ).pack(anchor="w")
        self._add_slider(sec4, "Carga DoS (+req/s)", self.v_dos_vivo_mag, 1000, 8000, 500, "+{:.0f}")
        ttk.Checkbutton(
            sec4,
            text="Provocar Falla Térmica AHORA",
            variable=self.v_th_vivo,
            command=lambda: self._on_main_param_edited("Falla térmica manual"),
        ).pack(anchor="w", pady=(4, 0))
        self._add_slider(sec4, "Temperatura (°C)", self.v_th_vivo_temp, 80.0, 105.0, 1.0, "{:.0f}°C")

        # Sección 5: Perturbaciones programadas
        sec5 = ttk.LabelFrame(p, text="5. Perturbaciones Programadas (seg)", style="Section.TLabelframe", padding=6)
        sec5.pack(fill="x", padx=6, pady=4)
        self._add_sched_row(sec5, "DoS 1 (+4500):", self.v_dos1_on, self.v_dos1_ini, self.v_dos1_dur)
        self._add_sched_row(sec5, "Térmica (95°C):", self.v_th_prog_on, self.v_th_prog_ini, self.v_th_prog_dur)
        self._add_sched_row(sec5, "DoS 2 (+4600):", self.v_dos2_on, self.v_dos2_ini, self.v_dos2_dur)

        # Sección 6: Visualización y Semilla
        sec6 = ttk.LabelFrame(p, text="6. Visualización y Semilla", style="Section.TLabelframe", padding=6)
        sec6.pack(fill="x", padx=6, pady=(4, 10))
        ttk.Label(sec6, text="Ventana visible del gráfico:", font=("Helvetica", 8)).pack(anchor="w")
        cb_win = ttk.Combobox(sec6, textvariable=self.v_ventana, values=[w[0] for w in WINDOW_OPTIONS], state="readonly")
        cb_win.pack(fill="x", pady=(2, 4))
        cb_win.bind("<<ComboboxSelected>>", lambda _e: self._refresh_main_view())
        ttk.Checkbutton(sec6, text="Marcar cambios de parámetros en vivo", variable=self.v_show_markers, command=self._refresh_main_view).pack(anchor="w")
        ttk.Checkbutton(sec6, text="Semilla determinística (seed = 2026)", variable=self.v_use_seed).pack(anchor="w")

        # --- Panel derecho: Gráficos + Tablero Log ---
        right_pane = ttk.PanedWindow(body, orient="vertical")
        body.add(right_pane, weight=1)

        chart_frame = ttk.Frame(right_pane)
        right_pane.add(chart_frame, weight=4)

        self.fig_main = Figure(figsize=(9.5, 6.2), dpi=100, facecolor="#ffffff")
        self.axes_main = self.fig_main.subplots(3, 1, sharex=True)
        self.ax_main_temp = self.axes_main[1].twinx()
        self.canvas_main = FigureCanvasTkAgg(self.fig_main, master=chart_frame)
        self.canvas_main.get_tk_widget().pack(fill="both", expand=True)

        toolbar_frame = ttk.Frame(chart_frame)
        toolbar_frame.pack(fill="x")
        NavigationToolbar2Tk(self.canvas_main, toolbar_frame)

        log_frame = ttk.LabelFrame(right_pane, text="Tablero de Control Segundo a Segundo (Últimos eventos)", padding=4)
        right_pane.add(log_frame, weight=1)
        self.txt_log = tk.Text(log_frame, height=6, font=("Courier", 9), wrap="none", bg="#f8fafc", fg="#0f172a")
        log_scroll = ttk.Scrollbar(log_frame, orient="vertical", command=self.txt_log.yview)
        self.txt_log.configure(yscrollcommand=log_scroll.set, state="disabled")
        self.txt_log.pack(side="left", fill="both", expand=True)
        log_scroll.pack(side="right", fill="y")

    def _add_slider(self, parent, label, var, lo, hi, step, fmt, on_change=None):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=1)
        ttk.Label(row, text=label, font=("Helvetica", 8)).pack(side="left")
        lbl_val = ttk.Label(row, text=fmt.format(var.get()), font=("Helvetica", 8, "bold"), foreground="#0f172a")
        lbl_val.pack(side="right")

        def _cb(val_str):
            raw = float(val_str)
            snapped = round(round((raw - lo) / step) * step + lo, 4)
            if isinstance(var, tk.IntVar):
                snapped = int(round(snapped))
            var.set(snapped)
            lbl_val.configure(text=fmt.format(snapped))
            if on_change:
                on_change()

        sc = ttk.Scale(parent, from_=lo, to=hi, value=var.get(), orient="horizontal", command=_cb)
        sc.pack(fill="x", pady=(0, 3))
        # Mantener referencia por si se actualiza externamente
        var._scale_widget = sc
        var._val_label = lbl_val
        var._val_fmt = fmt
        return sc

    def _sync_slider_widget(self, var, new_val):
        var.set(new_val)
        if hasattr(var, "_scale_widget"):
            var._scale_widget.set(new_val)
        if hasattr(var, "_val_label"):
            var._val_label.configure(text=var._val_fmt.format(new_val))

    def _add_sched_row(self, parent, title, v_on, v_ini, v_dur):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=2)
        ttk.Checkbutton(row, text=title, variable=v_on, width=15).pack(side="left")
        ttk.Label(row, text="t0:", font=("Helvetica", 8)).pack(side="left")
        ttk.Spinbox(row, textvariable=v_ini, from_=0, to=9999, increment=5, width=4).pack(side="left", padx=2)
        ttk.Label(row, text="dur:", font=("Helvetica", 8)).pack(side="left")
        ttk.Spinbox(row, textvariable=v_dur, from_=1, to=600, increment=5, width=4).pack(side="left", padx=2)

    def _get_main_params(self) -> dict:
        return {
            "setpoint": self.v_sp.get(),
            "banda": self.v_banda.get(),
            "umbral": self.v_umbral.get(),
            "kp": self.v_kp.get(),
            "ki": self.v_ki.get(),
            "kd": self.v_kd.get(),
            "frec_min": self.v_fmin.get(),
            "frec_base": self.v_fbase.get(),
            "frec_max": self.v_fmax.get(),
        }

    def _get_main_dist_cfg(self) -> dict:
        return {
            "dos_vivo": self.v_dos_vivo.get(),
            "dos_vivo_mag": self.v_dos_vivo_mag.get(),
            "th_vivo": self.v_th_vivo.get(),
            "th_vivo_temp": self.v_th_vivo_temp.get(),
            "dos1_on": self.v_dos1_on.get(),
            "dos1_ini": self.v_dos1_ini.get(),
            "dos1_dur": self.v_dos1_dur.get(),
            "dos1_mag": self.v_dos1_mag.get(),
            "dos2_on": self.v_dos2_on.get(),
            "dos2_ini": self.v_dos2_ini.get(),
            "dos2_dur": self.v_dos2_dur.get(),
            "dos2_mag": self.v_dos2_mag.get(),
            "th_prog_on": self.v_th_prog_on.get(),
            "th_prog_ini": self.v_th_prog_ini.get(),
            "th_prog_dur": self.v_th_prog_dur.get(),
            "th_prog_temp": self.v_th_prog_temp.get(),
        }

    def _get_speed_tuple(self, var_str: str):
        for opt in SPEED_OPTIONS:
            if opt[0] == var_str:
                return opt
        return SPEED_OPTIONS[1]

    def _get_window_size(self, var_str: str) -> int:
        for label, size in WINDOW_OPTIONS:
            if label == var_str:
                return size
        return 100

    def _on_main_param_edited(self, what: str):
        sp_v = (self.v_sp.get() / 100.0) * VOLTAJE_MAX
        self.lbl_sp_volts.configure(text=f"Tensión de referencia θi: {sp_v:.2f} V (0–5 V)")
        if self.engine.t > 0:
            desc = (
                f"{what} (SP={self.v_sp.get():.0f}%, ±{self.v_banda.get():.1f}%, "
                f"PID={self.v_kp.get():.2f}/{self.v_ki.get():.2f}/{self.v_kd.get():.2f})"
            )
            self.engine.register_param_change(desc)
            self._append_log_line(f"--- [CAMBIO EN VIVO en t={self.engine.t:04d}s] {desc} (sin reinicio) ---")
            if not self.running:
                self._refresh_main_view()

    def _start_main(self):
        if self.running:
            return
        self.running = True
        self._update_status_main()
        self._tick_main()

    def _pause_main(self):
        self.running = False
        if self.after_id is not None:
            try:
                self.master.after_cancel(self.after_id)
            except tk.TclError:
                pass
            self.after_id = None
        self._update_status_main()

    def _reset_main(self):
        self._pause_main()
        self.engine.reset(frec_base=self.v_fbase.get(), setpoint_init=self.v_sp.get())
        self.dist_gen.reset(use_seed=self.v_use_seed.get(), seed=2026)
        self._step_counter = 0
        self.txt_log.configure(state="normal")
        self.txt_log.delete("1.0", "end")
        self.txt_log.configure(state="disabled")
        self._update_status_main()
        self._refresh_main_view()

    def _execute_one_step_main(self):
        params = self._get_main_params()
        cfg = self._get_main_dist_cfg()
        req, temp, es_dos = self.dist_gen.sample(self.engine.t, cfg)
        rec = self.engine.step(params, req, temp, es_dos=es_dos)
        self._append_log_line(
            f"[t={rec['tiempo']:04d}s] CPU: {rec['cpu_usage']:5.1f}% ({rec['volts']:4.2f}V) | "
            f"Err: {rec['error']:+5.1f}% | Req: {int(rec['peticiones']):5d}/s | "
            f"Temp: {rec['temperatura']:4.1f}°C | DVFS: {rec['frecuencia']:4.2f} GHz | "
            f"u: {rec['salida_pid']:+6.3f} | [{rec['estado']}]"
        )
        return rec

    def _step_once_main(self):
        self._pause_main()
        self._execute_one_step_main()
        self._update_status_main()
        self._refresh_main_view()

    def _advance_batch_main(self, n_steps: int):
        was_running = self.running
        self._pause_main()
        for _ in range(n_steps):
            self._execute_one_step_main()
        self._update_status_main()
        self._refresh_main_view()
        if was_running:
            self._start_main()

    def _run_batch_300_main(self):
        self._reset_main()
        for _ in range(300):
            self._execute_one_step_main()
        self._update_status_main()
        self._refresh_main_view()

    def _tick_main(self):
        if not self.running or self._closing:
            return
        self._execute_one_step_main()
        self._step_counter += 1
        _, interval_ms, redraw_every, _ = self._get_speed_tuple(self.var_speed.get())
        self._update_kpis_main()
        if self._step_counter % redraw_every == 0:
            self._redraw_plot_main()
        self._update_status_main()
        self.after_id = self.master.after(interval_ms, self._tick_main)

    def _update_status_main(self):
        _, interval_ms, _, mult = self._get_speed_tuple(self.var_speed.get())
        self.lbl_clock_detail.configure(
            text=f"Base física: 1 paso (Δt) = 1.0 s real | Reproducción: {mult:g}x ({interval_ms} ms/paso)"
        )
        t_now = self.engine.t
        if self.running:
            self.lbl_status_main.configure(
                text=f"EN VIVO — t = {t_now} s ({format_mmss(t_now)} simulados) | Cambios de parámetros aplican sin reiniciar",
                foreground="#15803d",
            )
        elif t_now > 0:
            self.lbl_status_main.configure(
                text=f"PAUSADO en t = {t_now} s ({format_mmss(t_now)}) — Podés modificar parámetros y reanudar o avanzar +1 s",
                foreground="#b45309",
            )
        else:
            self.lbl_status_main.configure(
                text="LISTO (t = 0 s) — Presioná 'Iniciar / Reanudar' para tiempo real o 'Lote 300 s'.",
                foreground="#1d4ed8",
            )

    def _append_log_line(self, line: str):
        self.txt_log.configure(state="normal")
        self.txt_log.insert("end", line + "\n")
        # Mantener como máximo 600 líneas en el widget para que sea siempre veloz
        num_lines = int(self.txt_log.index("end-1c").split(".")[0])
        if num_lines > 600:
            self.txt_log.delete("1.0", f"{num_lines - 500}.0")
        self.txt_log.see("end")
        self.txt_log.configure(state="disabled")

    def _update_kpis_main(self):
        params = self._get_main_params()
        sp_volts = (params["setpoint"] / 100.0) * VOLTAJE_MAX
        if not self.engine.history:
            self.kpi_widgets["tiempo"][0].configure(text="0 s (00m 00s)")
            self.kpi_widgets["tiempo"][1].configure(text="Δt = 1.0 s/ciclo")
            self.kpi_widgets["cpu"][0].configure(text=f"{params['setpoint']:.1f} %")
            self.kpi_widgets["cpu"][1].configure(text="Error: +0.0 %")
            self.kpi_widgets["volts"][0].configure(text=f"{sp_volts:.2f} V")
            self.kpi_widgets["volts"][1].configure(text=f"Ref θi: {sp_volts:.2f} V")
            self.kpi_widgets["frec"][0].configure(text=f"{self.engine.frec:.2f} GHz")
            self.kpi_widgets["frec"][1].configure(text="u(k): +0.000")
            self.kpi_widgets["temp"][0].configure(text="40.0 °C", foreground="#0f172a")
            self.kpi_widgets["temp"][1].configure(text="Límite: 90.0 °C")
            self.kpi_widgets["conm"][0].configure(text="0 cambios")
            self.kpi_widgets["conm"][1].configure(text="En banda: —")
            self.kpi_widgets["estado"][0].configure(text="LISTO", foreground="#1d4ed8")
            self.kpi_widgets["estado"][1].configure(text="Esperando inicio")
            return

        rec = self.engine.history[-1]
        m = self.engine.summary_metrics()
        self.kpi_widgets["tiempo"][0].configure(text=f"{rec['tiempo']} s ({format_mmss(rec['tiempo'])})")
        self.kpi_widgets["tiempo"][1].configure(text=f"Total: {m['pasos']} ciclos de 1.0 s")
        self.kpi_widgets["cpu"][0].configure(
            text=f"{rec['cpu_usage']:.1f} %",
            foreground="#dc2626" if rec["cpu_usage"] >= params["umbral"] else "#0f172a",
        )
        self.kpi_widgets["cpu"][1].configure(text=f"Error: {rec['error']:+.1f} % (SP {params['setpoint']:.0f}%)")
        self.kpi_widgets["volts"][0].configure(text=f"{rec['volts']:.2f} V")
        self.kpi_widgets["volts"][1].configure(text=f"Ref θi: {sp_volts:.2f} V")
        self.kpi_widgets["frec"][0].configure(text=f"{rec['frecuencia']:.2f} GHz")
        self.kpi_widgets["frec"][1].configure(text=f"u(k): {rec['salida_pid']:+.3f}")
        self.kpi_widgets["temp"][0].configure(
            text=f"{rec['temperatura']:.1f} °C",
            foreground="#dc2626" if rec["throttling"] else "#0f172a",
        )
        self.kpi_widgets["temp"][1].configure(text="PROCHOT# ACTIVO" if rec["throttling"] else "Normal (< 90°C)")
        self.kpi_widgets["conm"][0].configure(text=f"{m['conmutaciones']} cambios")
        self.kpi_widgets["conm"][1].configure(text=f"En banda: {m['pct_banda']:.1f}%")

        st_color = "#15803d" if rec["en_banda"] else ("#dc2626" if rec["error"] > 0 else "#0369a1")
        self.kpi_widgets["estado"][0].configure(text=rec["estado"].split(" ")[0], foreground=st_color)
        pert = []
        if rec["es_dos"]:
            pert.append("DoS")
        if rec["throttling"]:
            pert.append("Throttling")
        self.kpi_widgets["estado"][1].configure(text=(" + ".join(pert)) if pert else "Régimen normal")

    def _refresh_main_view(self):
        self._update_kpis_main()
        self._redraw_plot_main()

    def _redraw_plot_main(self):
        params = self._get_main_params()
        ax1, ax2, ax3 = self.axes_main
        ax2_t = self.ax_main_temp
        for ax in (ax1, ax2, ax2_t, ax3):
            ax.clear()

        win = self._get_window_size(self.v_ventana.get())
        data = self.engine.history[-win:] if (win > 0 and len(self.engine.history) > win) else self.engine.history

        if not data:
            ax1.text(0.5, 0.5, "Presioná 'Iniciar / Reanudar' o 'Lote 300 s' para comenzar",
                     ha="center", va="center", transform=ax1.transAxes, fontsize=11, color="#475569")
            ax1.set_title("Variable Controlada: Porcentaje de Uso de CPU (%)", fontweight="bold", fontsize=10)
            ax2.set_title("Perturbaciones: Demanda Externa (req/s) y Temperatura (°C)", fontweight="bold", fontsize=10)
            ax3.set_title("Actuación DVFS: Frecuencia de Reloj (GHz)", fontweight="bold", fontsize=10)
            ax3.set_xlabel("Tiempo simulado t [segundos reales, Δt = 1.0 s/ciclo]")
            self.fig_main.tight_layout()
            self.canvas_main.draw_idle()
            return

        ts = [r["tiempo"] for r in data]
        cpus = [r["cpu_usage"] for r in data]
        sps = [r["setpoint"] for r in data]
        b_sup = [r["setpoint"] + r["banda"] for r in data]
        b_inf = [r["setpoint"] - r["banda"] for r in data]
        reqs = [r["peticiones"] for r in data]
        temps = [r["temperatura"] for r in data]
        frecs = [r["frecuencia"] for r in data]

        # Gráfico 1: % CPU + Setpoint histórico + Banda Muerta dinámica
        ax1.fill_between(ts, b_inf, b_sup, color="#fef3c7", alpha=0.65, label="Banda muerta (±tol)")
        ax1.plot(ts, cpus, color="#1d4ed8", linewidth=1.8, label="% CPU medido (ZOH)")
        ax1.step(ts, sps, where="post", color="#dc2626", linestyle="--", linewidth=1.5, label=f"Setpoint ({params['setpoint']:.0f}%)")
        ax1.axhline(y=params["umbral"], color="#991b1b", linestyle="-.", linewidth=1.0, alpha=0.8, label=f"Umbral crítico ({params['umbral']:.0f}%)")
        ax1.set_ylabel("% CPU", fontsize=9)
        ax1.set_ylim(20, 105)
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.set_title(
            f"Variable Controlada: % Uso de CPU | t = {ts[0]}–{ts[-1]} s ({len(ts)} s mostrados, Δt = 1.0 s real)",
            fontweight="bold",
            fontsize=10,
        )

        # Marcas verticales de cambios de parámetros en vivo
        if self.v_show_markers.get() and self.engine.param_events:
            t_min_vis, t_max_vis = ts[0], ts[-1]
            for ev_t, _ev_desc in self.engine.param_events:
                if t_min_vis <= ev_t <= t_max_vis:
                    for ax_m in (ax1, ax3):
                        ax_m.axvline(x=ev_t, color="#0f766e", linestyle=":", linewidth=1.2, alpha=0.85)
                    ax1.text(ev_t, 24, f"Δp@{ev_t}s", fontsize=7, color="#0f766e", rotation=90, va="bottom")

        ax1.legend(loc="upper right", fontsize=8, framealpha=0.9)

        # Gráfico 2: Perturbaciones (Peticiones + Temperatura)
        l1 = ax2.plot(ts, reqs, color="#7c3aed", linewidth=1.4, label="Peticiones (req/s)")
        ax2.set_ylabel("Req / s", color="#7c3aed", fontsize=9)
        ax2.tick_params(axis="y", labelcolor="#7c3aed")
        ax2.grid(True, linestyle="--", alpha=0.35)

        l2 = ax2_t.plot(ts, temps, color="#e11d48", linewidth=1.4, alpha=0.9, label="Temperatura (°C)")
        l3 = ax2_t.axhline(y=LIMITE_TERMICO, color="#881337", linestyle="--", linewidth=1.1, label="PROCHOT# (90°C)")
        ax2_t.set_ylabel("Temp (°C)", color="#e11d48", fontsize=9)
        ax2_t.tick_params(axis="y", labelcolor="#e11d48")
        ax2_t.set_ylim(30, 110)

        lines = l1 + l2 + [l3]
        ax2.legend(lines, [l.get_label() for l in lines], loc="upper left", fontsize=8, framealpha=0.9)
        ax2.set_title("Perturbaciones: Carga Externa (DoS) e Interna (Thermal Throttling)", fontweight="bold", fontsize=10)

        # Gráfico 3: Actuador DVFS
        ax3.step(ts, frecs, where="post", color="#15803d", linewidth=1.9, label="Frecuencia CPU (DVFS)")
        ax3.axhline(y=params["frec_max"], color="#16a34a", linestyle=":", linewidth=1.1, label=f"Máx Turbo ({params['frec_max']:.2f} GHz)")
        ax3.axhline(y=TOPE_FREC_THROTTLING, color="#d97706", linestyle="--", linewidth=1.0, alpha=0.75, label="Tope Throttling (2.60 GHz)")
        ax3.axhline(y=params["frec_min"], color="#64748b", linestyle=":", linewidth=1.1, label=f"Mín ({params['frec_min']:.2f} GHz)")
        ax3.set_ylabel("Frecuencia (GHz)", fontsize=9)
        ax3.set_xlabel("Tiempo simulado t [segundos reales — 1 paso (Δt) = 1.0 s]", fontsize=9)
        ax3.set_ylim(max(0.5, params["frec_min"] - 0.3), params["frec_max"] + 0.45)
        ax3.grid(True, linestyle="--", alpha=0.4)
        ax3.legend(loc="upper right", fontsize=8, framealpha=0.9)
        ax3.set_title("Señal de Actuación: Escalado Dinámico de Frecuencia (DVFS)", fontweight="bold", fontsize=10)

        self.fig_main.tight_layout()
        self.canvas_main.draw_idle()

    def _save_main_snapshot(self):
        if not self.engine.history:
            messagebox.showinfo("Sin datos", "Ejecutá al menos unos segundos antes de guardar una corrida.")
            return
        p = self._get_main_params()
        default_name = (
            f"Corrida #{len(self.shared_snapshots) + 1} "
            f"(SP={p['setpoint']:.0f}%, ±{p['banda']:.1f}%, PID={p['kp']:.2f}/{p['ki']:.2f}/{p['kd']:.2f})"
        )
        name = simpledialog.askstring("Guardar Corrida para Comparar", "Nombre de esta corrida:", initialvalue=default_name, parent=self.master)
        if not name:
            return
        self.shared_snapshots.append({
            "name": name.strip(),
            "params": copy.deepcopy(p),
            "history": copy.deepcopy(self.engine.history),
            "metrics": self.engine.summary_metrics(),
            "created": datetime.datetime.now().strftime("%H:%M:%S"),
        })
        self._refresh_snapshots_list()
        messagebox.showinfo("Corrida guardada", f"Se guardó '{name}'. Podés compararla en la pestaña 'Comparativa de Corridas Guardadas'.")

    def _default_sim_dir(self) -> str:
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sim_dir = os.path.join(raiz, "simulacion")
        os.makedirs(sim_dir, exist_ok=True)
        return sim_dir

    def _export_csv(self):
        if not self.engine.history:
            messagebox.showinfo("Sin datos", "No hay datos simulados para exportar.")
            return
        path = filedialog.asksaveasfilename(
            parent=self.master,
            title="Guardar historial en CSV",
            initialdir=self._default_sim_dir(),
            initialfile=f"simulacion_cpu_t{self.engine.t}.csv",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
        )
        if path:
            pd.DataFrame(self.engine.history).to_csv(path, index=False)
            messagebox.showinfo("Exportación exitosa", f"Archivo CSV guardado en:\n{path}")

    def _export_txt(self):
        if not self.engine.history:
            messagebox.showinfo("Sin datos", "No hay datos simulados para exportar.")
            return
        path = filedialog.asksaveasfilename(
            parent=self.master,
            title="Guardar Tablero de Control en TXT",
            initialdir=self._default_sim_dir(),
            initialfile=f"tablero_control_t{self.engine.t}.txt",
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt")],
        )
        if path:
            lines = [
                f"[Seg {r['tiempo']:04d}] | CPU: {r['cpu_usage']:5.1f}% ({r['volts']:4.2f}V) | "
                f"Error: {r['error']:+5.1f}% | Req: {int(r['peticiones']):5d} req/s | "
                f"Temp: {r['temperatura']:4.1f}°C | DVFS: {r['frecuencia']:4.2f} GHz | "
                f"u(t): {r['salida_pid']:+5.3f} | [{r['estado']}]"
                for r in self.engine.history
            ]
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            messagebox.showinfo("Exportación exitosa", f"Tablero TXT guardado en:\n{path}")

    # =========================================================================
    # PESTAÑA 2: COMPARATIVA EN VIVO (2 SIMULACIONES SIMULTÁNEAS A vs. B)
    # =========================================================================
    def _build_tab_compare_live(self):
        top = ttk.Frame(self.tab_compare_live, padding=(8, 6))
        top.pack(fill="x")

        ttk.Button(top, text="▶ Iniciar / Reanudar", style="Accent.TButton", command=self._start_cmp).pack(side="left", padx=2)
        ttk.Button(top, text="⏸ Pausar", command=self._pause_cmp).pack(side="left", padx=2)
        ttk.Button(top, text="⏭ Paso (+1 s)", command=self._step_once_cmp).pack(side="left", padx=2)
        ttk.Button(top, text="⏩ +60 s", command=lambda: self._advance_batch_cmp(60)).pack(side="left", padx=2)
        ttk.Button(top, text="⚡ Lote 300 s (t=0)", command=self._run_batch_300_cmp).pack(side="left", padx=2)
        ttk.Button(top, text="↺ Reiniciar (t=0)", command=self._reset_cmp).pack(side="left", padx=(6, 2))
        ttk.Button(top, text="📌 Guardar A y B", command=self._save_cmp_snapshots).pack(side="left", padx=4)

        spd_f = ttk.Frame(top)
        spd_f.pack(side="right")
        ttk.Label(spd_f, text="Velocidad:").pack(side="left", padx=(0, 4))
        self.var_cmp_speed = tk.StringVar(value=SPEED_OPTIONS[3][0])  # 5x por defecto para ver comparativa ágil (cambiable a 1x!)
        ttk.Combobox(
            spd_f,
            textvariable=self.var_cmp_speed,
            values=[o[0] for o in SPEED_OPTIONS],
            state="readonly",
            width=36,
        ).pack(side="left")

        # Barra de presets + estado
        preset_bar = ttk.Frame(self.tab_compare_live, padding=(8, 2))
        preset_bar.pack(fill="x")
        ttk.Label(preset_bar, text="Escenario rápido:", font=("Helvetica", 8, "bold")).pack(side="left")
        self.var_preset = tk.StringVar(value=list(COMPARE_PRESETS.keys())[0])
        ttk.Combobox(
            preset_bar,
            textvariable=self.var_preset,
            values=list(COMPARE_PRESETS.keys()),
            state="readonly",
            width=56,
        ).pack(side="left", padx=6)
        ttk.Button(preset_bar, text="Aplicar a A y B (sin reiniciar)", command=self._apply_cmp_preset).pack(side="left")
        self.lbl_cmp_status = ttk.Label(preset_bar, text="LISTO (t = 0 s | Δt = 1.0 s real)", font=("Helvetica", 9, "bold"), foreground="#1d4ed8")
        self.lbl_cmp_status.pack(side="right")

        # Cuerpo principal comparativa
        body = ttk.PanedWindow(self.tab_compare_live, orient="horizontal")
        body.pack(fill="both", expand=True, padx=8, pady=(4, 6))

        left_scroll = ScrollableFrame(body, width=345)
        body.add(left_scroll, weight=0)
        p = left_scroll.inner

        # Variables de perturbaciones compartidas
        self.vc_dos_vivo = tk.BooleanVar(value=False)
        self.vc_th_vivo = tk.BooleanVar(value=False)
        self.vc_dos1_on = tk.BooleanVar(value=True)
        self.vc_th_prog_on = tk.BooleanVar(value=True)
        self.vc_dos2_on = tk.BooleanVar(value=True)
        self.vc_ventana = tk.StringVar(value=WINDOW_OPTIONS[2][0])  # Últimos 300 s

        sec_p = ttk.LabelFrame(p, text="Perturbaciones Compartidas (iguales para A y B)", style="Section.TLabelframe", padding=6)
        sec_p.pack(fill="x", padx=6, pady=4)
        ttk.Checkbutton(sec_p, text="Inyectar DoS AHORA (+4500 req/s)", variable=self.vc_dos_vivo).pack(anchor="w")
        ttk.Checkbutton(sec_p, text="Provocar Falla Térmica AHORA (95°C)", variable=self.vc_th_vivo).pack(anchor="w")
        ttk.Separator(sec_p, orient="horizontal").pack(fill="x", pady=4)
        ttk.Checkbutton(sec_p, text="DoS 1 programado (t = 80–90 s)", variable=self.vc_dos1_on).pack(anchor="w")
        ttk.Checkbutton(sec_p, text="Falla Térmica programada (t = 140–160 s)", variable=self.vc_th_prog_on).pack(anchor="w")
        ttk.Checkbutton(sec_p, text="DoS 2 programado (t = 200–210 s)", variable=self.vc_dos2_on).pack(anchor="w")
        row_w = ttk.Frame(sec_p)
        row_w.pack(fill="x", pady=(4, 0))
        ttk.Label(row_w, text="Ventana:", font=("Helvetica", 8)).pack(side="left")
        cb_cw = ttk.Combobox(row_w, textvariable=self.vc_ventana, values=[w[0] for w in WINDOW_OPTIONS], state="readonly", width=18)
        cb_cw.pack(side="right")
        cb_cw.bind("<<ComboboxSelected>>", lambda _e: self._refresh_cmp_view())

        # Variables Lazo A (Azul)
        self.va_sp = tk.DoubleVar(value=75.0)
        self.va_banda = tk.DoubleVar(value=5.0)
        self.va_kp = tk.DoubleVar(value=0.45)
        self.va_ki = tk.DoubleVar(value=0.08)
        self.va_kd = tk.DoubleVar(value=0.25)

        sec_a = ttk.LabelFrame(p, text="Lazo A (Azul) — Parámetros en Vivo", style="Section.TLabelframe", padding=6)
        sec_a.pack(fill="x", padx=6, pady=4)
        self._add_slider(sec_a, "Setpoint A (%)", self.va_sp, 40.0, 90.0, 1.0, "{:.0f}%")
        self._add_slider(sec_a, "Banda Muerta A (±%)", self.va_banda, 0.0, 10.0, 0.5, "±{:.1f}%")
        self._add_slider(sec_a, "Kp A", self.va_kp, 0.0, 2.0, 0.05, "{:.2f}")
        self._add_slider(sec_a, "Ki A", self.va_ki, 0.0, 0.5, 0.01, "{:.2f}")
        self._add_slider(sec_a, "Kd A", self.va_kd, 0.0, 1.0, 0.05, "{:.2f}")

        # Variables Lazo B (Naranja) — Por defecto: Sin Banda Muerta (0%) para ver Chattering!
        self.vb_sp = tk.DoubleVar(value=75.0)
        self.vb_banda = tk.DoubleVar(value=0.0)
        self.vb_kp = tk.DoubleVar(value=0.45)
        self.vb_ki = tk.DoubleVar(value=0.08)
        self.vb_kd = tk.DoubleVar(value=0.25)

        sec_b = ttk.LabelFrame(p, text="Lazo B (Naranja) — Parámetros en Vivo", style="Section.TLabelframe", padding=6)
        sec_b.pack(fill="x", padx=6, pady=(4, 10))
        self._add_slider(sec_b, "Setpoint B (%)", self.vb_sp, 40.0, 90.0, 1.0, "{:.0f}%")
        self._add_slider(sec_b, "Banda Muerta B (±%)", self.vb_banda, 0.0, 10.0, 0.5, "±{:.1f}%")
        self._add_slider(sec_b, "Kp B", self.vb_kp, 0.0, 2.0, 0.05, "{:.2f}")
        self._add_slider(sec_b, "Ki B", self.vb_ki, 0.0, 0.5, 0.01, "{:.2f}")
        self._add_slider(sec_b, "Kd B", self.vb_kd, 0.0, 1.0, 0.05, "{:.2f}")

        # Panel derecho: Tabla comparativa + Gráficos superpuestos
        right = ttk.Frame(body)
        body.add(right, weight=1)

        tbl_frame = ttk.LabelFrame(right, text="Métricas Comparativas en Tiempo Real (Lazo A vs. Lazo B)", padding=4)
        tbl_frame.pack(fill="x", pady=(0, 4))
        cols = ("lazo", "cpu_act", "cpu_med", "cpu_pico", "mae", "en_banda", "conmutaciones", "frec_med", "pot_rel")
        self.tree_cmp = ttk.Treeview(tbl_frame, columns=cols, show="headings", height=2)
        headers = [
            ("lazo", "Simulación", 140),
            ("cpu_act", "CPU Actual", 85),
            ("cpu_med", "CPU Media", 85),
            ("cpu_pico", "Pico CPU", 80),
            ("mae", "Error |e| medio", 100),
            ("en_banda", "% En Banda", 90),
            ("conmutaciones", "Conmut. DVFS", 105),
            ("frec_med", "Frec. Media", 90),
            ("pot_rel", "Pot. Rel. (f³)", 95),
        ]
        for cid, text, w in headers:
            self.tree_cmp.heading(cid, text=text)
            self.tree_cmp.column(cid, width=w, anchor="center")
        self.tree_cmp.pack(fill="x")

        plot_frame = ttk.Frame(right)
        plot_frame.pack(fill="both", expand=True)
        self.fig_cmp = Figure(figsize=(9.5, 6.0), dpi=100, facecolor="#ffffff")
        self.axes_cmp = self.fig_cmp.subplots(3, 1, sharex=True)
        self.ax_cmp_temp = self.axes_cmp[2].twinx()
        self.canvas_cmp = FigureCanvasTkAgg(self.fig_cmp, master=plot_frame)
        self.canvas_cmp.get_tk_widget().pack(fill="both", expand=True)

        tb_f = ttk.Frame(plot_frame)
        tb_f.pack(fill="x")
        NavigationToolbar2Tk(self.canvas_cmp, tb_f)

    def _apply_cmp_preset(self):
        preset_a, preset_b = COMPARE_PRESETS[self.var_preset.get()]
        self._sync_slider_widget(self.va_sp, preset_a["setpoint"])
        self._sync_slider_widget(self.va_banda, preset_a["banda"])
        self._sync_slider_widget(self.va_kp, preset_a["kp"])
        self._sync_slider_widget(self.va_ki, preset_a["ki"])
        self._sync_slider_widget(self.va_kd, preset_a["kd"])

        self._sync_slider_widget(self.vb_sp, preset_b["setpoint"])
        self._sync_slider_widget(self.vb_banda, preset_b["banda"])
        self._sync_slider_widget(self.vb_kp, preset_b["kp"])
        self._sync_slider_widget(self.vb_ki, preset_b["ki"])
        self._sync_slider_widget(self.vb_kd, preset_b["kd"])
        self._refresh_cmp_view()

    def _get_cmp_params(self):
        pa = {
            "setpoint": self.va_sp.get(),
            "banda": self.va_banda.get(),
            "kp": self.va_kp.get(),
            "ki": self.va_ki.get(),
            "kd": self.va_kd.get(),
            "frec_min": 1.20,
            "frec_max": 3.60,
        }
        pb = {
            "setpoint": self.vb_sp.get(),
            "banda": self.vb_banda.get(),
            "kp": self.vb_kp.get(),
            "ki": self.vb_ki.get(),
            "kd": self.vb_kd.get(),
            "frec_min": 1.20,
            "frec_max": 3.60,
        }
        return pa, pb

    def _get_cmp_dist_cfg(self):
        return {
            "dos_vivo": self.vc_dos_vivo.get(),
            "dos_vivo_mag": 4500.0,
            "th_vivo": self.vc_th_vivo.get(),
            "th_vivo_temp": 95.0,
            "dos1_on": self.vc_dos1_on.get(),
            "dos1_ini": 80,
            "dos1_dur": 11,
            "dos1_mag": 4500.0,
            "dos2_on": self.vc_dos2_on.get(),
            "dos2_ini": 200,
            "dos2_dur": 11,
            "dos2_mag": 4600.0,
            "th_prog_on": self.vc_th_prog_on.get(),
            "th_prog_ini": 140,
            "th_prog_dur": 21,
            "th_prog_temp": 95.0,
        }

    def _execute_one_step_cmp(self):
        pa, pb = self._get_cmp_params()
        cfg = self._get_cmp_dist_cfg()
        req, temp, es_dos = self.dist_gen_cmp.sample(self.engine_a.t, cfg)
        self.engine_a.step(pa, req, temp, es_dos=es_dos)
        self.engine_b.step(pb, req, temp, es_dos=es_dos)

    def _start_cmp(self):
        if self.cmp_running:
            return
        self.cmp_running = True
        self._tick_cmp()

    def _pause_cmp(self):
        self.cmp_running = False
        if self.cmp_after_id is not None:
            try:
                self.master.after_cancel(self.cmp_after_id)
            except tk.TclError:
                pass
            self.cmp_after_id = None
        self._update_cmp_status()

    def _reset_cmp(self):
        self._pause_cmp()
        self.engine_a.reset(frec_base=2.40, setpoint_init=self.va_sp.get())
        self.engine_b.reset(frec_base=2.40, setpoint_init=self.vb_sp.get())
        self.dist_gen_cmp.reset(use_seed=True, seed=2026)
        self._cmp_step_counter = 0
        self._refresh_cmp_view()

    def _step_once_cmp(self):
        self._pause_cmp()
        self._execute_one_step_cmp()
        self._refresh_cmp_view()

    def _advance_batch_cmp(self, n_steps: int):
        was_running = self.cmp_running
        self._pause_cmp()
        for _ in range(n_steps):
            self._execute_one_step_cmp()
        self._refresh_cmp_view()
        if was_running:
            self._start_cmp()

    def _run_batch_300_cmp(self):
        self._reset_cmp()
        for _ in range(300):
            self._execute_one_step_cmp()
        self._refresh_cmp_view()

    def _tick_cmp(self):
        if not self.cmp_running or self._closing:
            return
        self._execute_one_step_cmp()
        self._cmp_step_counter += 1
        _, interval_ms, redraw_every, _ = self._get_speed_tuple(self.var_cmp_speed.get())
        self._update_cmp_status()
        self._update_cmp_table()
        if self._cmp_step_counter % redraw_every == 0:
            self._redraw_plot_cmp()
        self.cmp_after_id = self.master.after(interval_ms, self._tick_cmp)

    def _update_cmp_status(self):
        t_now = self.engine_a.t
        _, _, _, mult = self._get_speed_tuple(self.var_cmp_speed.get())
        if self.cmp_running:
            self.lbl_cmp_status.configure(
                text=f"EN VIVO ({mult:g}x) — t = {t_now} s ({format_mmss(t_now)}) | A y B sincronizados",
                foreground="#15803d",
            )
        elif t_now > 0:
            self.lbl_cmp_status.configure(
                text=f"PAUSADO en t = {t_now} s ({format_mmss(t_now)})",
                foreground="#b45309",
            )
        else:
            self.lbl_cmp_status.configure(text="LISTO (t = 0 s | Δt = 1.0 s real)", foreground="#1d4ed8")

    def _update_cmp_table(self):
        for item in self.tree_cmp.get_children():
            self.tree_cmp.delete(item)
        for label, eng in [("Lazo A (Azul)", self.engine_a), ("Lazo B (Naranja)", self.engine_b)]:
            m = eng.summary_metrics()
            self.tree_cmp.insert(
                "",
                "end",
                values=(
                    label,
                    f"{m['cpu_actual']:.1f} %",
                    f"{m['cpu_media']:.1f} %",
                    f"{m['cpu_pico']:.1f} %",
                    f"{m['mae']:.2f} %",
                    f"{m['pct_banda']:.1f} %",
                    f"{m['conmutaciones']}",
                    f"{m['frec_media']:.2f} GHz",
                    f"{m['pot_relativa_pct']:.1f} %",
                ),
            )

    def _refresh_cmp_view(self):
        self._update_cmp_status()
        self._update_cmp_table()
        self._redraw_plot_cmp()

    def _redraw_plot_cmp(self):
        ax1, ax2, ax3 = self.axes_cmp
        ax3_t = self.ax_cmp_temp
        for ax in (ax1, ax2, ax3, ax3_t):
            ax.clear()

        win = self._get_window_size(self.vc_ventana.get())
        da = self.engine_a.history[-win:] if (win > 0 and len(self.engine_a.history) > win) else self.engine_a.history
        db = self.engine_b.history[-win:] if (win > 0 and len(self.engine_b.history) > win) else self.engine_b.history

        if not da:
            ax1.text(0.5, 0.5, "Presioná 'Iniciar / Reanudar' o 'Lote 300 s' para comparar Lazo A vs. Lazo B en simultáneo",
                     ha="center", va="center", transform=ax1.transAxes, fontsize=10, color="#475569")
            ax1.set_title("Comparativa % Uso de CPU (Lazo A vs. Lazo B)", fontweight="bold", fontsize=10)
            ax2.set_title("Comparativa Actuación DVFS (GHz) — Efecto de Banda Muerta / Chattering", fontweight="bold", fontsize=10)
            ax3.set_title("Perturbaciones Compartidas (Demanda Externa y Temperatura)", fontweight="bold", fontsize=10)
            ax3.set_xlabel("Tiempo simulado t [segundos reales, Δt = 1.0 s/ciclo]")
            self.fig_cmp.tight_layout()
            self.canvas_cmp.draw_idle()
            return

        ts = [r["tiempo"] for r in da]
        ax1.plot(ts, [r["cpu_usage"] for r in da], color="#1d4ed8", linewidth=1.8, label=f"CPU Lazo A (SP={self.va_sp.get():.0f}%, ±{self.va_banda.get():.1f}%)")
        ax1.plot(ts, [r["cpu_usage"] for r in db], color="#ea580c", linewidth=1.6, linestyle="-", alpha=0.9, label=f"CPU Lazo B (SP={self.vb_sp.get():.0f}%, ±{self.vb_banda.get():.1f}%)")
        ax1.step(ts, [r["setpoint"] for r in da], where="post", color="#1d4ed8", linestyle="--", linewidth=1.0, alpha=0.6)
        if abs(self.vb_sp.get() - self.va_sp.get()) > 0.1:
            ax1.step(ts, [r["setpoint"] for r in db], where="post", color="#ea580c", linestyle="--", linewidth=1.0, alpha=0.6)
        ax1.axhline(y=85.0, color="#991b1b", linestyle="-.", linewidth=0.9, alpha=0.6, label="Umbral crítico (85%)")
        ax1.set_ylabel("% CPU", fontsize=9)
        ax1.set_ylim(20, 105)
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.legend(loc="upper right", fontsize=8, framealpha=0.9)
        ax1.set_title(f"Comparativa % Uso de CPU — Lazo A vs. Lazo B (t = {ts[0]}–{ts[-1]} s)", fontweight="bold", fontsize=10)

        ax2.step(ts, [r["frecuencia"] for r in da], where="post", color="#1d4ed8", linewidth=1.8, label=f"DVFS Lazo A ({self.engine_a.conmutaciones} conmutaciones)")
        ax2.step(ts, [r["frecuencia"] for r in db], where="post", color="#ea580c", linewidth=1.6, linestyle="--", alpha=0.9, label=f"DVFS Lazo B ({self.engine_b.conmutaciones} conmutaciones)")
        ax2.set_ylabel("Frecuencia (GHz)", fontsize=9)
        ax2.set_ylim(1.0, 4.0)
        ax2.grid(True, linestyle="--", alpha=0.4)
        ax2.legend(loc="upper right", fontsize=8, framealpha=0.9)
        ax2.set_title("Actuación DVFS (GHz): Comparación de Conmutaciones y Ahorro Energético", fontweight="bold", fontsize=10)

        l1 = ax3.plot(ts, [r["peticiones"] for r in da], color="#7c3aed", linewidth=1.3, label="Peticiones (req/s)")
        ax3.set_ylabel("Req / s", color="#7c3aed", fontsize=9)
        ax3.tick_params(axis="y", labelcolor="#7c3aed")
        ax3.grid(True, linestyle="--", alpha=0.35)
        l2 = ax3_t.plot(ts, [r["temperatura"] for r in da], color="#e11d48", linewidth=1.3, label="Temperatura (°C)")
        l3 = ax3_t.axhline(y=LIMITE_TERMICO, color="#881337", linestyle="--", linewidth=1.0, label="PROCHOT# (90°C)")
        ax3_t.set_ylabel("Temp (°C)", color="#e11d48", fontsize=9)
        ax3_t.tick_params(axis="y", labelcolor="#e11d48")
        ax3_t.set_ylim(30, 110)
        lines = l1 + l2 + [l3]
        ax3.legend(lines, [l.get_label() for l in lines], loc="upper left", fontsize=8, framealpha=0.9)
        ax3.set_xlabel("Tiempo simulado t [segundos reales — Δt = 1.0 s/ciclo]", fontsize=9)
        ax3.set_title("Perturbaciones Compartidas (Idéntica entrada para A y B)", fontweight="bold", fontsize=10)

        self.fig_cmp.tight_layout()
        self.canvas_cmp.draw_idle()

    def _save_cmp_snapshots(self):
        if not self.engine_a.history:
            messagebox.showinfo("Sin datos", "Ejecutá primero la comparativa A vs. B.")
            return
        pa, pb = self._get_cmp_params()
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.shared_snapshots.append({
            "name": f"Lazo A [{now}] (SP={pa['setpoint']:.0f}%, ±{pa['banda']:.1f}%, PID={pa['kp']:.2f}/{pa['ki']:.2f}/{pa['kd']:.2f})",
            "params": copy.deepcopy(pa),
            "history": copy.deepcopy(self.engine_a.history),
            "metrics": self.engine_a.summary_metrics(),
            "created": now,
        })
        self.shared_snapshots.append({
            "name": f"Lazo B [{now}] (SP={pb['setpoint']:.0f}%, ±{pb['banda']:.1f}%, PID={pb['kp']:.2f}/{pb['ki']:.2f}/{pb['kd']:.2f})",
            "params": copy.deepcopy(pb),
            "history": copy.deepcopy(self.engine_b.history),
            "metrics": self.engine_b.summary_metrics(),
            "created": now,
        })
        self._refresh_snapshots_list()
        messagebox.showinfo("Guardado", "Se guardaron Lazo A y Lazo B en la pestaña 'Comparativa de Corridas Guardadas'.")

    # =========================================================================
    # PESTAÑA 3: COMPARATIVA DE MÚLTIPLES CORRIDAS GUARDADAS (SNAPSHOTS)
    # =========================================================================
    def _build_tab_snapshots(self):
        top = ttk.Frame(self.tab_snapshots, padding=(8, 6))
        top.pack(fill="x")
        ttk.Button(
            top,
            text="⚡ Generar 3 Escenarios de Referencia (300 s)",
            style="Accent.TButton",
            command=self._generate_reference_snapshots,
        ).pack(side="left", padx=2)
        ttk.Button(top, text="Actualizar Vista", command=self._refresh_snapshots_list).pack(side="left", padx=4)
        ttk.Button(top, text="Eliminar Seleccionada", command=self._delete_selected_snapshot).pack(side="left", padx=4)
        ttk.Button(top, text="Limpiar Todas", command=self._clear_snapshots).pack(side="left", padx=4)
        ttk.Label(
            top,
            text="Seleccioná 2 o más corridas en la lista izquierda (Ctrl/Cmd o Shift) para superponerlas en los gráficos.",
            font=("Helvetica", 8, "italic"),
            foreground="#475569",
        ).pack(side="right")

        body = ttk.PanedWindow(self.tab_snapshots, orient="horizontal")
        body.pack(fill="both", expand=True, padx=8, pady=(0, 6))

        left = ttk.LabelFrame(body, text="Corridas Guardadas (Selección múltiple)", padding=6)
        body.add(left, weight=0)
        self.lb_snaps = tk.Listbox(left, selectmode="extended", width=40, font=("Helvetica", 9))
        self.lb_snaps.pack(fill="both", expand=True)
        self.lb_snaps.bind("<<ListboxSelect>>", lambda _e: self._redraw_snapshots())

        right = ttk.Frame(body)
        body.add(right, weight=1)

        tbl_f = ttk.LabelFrame(right, text="Resumen Cuantitativo Comparado", padding=4)
        tbl_f.pack(fill="x", pady=(0, 4))
        cols = ("nombre", "pasos", "cpu_med", "cpu_pico", "mae", "en_banda", "conmutaciones", "frec_med", "pot_rel")
        self.tree_snaps = ttk.Treeview(tbl_f, columns=cols, show="headings", height=4)
        for cid, text, w in [
            ("nombre", "Corrida", 200),
            ("pasos", "Duración (s)", 85),
            ("cpu_med", "CPU Media", 80),
            ("cpu_pico", "Pico CPU", 75),
            ("mae", "MAE |e|", 75),
            ("en_banda", "% Banda", 75),
            ("conmutaciones", "Conmut. DVFS", 95),
            ("frec_med", "Frec. Media", 85),
            ("pot_rel", "Pot. Rel. (f³)", 90),
        ]:
            self.tree_snaps.heading(cid, text=text)
            self.tree_snaps.column(cid, width=w, anchor="center")
        self.tree_snaps.pack(fill="x")

        plot_f = ttk.Frame(right)
        plot_f.pack(fill="both", expand=True)
        self.fig_snaps = Figure(figsize=(9.5, 5.8), dpi=100, facecolor="#ffffff")
        self.axes_snaps = self.fig_snaps.subplots(3, 1, sharex=True)
        self.canvas_snaps = FigureCanvasTkAgg(self.fig_snaps, master=plot_f)
        self.canvas_snaps.get_tk_widget().pack(fill="both", expand=True)
        tb_s = ttk.Frame(plot_f)
        tb_s.pack(fill="x")
        NavigationToolbar2Tk(self.canvas_snaps, tb_s)

    def _generate_reference_snapshots(self):
        scenarios = [
            ("Ref 1: PID Nominal + Banda ±5%", {"setpoint": 75.0, "banda": 5.0, "kp": 0.45, "ki": 0.08, "kd": 0.25}),
            ("Ref 2: PID Sin Banda Muerta (0%)", {"setpoint": 75.0, "banda": 0.0, "kp": 0.45, "ki": 0.08, "kd": 0.25}),
            ("Ref 3: Solo Proporcional (Kp=0.45)", {"setpoint": 75.0, "banda": 5.0, "kp": 0.45, "ki": 0.00, "kd": 0.00}),
        ]
        cfg = {
            "dos1_on": True, "dos1_ini": 80, "dos1_dur": 11, "dos1_mag": 4500.0,
            "th_prog_on": True, "th_prog_ini": 140, "th_prog_dur": 21, "th_prog_temp": 95.0,
            "dos2_on": True, "dos2_ini": 200, "dos2_dur": 11, "dos2_mag": 4600.0,
        }
        now = datetime.datetime.now().strftime("%H:%M:%S")
        for label, params in scenarios:
            eng = ControlLoopEngine(frec_base=2.40, setpoint_init=params["setpoint"])
            gen = DisturbanceGenerator(use_seed=True, seed=2026)
            for _ in range(300):
                req, temp, es_dos = gen.sample(eng.t, cfg)
                eng.step(params, req, temp, es_dos=es_dos)
            self.shared_snapshots.append({
                "name": label,
                "params": copy.deepcopy(params),
                "history": copy.deepcopy(eng.history),
                "metrics": eng.summary_metrics(),
                "created": now,
            })
        self._refresh_snapshots_list(select_all=True)

    def _refresh_snapshots_list(self, select_all: bool = False):
        prev_sel = list(self.lb_snaps.curselection())
        self.lb_snaps.delete(0, "end")
        for s in self.shared_snapshots:
            self.lb_snaps.insert("end", f"{s['name']} [{s['metrics']['pasos']} s]")
        if select_all and self.shared_snapshots:
            self.lb_snaps.selection_set(0, "end")
        elif prev_sel:
            for idx in prev_sel:
                if idx < len(self.shared_snapshots):
                    self.lb_snaps.selection_set(idx)
        elif self.shared_snapshots:
            self.lb_snaps.selection_set(0, "end")
        self._redraw_snapshots()

    def _delete_selected_snapshot(self):
        sel = sorted(self.lb_snaps.curselection(), reverse=True)
        for idx in sel:
            if 0 <= idx < len(self.shared_snapshots):
                self.shared_snapshots.pop(idx)
        self._refresh_snapshots_list(select_all=True)

    def _clear_snapshots(self):
        self.shared_snapshots.clear()
        self._refresh_snapshots_list()

    def _redraw_snapshots(self):
        for item in self.tree_snaps.get_children():
            self.tree_snaps.delete(item)
        for ax in self.axes_snaps:
            ax.clear()

        sel_indices = list(self.lb_snaps.curselection())
        selected = [self.shared_snapshots[i] for i in sel_indices if i < len(self.shared_snapshots)]

        if not selected:
            self.axes_snaps[0].text(
                0.5, 0.5,
                "Guardá corridas con 'Guardar Corrida' o pulsá 'Generar 3 Escenarios de Referencia (300 s)'",
                ha="center", va="center", transform=self.axes_snaps[0].transAxes, fontsize=10, color="#475569",
            )
            self.fig_snaps.tight_layout()
            self.canvas_snaps.draw_idle()
            return

        palette = ["#1d4ed8", "#ea580c", "#15803d", "#9333ea", "#dc2626", "#0891b2"]
        ax1, ax2, ax3 = self.axes_snaps

        for idx, snap in enumerate(selected):
            col = palette[idx % len(palette)]
            hist = snap["history"]
            m = snap["metrics"]
            ts = [r["tiempo"] for r in hist]

            self.tree_snaps.insert(
                "",
                "end",
                values=(
                    snap["name"],
                    f"{m['pasos']} s",
                    f"{m['cpu_media']:.1f} %",
                    f"{m['cpu_pico']:.1f} %",
                    f"{m['mae']:.2f} %",
                    f"{m['pct_banda']:.1f} %",
                    f"{m['conmutaciones']}",
                    f"{m['frec_media']:.2f} GHz",
                    f"{m['pot_relativa_pct']:.1f} %",
                ),
            )
            ax1.plot(ts, [r["cpu_usage"] for r in hist], color=col, linewidth=1.6, label=snap["name"])
            ax2.step(ts, [r["frecuencia"] for r in hist], where="post", color=col, linewidth=1.6,
                     label=f"{snap['name']} ({m['conmutaciones']} conm.)")
            ax3.plot(ts, [r["error"] for r in hist], color=col, linewidth=1.3, alpha=0.85, label=snap["name"])

        ax1.axhline(y=75.0, color="#64748b", linestyle="--", linewidth=1.0, alpha=0.7)
        ax1.set_ylabel("% CPU", fontsize=9)
        ax1.set_ylim(20, 105)
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.legend(loc="upper right", fontsize=8, framealpha=0.9)
        ax1.set_title("Superposición de % Uso de CPU entre Corridas", fontweight="bold", fontsize=10)

        ax2.set_ylabel("Frecuencia (GHz)", fontsize=9)
        ax2.set_ylim(1.0, 4.0)
        ax2.grid(True, linestyle="--", alpha=0.4)
        ax2.legend(loc="upper right", fontsize=8, framealpha=0.9)
        ax2.set_title("Superposición de Actuación DVFS (GHz) y Conmutaciones", fontweight="bold", fontsize=10)

        ax3.axhline(y=0.0, color="#0f172a", linestyle="-", linewidth=0.8, alpha=0.6)
        ax3.axhline(y=5.0, color="#d97706", linestyle=":", linewidth=0.9)
        ax3.axhline(y=-5.0, color="#d97706", linestyle=":", linewidth=0.9)
        ax3.set_ylabel("Error e(t) (%)", fontsize=9)
        ax3.set_xlabel("Tiempo simulado t [segundos reales — Δt = 1.0 s/ciclo]", fontsize=9)
        ax3.grid(True, linestyle="--", alpha=0.4)
        ax3.set_title("Evolución Comparativa del Error e(t) = CPU - Setpoint", fontweight="bold", fontsize=10)

        self.fig_snaps.tight_layout()
        self.canvas_snaps.draw_idle()


def main():
    root = tk.Tk()
    DVFSSimulatorWindow(root, window_index=1)
    root.mainloop()


if __name__ == "__main__":
    main()
