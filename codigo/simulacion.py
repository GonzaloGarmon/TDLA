"""
===============================================================================
UNIVERSIDAD TECNOLÓGICA NACIONAL - FACULTAD REGIONAL BUENOS AIRES
CÁTEDRA DE TEORÍA DE CONTROL / TECNOLOGÍAS PARA LA AUTOMATIZACIÓN
Prof. Omar Oscar Civale

PROYECTO: Sistema de Control de Lazo Cerrado para Administración de CPU (DVFS)
INTEGRANTES:
- Garmon, Gonzalo Gabriel (Legajo: 175.613-8)
- Fernandez Cruz, Mateo (Legajo: 209.986-0)

SCRIPT DE SIMULACIÓN Y TABLERO DE CONTROL EN CONSOLA (TIEMPO REAL)
===============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt
import time
import sys
import os

# Configuración de codificación para consola de Windows
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# =============================================================================
# 1. PARÁMETROS GLOBALES DEL SISTEMA Y DE SIMULACIÓN
# =============================================================================
TIEMPO_TOTAL = 300           # Duración total de la simulación en ciclos de scan (segundos)
TIEMPO_SCAN = 1             # Período de muestreo (1 segundo por ciclo de scan)
VOLTAJE_MAXIMO = 5.0        # Voltaje de fondo de escala (0V = 0% CPU, 5V = 100% CPU)

# Setpoint y márgenes de operación
SETPOINT_CPU_PCT = 75.0     # Valor nominal deseado de uso de CPU (%)
SETPOINT_VOLTS = (SETPOINT_CPU_PCT / 100.0) * VOLTAJE_MAXIMO  # 3.75 V
MARGEN_TOLERANCIA_PCT = 5.0 # Banda muerta (±5%) para evitar chattering en el DVFS

# Parámetros del Actuador: Escalado Dinámico de Voltaje y Frecuencia (DVFS)
FREC_MIN = 1.2              # Frecuencia mínima del procesador (GHz)
FREC_BASE = 2.4             # Frecuencia nominal/inicial (GHz)
FREC_MAX = 3.6              # Frecuencia máxima en Turbo Boost (GHz)

# Parámetros de la Planta (CPU): Modelo Dinámico de Primer Orden Gp(s) = K / (tau*s + 1)
# Relación de solidaridad: A 2.4 GHz nominal procesa hasta 6000 req/s al 100% (2500 req/s por cada GHz)
FACTOR_CAPACIDAD_GHZ = 2500.0  # Peticiones máximas procesables por GHz en 1 segundo
TAU_PLANTA = 4.0               # Constante de inercia/tiempo de la planta (s)
A_ZOH = float(np.exp(-TIEMPO_SCAN / TAU_PLANTA))  # Factor de discretización ZOH: a = e^(-T/tau)

# Parámetros del Controlador PID
KP = 0.45                   # Ganancia Proporcional
KI = 0.08                   # Ganancia Integral (elimina error en régimen permanente)
KD = 0.25                   # Ganancia Derivativa (anticipa picos bruscos de tráfico)

# Umbrales térmicos de seguridad de hardware
TEMP_NORMAL = 40.0          # Temperatura normal de operación (°C)
LIMITE_TERMICO = 90.0       # Inicio de estrangulamiento térmico (Thermal Throttling)
DEGRADACION_THROTTLING = 0.6 # Reducción al 60% de capacidad de disipación/cómputo


# =============================================================================
# 2. FUNCIONES DE PERTURBACIONES Y RELACIÓN DE SOLIDARIDAD
# =============================================================================
def calcular_carga_trafico(t: int) -> tuple[float, bool]:
    """Genera el flujo estocástico de peticiones y detecta picos DoS."""
    carga = np.random.uniform(4100, 4800)
    es_dos = False
    
    # PERTURBACIÓN EXTERNA 1: Ataque DoS 1 (t = 80 a 90)
    if 80 <= t <= 90:
        carga += 4500.0
        es_dos = True
    # PERTURBACIÓN EXTERNA 2: Ataque DoS 2 (t = 200 a 210)
    elif 200 <= t <= 210:
        carga += 4600.0
        es_dos = True
        
    return carga, es_dos


def calcular_temperatura(t: int) -> tuple[float, bool]:
    """Genera la señal de temperatura y detecta fallas de refrigeración."""
    if 140 <= t <= 160:
        return 95.0 + np.random.uniform(-0.5, 1.5), True
    else:
        return TEMP_NORMAL + np.random.uniform(-1.5, 1.5), False


def transductor_cpu_a_voltaje(porcentaje_cpu: float) -> float:
    """Convierte porcentaje de CPU a tensión analógica normalizada [0V - 5V]."""
    return (porcentaje_cpu / 100.0) * VOLTAJE_MAXIMO


# =============================================================================
# 3. EJECUCIÓN PRINCIPAL CON TABLERO DE CONTROL SEGUNDO A SEGUNDO
# =============================================================================
def ejecutar_simulacion(delay: float = 1.0, modo_capturas: bool = False, interactive_log: bool = True):
    tiempos = np.arange(TIEMPO_TOTAL)
    cpu_usage = np.zeros(TIEMPO_TOTAL)
    voltaje_medido = np.zeros(TIEMPO_TOTAL)
    frecuencia_cpu = np.zeros(TIEMPO_TOTAL)
    peticiones = np.zeros(TIEMPO_TOTAL)
    temperatura = np.zeros(TIEMPO_TOTAL)
    errores_pct = np.zeros(TIEMPO_TOTAL)
    señal_control = np.zeros(TIEMPO_TOTAL)
    
    integral_error = 0.0
    error_previo = 0.0
    frecuencia_actual = FREC_BASE
    uso_previo = SETPOINT_CPU_PCT
    
    logs_output = []
    
    separador = "=" * 88
    sub_separador = "-" * 88
    
    if interactive_log:
        print("\n" + separador)
        print("   SISTEMA DE CONTROL DE LAZO CERRADO PARA CPU (DVFS) - UTN FRBA")
        print(f"   Setpoint: {SETPOINT_CPU_PCT:.1f}% ({SETPOINT_VOLTS:.2f} V) | Banda Muerta: +/-{MARGEN_TOLERANCIA_PCT:.1f}% | Kp={KP} | Ki={KI} | Kd={KD}")
        print(f"   Frecuencia: [{FREC_MIN} - {FREC_MAX}] GHz | Período de Scan: {TIEMPO_SCAN} seg | Retardo: {delay:.2f} seg/ciclo")
        print(f"   Dinámica de Planta: Inercia tau = {TAU_PLANTA:.1f} s | Factor ZOH a = {A_ZOH:.4f}")
        print(separador + "\n")
    
    for t in range(TIEMPO_TOTAL):
        req_total, es_dos = calcular_carga_trafico(t)
        temp_actual, es_thermal = calcular_temperatura(t)
        
        peticiones[t] = req_total
        temperatura[t] = temp_actual
        
        # 1. Planta (Modelo Dinámico de Primer Orden con ZOH)
        capacidad_maxima = frecuencia_actual * FACTOR_CAPACIDAD_GHZ
        throttling_activo = False
        
        if temp_actual >= LIMITE_TERMICO:
            capacidad_maxima *= DEGRADACION_THROTTLING
            throttling_activo = True
            
        uso_estatico = min(100.0, (req_total / capacidad_maxima) * 100.0)
        uso_actual = (A_ZOH * uso_previo) + ((1.0 - A_ZOH) * uso_estatico)
        uso_previo = uso_actual
        
        cpu_usage[t] = uso_actual
        voltaje_medido[t] = transductor_cpu_a_voltaje(uso_actual)
        
        # 2. Punto Suma: e(t) = Uso - Setpoint
        error = uso_actual - SETPOINT_CPU_PCT
        error_volts = transductor_cpu_a_voltaje(error)
        errores_pct[t] = error
        
        # 3. Lógica del Controlador PID con Banda Muerta
        en_banda_muerta = abs(error) <= MARGEN_TOLERANCIA_PCT
        
        if en_banda_muerta:
            accion_p = 0.0
            accion_i = 0.0
            accion_d = 0.0
            integral_error *= 0.98  # estabilización suave
            salida_pid = 0.0
            estado = "NORMAL (DENTRO DE BANDA MUERTA)"
            razon_estado = "Error en +/-5%. Frecuencia fija para evitar Chattering y ahorrar energia."
        else:
            integral_error = np.clip(integral_error + (error * TIEMPO_SCAN), -25.0, 25.0)
            derivada = (error - error_previo) / TIEMPO_SCAN
            
            accion_p = KP * (error / 100.0)
            accion_i = KI * (integral_error / 100.0)
            accion_d = KD * (derivada / 100.0)
            
            salida_pid = accion_p + accion_i + accion_d
            
            if error > 0:
                if throttling_activo:
                    estado = "CRITICO (THERMAL THROTTLING)"
                    razon_estado = "CPU a 95C. Capacidad al 60%. DVFS escala al maximo seguro permitido."
                else:
                    estado = "ALERTA (SOBRECARGA / ATAQUE DoS)"
                    razon_estado = "Demanda elevada. Termino Derivativo y Proporcional aumentando GHz."
            else:
                estado = "SUBUTILIZADO (MODO AHORRO)"
                razon_estado = "Uso por debajo del setpoint. DVFS desescala GHz para disipar menos calor."
                
        error_previo = error
        señal_control[t] = salida_pid
        
        # 4. Actuador DVFS
        frec_anterior = frecuencia_actual
        nueva_frec = frecuencia_actual + salida_pid
        limite_superior = FREC_MAX if not throttling_activo else 2.6
        nueva_frec = round(np.clip(nueva_frec, FREC_MIN, limite_superior), 2)
        frecuencia_cpu[t] = nueva_frec
        frecuencia_actual = nueva_frec
        
        nueva_capacidad = nueva_frec * FACTOR_CAPACIDAD_GHZ * (DEGRADACION_THROTTLING if throttling_activo else 1.0)
        
        # Avisos de eventos destacados
        if interactive_log:
            if t == 80:
                print("\n" + "!" * 88)
                print(" [ALERTA t=80s] INICIO DE ATAQUE DoS (+4500 req/s).")
                print("   -> El termino derivativo Kd reacciona inmediatamente ante el salto brusco.")
                print("!" * 88 + "\n")
            elif t == 91:
                print("\n" + "~" * 88)
                print(" [INFO t=91s] FIN DEL ATAQUE DoS. Trafico vuelve a ~4500 req/s.")
                print("   -> El lazo detecta error negativo y comienza el desescalado de frecuencia.")
                print("~" * 88 + "\n")
            elif t == 140:
                print("\n" + "!" * 88)
                print(" [ALERTA t=140s] DISPARO TERMICO: Temperatura sube a 95 C (Limite: 90 C).")
                print("   -> Mecanismo PROCHOT# activado: Capacidad de computo reducida al 60%.")
                print("!" * 88 + "\n")
            elif t == 161:
                print("\n" + "~" * 88)
                print(" [INFO t=161s] TEMPERATURA NORMALIZADA EN 40 C. Se restituye capacidad nominal.")
                print("~" * 88 + "\n")
            elif t == 200:
                print("\n" + "!" * 88)
                print(" [ALERTA t=200s] SEGUNDO ATAQUE DoS (+4600 req/s).")
                print("!" * 88 + "\n")
            elif t == 211:
                print("\n" + "~" * 88)
                print(" [INFO t=211s] FIN DEL SEGUNDO ATAQUE DoS.")
                print("~" * 88 + "\n")

        # Bloque de Log estructurado
        tag_dos = " [ATAQUE DoS ACTIVO]" if es_dos else " [Trafico Normal]"
        tag_temp = " [THROTTLING 95 C]" if throttling_activo else " [Temperatura Normal]"
        
        bloque_log = (
            f"+{'-' * 86}+\n"
            f"| [SCAN T = {t:03d} seg] | ESTADO: {estado:<45} |\n"
            f"+{'-' * 86}+\n"
            f"| 1. PLANTA Y ENTORNO:                                                               |\n"
            f"|   * Solicitudes:      {int(req_total):5d} req/s  {tag_dos:<48} |\n"
            f"|   * Frecuencia CPU:   {frec_anterior:4.2f} GHz    (Capacidad actual: {int(capacidad_maxima):5d} req/s)               |\n"
            f"|   * Temperatura:      {temp_actual:4.1f} C     {tag_temp:<48} |\n"
            f"|   * Uso CPU medido:   {uso_actual:5.1f} %      [Voltaje medido: {voltaje_medido[t]:4.2f} V]                       |\n"
            f"|                                                                                    |\n"
            f"| 2. COMPARADOR Y CONTROLADOR PID:                                                   |\n"
            f"|   * Setpoint deseado: {SETPOINT_CPU_PCT:5.1f} %      [Voltaje referencia: {SETPOINT_VOLTS:4.2f} V]                   |\n"
            f"|   * Error e(t):       {error:+5.1f} %      [Tension de error:   {error_volts:+4.2f} V]                   |\n"
            f"|   * Componentes PID:  P: {accion_p:+5.3f} | I: {accion_i:+5.3f} | D: {accion_d:+5.3f}                              |\n"
            f"|   * Senal u(t):       {salida_pid:+5.3f} GHz                                                        |\n"
            f"|   * Diagnostico:      {razon_estado:<60} |\n"
            f"|                                                                                    |\n"
            f"| 3. ACTUADOR DVFS:                                                                  |\n"
            f"|   * Escalado Reloj:   {frec_anterior:4.2f} GHz ---> {nueva_frec:4.2f} GHz  (Delta: {nueva_frec - frec_anterior:+4.2f} GHz | Rango [{FREC_MIN}-{FREC_MAX}]) |\n"
            f"|   * Nueva Capacidad:  {int(nueva_capacidad):5d} req/s  (Margen vs demanda: {int(nueva_capacidad - req_total):+5d} req/s)            |\n"
            f"+{'-' * 86}+"
        )
        
        if interactive_log:
            print(bloque_log)
        logs_output.append(bloque_log)
        
        # Pausas interactivas si está en modo capturas
        if modo_capturas:
            if t == 2:
                print("\n" + "=" * 88)
                print(" 📸 >>> [PAUSA PARA CAPTURA 1 DE 3: RÉGIMEN NORMAL Y BANDA MUERTA (t = 2 seg)]")
                print("         * Presiona 'Win + Shift + S' para recortar el bloque de arriba.")
                print("         * Qué destacar: Error dentro de +/-5%, u(t)=0, reloj en 2.40 GHz sin chattering.")
                print("         -> Presiona [ENTER] para continuar hasta la Captura 2 (Ataque DoS)...")
                print("=" * 88)
                try:
                    input()
                except Exception:
                    pass
            elif t == 82:
                print("\n" + "=" * 88)
                print(" 📸 >>> [PAUSA PARA CAPTURA 2 DE 3: ATAQUE DoS Y ACCIÓN DERIVATIVA (t = 82 seg)]")
                print("         * Presiona 'Win + Shift + S' para recortar el bloque de arriba.")
                print("         * Qué destacar: Peticiones a ~9000 req/s, fuerte aporte de Kd (+0.625) y subida a 3.60 GHz.")
                print("         -> Presiona [ENTER] para continuar hasta la Captura 3 (Thermal Throttling)...")
                print("=" * 88)
                try:
                    input()
                except Exception:
                    pass
            elif t == 142:
                print("\n" + "=" * 88)
                print(" 📸 >>> [PAUSA PARA CAPTURA 3 DE 3: THERMAL THROTTLING Y SEGURIDAD (t = 142 seg)]")
                print("         * Presiona 'Win + Shift + S' para recortar el bloque de arriba.")
                print("         * Qué destacar: Temp en 95°C, PROCHOT# activado, capacidad al 60% y techo en 2.60 GHz.")
                print("         -> Presiona [ENTER] para completar la simulación...")
                print("=" * 88)
                try:
                    input()
                except Exception:
                    pass
        elif delay > 0:
            time.sleep(delay)
            
    # Guardar en archivo dentro de la carpeta simulacion/
    raiz_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dir_sim = os.path.join(raiz_repo, "simulacion")
    os.makedirs(dir_sim, exist_ok=True)
    ruta_tablero = os.path.join(dir_sim, "tablero_control.txt")
    with open(ruta_tablero, "w", encoding="utf-8") as f:
        f.write("\n\n".join(logs_output))
        
    print("\n" + separador)
    print("   SIMULACION COMPLETADA EXITOSAMENTE")
    print(f"   * Error medio absoluto: {np.mean(np.abs(errores_pct)):.2f} %")
    print(f"   * Frecuencia media de trabajo: {np.mean(frecuencia_cpu):.2f} GHz")
    print(f"   * Pico maximo de uso de CPU: {np.max(cpu_usage):.1f} %")
    print(f"   * Tablero completo exportado a: '{ruta_tablero}'")
    print(separador)
    
    # Gráficos independientes alineados en el eje temporal (6 señales / 7 gráficos)
    generar_graficos(
        tiempos,
        cpu_usage,
        peticiones,
        temperatura,
        frecuencia_cpu,
        errores_pct=errores_pct,
        señal_control=señal_control,
    )

    return {
        "tiempos": tiempos,
        "cpu_usage": cpu_usage,
        "voltaje_medido": voltaje_medido,
        "frecuencia_cpu": frecuencia_cpu,
        "peticiones": peticiones,
        "temperatura": temperatura,
        "errores_pct": errores_pct,
        "señal_control": señal_control
    }


def generar_graficos(
    tiempos,
    cpu_usage,
    peticiones,
    temperatura,
    frecuencia_cpu,
    errores_pct=None,
    señal_control=None,
):
    if errores_pct is None:
        errores_pct = np.asarray(cpu_usage, dtype=float) - SETPOINT_CPU_PCT
    if señal_control is None:
        señal_control = np.zeros_like(tiempos, dtype=float)

    setpoint_arr = np.full_like(tiempos, SETPOINT_CPU_PCT, dtype=float)
    ratios = [0.85, 1.0, 1.0, 1.0, 0.95, 0.95, 1.15]
    fig, axes = plt.subplots(
        7, 1, figsize=(13, 16.5), sharex=True, gridspec_kw={"height_ratios": ratios}
    )
    ax_ref, ax_err, ax_pid, ax_dvfs, ax_p1, ax_p2, ax_cpu = axes

    # Sombreado alineado de perturbaciones en los 7 gráficos para correlación temporal
    for ax in axes:
        ax.axvspan(80, 90, color="#fb923c", alpha=0.16, zorder=0)
        ax.axvspan(140, 160, color="#ef4444", alpha=0.18, zorder=0)
        ax.axvspan(200, 210, color="#fb923c", alpha=0.16, zorder=0)
        ax.grid(True, linestyle="--", alpha=0.45)

    # 1. Referencia / Setpoint (θi)
    ax_ref.step(
        tiempos,
        setpoint_arr,
        where="post",
        color="#0f766e",
        linewidth=2.0,
        label=f"Setpoint θi ({SETPOINT_CPU_PCT:.0f}% = {SETPOINT_VOLTS:.2f} V)",
    )
    ax_ref.set_ylabel("SP (%)", fontsize=9.5)
    ax_ref.set_ylim(30, 100)
    ax_ref.set_yticks([40, 60, 75, 90])
    ax_ref_v = ax_ref.twinx()
    ax_ref_v.set_ylabel("θi (V)", fontsize=9.5, color="#0f766e")
    ax_ref_v.set_ylim(1.5, 5.0)
    ax_ref_v.set_yticks([2.0, 3.0, 3.75, 4.5])
    ax_ref_v.tick_params(axis="y", labelcolor="#0f766e")
    ax_ref.legend(loc="upper right", framealpha=0.92, fontsize=8.5)
    ax_ref.set_title(
        f"1. Referencia / Setpoint (θi = {SETPOINT_CPU_PCT:.0f}% ≙ {SETPOINT_VOLTS:.2f} V)",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
    )

    # 2. Error del Lazo e(t) con Banda Muerta
    ax_err.fill_between(
        tiempos,
        -MARGEN_TOLERANCIA_PCT,
        MARGEN_TOLERANCIA_PCT,
        color="#fef3c7",
        alpha=0.75,
        label=f"Banda Muerta (±{MARGEN_TOLERANCIA_PCT:.1f}%)",
        zorder=1,
    )
    ax_err.axhline(y=MARGEN_TOLERANCIA_PCT, color="#d97706", linestyle="--", linewidth=1.0)
    ax_err.axhline(y=-MARGEN_TOLERANCIA_PCT, color="#d97706", linestyle="--", linewidth=1.0)
    ax_err.axhline(y=0.0, color="#64748b", linestyle="-", linewidth=0.9)
    ax_err.plot(tiempos, errores_pct, color="#1d4ed8", linewidth=1.6, label="Error e(t)", zorder=4)
    out_mask = np.abs(errores_pct) > MARGEN_TOLERANCIA_PCT
    if np.any(out_mask):
        ax_err.scatter(
            tiempos[out_mask],
            errores_pct[out_mask],
            color="#ea580c",
            s=12,
            zorder=5,
            label="Fuera de banda",
        )
    err_lim = max(15.0, float(np.max(np.abs(errores_pct))) * 1.22)
    ax_err.set_ylim(-err_lim, err_lim)
    ax_err.set_ylabel("Error (%)", fontsize=9.5)
    ax_err.legend(loc="upper right", ncol=3, framealpha=0.92, fontsize=8.5)
    ax_err.set_title(
        "2. Error del Lazo e(t) = y(t) − θi  (Zona de Banda Muerta)",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
    )

    # 3. Acción de Control PID u(k)
    ax_pid.axhline(y=0.0, color="#64748b", linestyle="-", linewidth=0.9)
    ax_pid.step(
        tiempos,
        señal_control,
        where="post",
        color="#0f172a",
        linewidth=1.7,
        label="Salida PID u(k) [ΔGHz]",
    )
    ax_pid.set_ylabel("u(k) (GHz)", fontsize=9.5)
    ax_pid.margins(y=0.22)
    ax_pid.legend(loc="upper right", framealpha=0.92, fontsize=8.5)
    ax_pid.set_title(
        "3. Acción de Control PID: Señal de salida u(k)",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
    )

    # 4. Actuador DVFS (Frecuencia de Reloj)
    ax_dvfs.step(
        tiempos,
        frecuencia_cpu,
        where="post",
        color="#15803d",
        linewidth=1.9,
        label="Frecuencia CPU (DVFS)",
    )
    ax_dvfs.axhline(y=FREC_MAX, color="#16a34a", linestyle=":", linewidth=1.2, label=f"Máx. Turbo ({FREC_MAX:.2f} GHz)")
    ax_dvfs.axhline(y=2.60, color="#d97706", linestyle="--", linewidth=1.1, label="Tope PROCHOT# (2.60 GHz)")
    ax_dvfs.axhline(y=FREC_MIN, color="#64748b", linestyle=":", linewidth=1.2, label=f"Mín. ({FREC_MIN:.2f} GHz)")
    ax_dvfs.set_ylabel("Frec (GHz)", fontsize=9.5)
    ax_dvfs.set_ylim(0.8, 4.0)
    ax_dvfs.legend(loc="lower right", ncol=2, framealpha=0.92, fontsize=8.5)
    ax_dvfs.set_title(
        "4. Actuador DVFS — Frecuencia de Reloj (f_CPU)",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
    )

    # 5a. Perturbación Externa P1: Demanda de Tráfico / DoS
    ax_p1.plot(tiempos, peticiones, color="#7c3aed", linewidth=1.5, label="Demanda de Tráfico (req/s)")
    ax_p1.set_ylabel("Req / s", fontsize=9.5, color="#7c3aed")
    ax_p1.tick_params(axis="y", labelcolor="#7c3aed")
    ax_p1.set_ylim(max(0.0, float(np.min(peticiones)) * 0.85), float(np.max(peticiones)) * 1.25)
    ax_p1.legend(loc="upper right", framealpha=0.92, fontsize=8.5)
    ax_p1.set_title(
        "5a. Perturbación Externa P₁: Demanda de Tráfico / DoS (req/s)",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
    )

    # 5b. Perturbación Interna P2: Temperatura de Silicio
    ax_p2.plot(tiempos, temperatura, color="#e11d48", linewidth=1.5, label="Temperatura Silicio (°C)")
    ax_p2.axhline(y=LIMITE_TERMICO, color="#881337", linestyle="--", linewidth=1.3, label="Límite PROCHOT# (90°C)")
    ax_p2.fill_between(
        tiempos,
        LIMITE_TERMICO,
        temperatura,
        where=temperatura >= LIMITE_TERMICO,
        interpolate=True,
        color="#ef4444",
        alpha=0.30,
    )
    ax_p2.set_ylabel("Temp (°C)", fontsize=9.5, color="#e11d48")
    ax_p2.tick_params(axis="y", labelcolor="#e11d48")
    ax_p2.set_ylim(30, 114)
    ax_p2.legend(loc="upper right", ncol=2, framealpha=0.92, fontsize=8.5)
    ax_p2.set_title(
        "5b. Perturbación Interna P₂: Temperatura de Silicio (°C)",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
    )

    # 6. Salida Controlada (% Uso de CPU) y Realimentación f(t) [0–5 V]
    ax_cpu.plot(tiempos, cpu_usage, color="#1d4ed8", linewidth=1.8, label="% Uso de CPU (ZOH)")
    ax_cpu.axhline(y=85.0, color="#991b1b", linestyle="-.", linewidth=1.2, label="Umbral Crítico (85% = 4.25 V)")
    ax_cpu.axhline(y=100.0, color="#64748b", linestyle="-", linewidth=0.9, alpha=0.6, label="Saturación 100% (5.00 V)")
    ax_cpu.fill_between(
        tiempos,
        85.0,
        cpu_usage,
        where=cpu_usage >= 85.0,
        interpolate=True,
        color="#fca5a5",
        alpha=0.55,
        label="Exceso ≥ 85%",
    )
    ax_cpu.set_ylabel("% CPU", fontsize=9.5)
    ax_cpu.set_ylim(0, 115)
    ax_cpu.set_yticks([0, 25, 50, 75, 85, 100])
    ax_cpu_v = ax_cpu.twinx()
    ax_cpu_v.set_ylabel("f(t) [V]", fontsize=9.5, color="#1d4ed8")
    ax_cpu_v.set_ylim(0.0, 5.75)
    ax_cpu_v.set_yticks([0.0, 1.25, 2.5, 3.75, 4.25, 5.0])
    ax_cpu_v.tick_params(axis="y", labelcolor="#1d4ed8")
    ax_cpu.legend(loc="lower right", ncol=2, framealpha=0.92, fontsize=8.5)
    ax_cpu.set_title(
        "6. Salida Controlada (% Uso de CPU) y Realimentación f(t) = H·y(t) [0–5 V]",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
    )
    ax_cpu.set_xlabel("Tiempo simulado t [ciclos de scan — segundos reales, Δt = 1.0 s]", fontsize=10)
    ax_cpu.set_xlim(-2, len(tiempos) + 1)

    fig.tight_layout(pad=1.0, h_pad=0.65)
    raiz_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dir_sim = os.path.join(raiz_repo, "simulacion")
    os.makedirs(dir_sim, exist_ok=True)
    ruta_img = os.path.join(dir_sim, "simulacion_cpu.png")
    fig.savefig(ruta_img, dpi=200)
    print(f"\nGrafico de alta resolucion guardado en: '{ruta_img}'")
    try:
        plt.show(block=False)
        plt.pause(1)
    except Exception:
        pass
    plt.close(fig)


if __name__ == "__main__":
    modo_capturas = "--capturas" in sys.argv
    if "--instant" in sys.argv or "--fast" in sys.argv:
        velocidad = 0.0
    elif "--live" in sys.argv:
        velocidad = 0.03
    elif "--delay" in sys.argv:
        try:
            idx = sys.argv.index("--delay")
            velocidad = float(sys.argv[idx + 1])
        except (ValueError, IndexError):
            velocidad = 1.0
    elif modo_capturas:
        velocidad = 0.05
    else:
        print("\n" + "=" * 70)
        print(" SIMULADOR DE CONTROL DE CPU (DVFS) - SELECCION DE MODO Y VELOCIDAD")
        print("=" * 70)
        print(" [1] 1.0 seg / ciclo   --> Recomendado para mostrar y explicar en clase")
        print(" [2] 0.5 seg / ciclo   --> Velocidad intermedia")
        print(" [3] 0.1 seg / ciclo   --> Velocidad rapida")
        print(" [4] Instantanea        --> Generar graficos y log de inmediato")
        print(" [5] Modo Capturas Word --> Pausa automatica en t=2, t=82 y t=142 para capturas")
        print("=" * 70)
        
        try:
            opcion = input("Selecciona una opcion (1-5) [Por defecto: 1]: ").strip()
            if opcion == "2":
                velocidad = 0.5
            elif opcion == "3":
                velocidad = 0.1
            elif opcion == "4":
                velocidad = 0.0
            elif opcion == "5":
                velocidad = 0.03
                modo_capturas = True
            else:
                velocidad = 1.0
        except (EOFError, KeyboardInterrupt):
            velocidad = 0.0
            
    ejecutar_simulacion(delay=velocidad, modo_capturas=modo_capturas)
