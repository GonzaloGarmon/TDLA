"""
===============================================================================
UNIVERSIDAD TECNOLÓGICA NACIONAL - FACULTAD REGIONAL BUENOS AIRES
CÁTEDRA DE TEORÍA DE CONTROL / TECNOLOGÍAS PARA LA AUTOMATIZACIÓN
Prof. Omar Oscar Civale

TABLERO INTERACTIVO EN TIEMPO REAL CON STREAMLIT (SIMULACIÓN INDEFINIDA)
Simulación de Control de Lazo Cerrado para CPU (DVFS)
Alumnos: Gonzalo Garmon & Mateo Fernandez Cruz
===============================================================================
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time

# Configuración de página
st.set_page_config(
    page_title="Simulador de Control de CPU (DVFS) - UTN FRBA",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Encabezado institucional
st.title("⚡ Control de Lazo Cerrado para Porcentaje de Uso de CPU (DVFS)")
st.caption("UTN FRBA - Cátedra K4521 (Tecnologías para la Automatización / Teoría de Control) | Prof. Omar Oscar Civale")
st.markdown("---")

# =============================================================================
# GESTIÓN DEL ESTADO DE SESIÓN (SESSION STATE)
# =============================================================================
if "sim_running" not in st.session_state:
    st.session_state.sim_running = False

if "sim_history" not in st.session_state:
    st.session_state.sim_history = []

if "sim_t" not in st.session_state:
    st.session_state.sim_t = 0

if "sim_frec" not in st.session_state:
    st.session_state.sim_frec = 2.4

if "sim_int_err" not in st.session_state:
    st.session_state.sim_int_err = 0.0

if "sim_prev_err" not in st.session_state:
    st.session_state.sim_prev_err = 0.0

if "sim_uso_previo" not in st.session_state:
    st.session_state.sim_uso_previo = 75.0

# =============================================================================
# SIDEBAR - PARÁMETROS EN VIVO Y CONFIGURACIÓN DINÁMICA
# =============================================================================
st.sidebar.header("🎛️ Parámetros de Control y Operación")

# 1. Setpoint y márgenes
st.sidebar.subheader("1. Referencia (Setpoint) y Umbrales")
setpoint_cpu = st.sidebar.slider("Setpoint CPU deseado (%)", min_value=40.0, max_value=90.0, value=75.0, step=1.0)
margen_tolerancia = st.sidebar.slider("Banda Muerta / Tolerancia (±%)", min_value=1.0, max_value=10.0, value=5.0, step=0.5)
umbral_critico = st.sidebar.slider("Umbral Crítico de Falla (%)", min_value=80.0, max_value=98.0, value=85.0, step=1.0)

# Mapeo a Voltaje (0V a 5V)
voltaje_max = 5.0
setpoint_volts = (setpoint_cpu / 100.0) * voltaje_max
st.sidebar.info(f"📍 Setpoint en Tensión: **{setpoint_volts:.2f} V** (0V = 0% | 5V = 100%)")

# 2. Parámetros del Controlador PID
st.sidebar.subheader("2. Parámetros PID")
kp = st.sidebar.slider("Ganancia Proporcional (Kp)", min_value=0.0, max_value=2.0, value=0.45, step=0.05)
ki = st.sidebar.slider("Ganancia Integral (Ki)", min_value=0.0, max_value=0.5, value=0.08, step=0.01)
kd = st.sidebar.slider("Ganancia Derivativa (Kd)", min_value=0.0, max_value=1.0, value=0.25, step=0.05)

# 3. Actuador DVFS (Límites Físicos)
st.sidebar.subheader("3. Actuador DVFS (Límites Físicos)")
frec_min = st.sidebar.number_input("Frecuencia Mínima (GHz)", value=1.2, min_value=0.8, max_value=2.0, step=0.1)
frec_base = st.sidebar.number_input("Frecuencia Base (GHz)", value=2.4, min_value=1.5, max_value=3.2, step=0.1)
frec_max = st.sidebar.number_input("Frecuencia Máxima Turbo (GHz)", value=3.6, min_value=2.5, max_value=5.0, step=0.1)

# 4. Perturbaciones Dinámicas (Configuración Temporal y Manual)
st.sidebar.subheader("4. Perturbaciones Dinámicas")

st.sidebar.markdown("**🔥 Inyección Inmediata en Vivo (Manual)**")
dos_en_vivo = st.sidebar.toggle("🚨 Inyectar Ataque DoS AHORA", value=False, help="Inyecta sobrecarga de tráfico de inmediato")
dos_en_vivo_mag = st.sidebar.slider("Magnitud DoS en Vivo (+req/s)", min_value=1000, max_value=8000, value=4500, step=500) if dos_en_vivo else 4500

thermal_en_vivo = st.sidebar.toggle("🌡️ Provocar Falla Térmica AHORA", value=False, help="Eleva la temperatura a zona de Thermal Throttling de inmediato")
thermal_en_vivo_temp = st.sidebar.slider("Temperatura en Vivo (°C)", min_value=80.0, max_value=105.0, value=95.0, step=1.0) if thermal_en_vivo else 95.0

st.sidebar.markdown("**⏱️ Perturbaciones Programadas por Tiempo (t)**")
with st.sidebar.expander("Configurar Ataques DoS Programados", expanded=False):
    dos1_activo = st.checkbox("Activar Ataque DoS 1", value=True)
    c_d1_a, c_d1_b = st.columns(2)
    dos1_inicio = c_d1_a.number_input("Inicio DoS 1 (t seg)", value=80, min_value=0, step=5)
    dos1_duracion = c_d1_b.number_input("Duración DoS 1 (seg)", value=11, min_value=1, step=5)
    dos1_mag = st.slider("Carga DoS 1 (+req/s)", min_value=1000, max_value=8000, value=4500, step=500)

    dos2_activo = st.checkbox("Activar Ataque DoS 2", value=True)
    c_d2_a, c_d2_b = st.columns(2)
    dos2_inicio = c_d2_a.number_input("Inicio DoS 2 (t seg)", value=200, min_value=0, step=5)
    dos2_duracion = c_d2_b.number_input("Duración DoS 2 (seg)", value=11, min_value=1, step=5)
    dos2_mag = st.slider("Carga DoS 2 (+req/s)", min_value=1000, max_value=8000, value=4600, step=500)

with st.sidebar.expander("Configurar Falla Térmica Programada", expanded=False):
    thermal_prog_activo = st.checkbox("Activar Falla Térmica Programada", value=True)
    c_th_a, c_th_b = st.columns(2)
    thermal_prog_inicio = c_th_a.number_input("Inicio Térmica (t seg)", value=140, min_value=0, step=5)
    thermal_prog_duracion = c_th_b.number_input("Duración Térmica (seg)", value=21, min_value=1, step=5)
    thermal_prog_temp = st.slider("Temp Falla Programada (°C)", min_value=80.0, max_value=105.0, value=95.0, step=1.0)

# 5. Ajustes de Renderizado y Ventana Temporal
st.sidebar.subheader("5. Configuración de Visualización")
ventana_opcion = st.sidebar.selectbox(
    "Ventana visible del gráfico",
    options=["Últimos 100 seg", "Últimos 200 seg", "Últimos 300 seg", "Todo el historial"],
    index=0
)
ventana_segundos = {
    "Últimos 100 seg": 100,
    "Últimos 200 seg": 200,
    "Últimos 300 seg": 300,
    "Todo el historial": 0
}[ventana_opcion]

velocidad_animacion = st.sidebar.slider("Velocidad de simulación (pausa en seg)", min_value=0.01, max_value=0.30, value=0.04, step=0.01)
frecuencia_refresco = st.sidebar.slider("Refrescar gráfico cada N segundos de simulación", min_value=1, max_value=10, value=2, step=1)

# =============================================================================
# MODELO FÍSICO Y MOTOR MATEMÁTICO DE SIMULACIÓN
# =============================================================================
FACTOR_CAPACIDAD_GHZ = 2500.0  # Req/seg por cada GHz al 100% de CPU
TAU_PLANTA = 4.0               # Constante de inercia de la planta Gp(s) = K / (tau*s + 1)
A_ZOH = float(np.exp(-1.0 / TAU_PLANTA))  # Factor de discretización ZOH: a = e^(-T/tau)

def run_step(t, frec_actual, int_err, prev_err, uso_previo):
    # 1. Tráfico y Perturbaciones de Demanda (DoS)
    req_base = np.random.uniform(4100, 4800)
    req_extra = 0.0
    es_dos = False
    
    if dos_en_vivo:
        es_dos = True
        req_extra = max(req_extra, float(dos_en_vivo_mag))
        
    if dos1_activo and (dos1_inicio <= t < dos1_inicio + dos1_duracion):
        es_dos = True
        req_extra = max(req_extra, float(dos1_mag))
        
    if dos2_activo and (dos2_inicio <= t < dos2_inicio + dos2_duracion):
        es_dos = True
        req_extra = max(req_extra, float(dos2_mag))
        
    req = req_base + req_extra

    # 2. Temperatura y Falla Térmica
    temp_override = None
    es_thermal = False
    
    if thermal_en_vivo:
        es_thermal = True
        temp_override = float(thermal_en_vivo_temp)
        
    if thermal_prog_activo and (thermal_prog_inicio <= t < thermal_prog_inicio + thermal_prog_duracion):
        es_thermal = True
        temp_override = max(temp_override or 0.0, float(thermal_prog_temp))
        
    if es_thermal:
        temp = (temp_override or 95.0) + np.random.uniform(-0.5, 1.0)
    else:
        temp = 40.0 + np.random.uniform(-1.5, 1.5)

    # 3. Capacidad de Planta y Thermal Throttling de Hardware (PROCHOT#)
    capacidad = frec_actual * FACTOR_CAPACIDAD_GHZ
    throttling = False
    if temp >= 90.0:
        capacidad *= 0.60  # Reducción al 60% por seguridad del procesador
        throttling = True

    # 4. Dinámica de la Planta: Retenedor de Orden Cero (ZOH)
    uso_estatico = min(100.0, (req / capacidad) * 100.0)
    uso = (A_ZOH * uso_previo) + ((1.0 - A_ZOH) * uso_estatico)
    volts = (uso / 100.0) * voltaje_max

    # 5. Punto Suma: e(t) = Medición - Setpoint
    err = uso - setpoint_cpu

    # 6. Controlador PID con Banda Muerta
    if abs(err) <= margen_tolerancia:
        accion_p = 0.0
        accion_d = 0.0
        int_err *= 0.98  # Estabilización suave
        salida_pid = 0.0
        estado = "NORMAL (BANDA MUERTA)"
    else:
        int_err = np.clip(int_err + err, -25.0, 25.0)
        derivada = err - prev_err

        accion_p = kp * (err / 100.0)
        accion_i = ki * (int_err / 100.0)
        accion_d = kd * (derivada / 100.0)

        salida_pid = accion_p + accion_i + accion_d

        if err > 0:
            estado = "ALERTA SOBRECARGA" if not throttling else "CRÍTICO (THROTTLING)"
        else:
            estado = "SUBUTILIZADO (AHORRO)"

    # 7. Actuador DVFS
    nueva_frec = frec_actual + salida_pid
    lim_sup = frec_max if not throttling else 2.6
    nueva_frec = round(np.clip(nueva_frec, frec_min, lim_sup), 2)

    return {
        "tiempo": t,
        "cpu_usage": uso,
        "volts": volts,
        "frecuencia": nueva_frec,
        "peticiones": req,
        "temperatura": temp,
        "error": err,
        "salida_pid": salida_pid,
        "estado": estado,
        "int_err": int_err,
        "prev_err": err,
        "throttling": throttling,
        "es_dos": es_dos
    }

# =============================================================================
# CONTROLES PRINCIPALES DE EJECUCIÓN (TOP BAR)
# =============================================================================
col_btn1, col_btn2, col_btn3, col_btn4, col_status = st.columns([1.3, 1.0, 1.3, 1.5, 2.2])

with col_btn1:
    if st.button("▶️ Iniciar / Reanudar", type="primary", use_container_width=True):
        st.session_state.sim_running = True

with col_btn2:
    if st.button("⏸️ Pausar", use_container_width=True):
        st.session_state.sim_running = False

with col_btn3:
    if st.button("🔄 Reiniciar (t = 0)", use_container_width=True):
        st.session_state.sim_running = False
        st.session_state.sim_history = []
        st.session_state.sim_t = 0
        st.session_state.sim_frec = frec_base
        st.session_state.sim_int_err = 0.0
        st.session_state.sim_prev_err = 0.0
        st.session_state.sim_uso_previo = setpoint_cpu
        st.rerun()

with col_btn4:
    if st.button("⚡ Ejecutar Lote (300 s)", use_container_width=True):
        st.session_state.sim_running = False
        st.session_state.sim_history = []
        st.session_state.sim_t = 0
        f_act = frec_base
        i_err = 0.0
        p_err = 0.0
        u_prev = setpoint_cpu
        for t_step in range(300):
            s_data = run_step(t_step, f_act, i_err, p_err, u_prev)
            st.session_state.sim_history.append(s_data)
            f_act = s_data["frecuencia"]
            i_err = s_data["int_err"]
            p_err = s_data["prev_err"]
            u_prev = s_data["cpu_usage"]
        st.session_state.sim_t = 300
        st.session_state.sim_frec = f_act
        st.session_state.sim_int_err = i_err
        st.session_state.sim_prev_err = p_err
        st.session_state.sim_uso_previo = u_prev
        st.rerun()

with col_status:
    if st.session_state.sim_running:
        st.success("🟢 **SIMULACIÓN EN VIVO ACTIVA (Indefinida)**")
    elif len(st.session_state.sim_history) > 0:
        st.warning(f"⏸️ **SIMULACIÓN PAUSADA** en t = {st.session_state.sim_t} seg")
    else:
        st.info("⚪ **LISTO PARA INICIAR**")

# =============================================================================
# PANEL DE KPIS Y TELEMETRÍA EN TIEMPO REAL
# =============================================================================
kpi_c1, kpi_c2, kpi_c3, kpi_c4, kpi_c5, kpi_c6 = st.columns(6)
kpi_tiempo = kpi_c1.empty()
kpi_cpu = kpi_c2.empty()
kpi_volt = kpi_c3.empty()
kpi_frec = kpi_c4.empty()
kpi_temp = kpi_c5.empty()
kpi_estado = kpi_c6.empty()

# Contenedores para gráficos y logs
chart_container = st.empty()
log_expander = st.expander("📋 Tablero de Control de Eventos Segundo a Segundo", expanded=True)
log_container = log_expander.empty()

# Función de renderizado de gráficos de alta fidelidad
def render_plots(df):
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))
    fig.patch.set_facecolor('#0E1117')
    for ax in axes:
        ax.set_facecolor('#1E2530')
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        ax.grid(True, linestyle='--', alpha=0.3, color='gray')

    # Gráfico 1: Variable Controlada (% Uso de CPU)
    ax1 = axes[0]
    ax1.plot(df['tiempo'], df['cpu_usage'], label='% Uso de CPU (ZOH)', color='#38bdf8', linewidth=1.8)
    ax1.axhline(y=setpoint_cpu, color='#ef4444', linestyle='--', linewidth=2.0, label=f'Setpoint ({setpoint_cpu}%)')
    ax1.axhline(y=setpoint_cpu + margen_tolerancia, color='#f59e0b', linestyle=':', label=f'Banda Sup (+{margen_tolerancia}%)')
    ax1.axhline(y=setpoint_cpu - margen_tolerancia, color='#f59e0b', linestyle=':', label=f'Banda Inf (-{margen_tolerancia}%)')
    ax1.axhline(y=umbral_critico, color='#b91c1c', linestyle='-.', label=f'Umbral Crítico ({umbral_critico}%)')
    ax1.set_ylabel('% CPU')
    ax1.set_ylim(25, 105)
    ax1.legend(loc='upper right', facecolor='#1E2530', edgecolor='gray', labelcolor='white')
    ax1.set_title(f'Variable Controlada: Uso de CPU (%) | Ventana actual: {len(df)} segundos', fontweight='bold')

    # Gráfico 2: Perturbaciones del Sistema
    ax2 = axes[1]
    ax2.plot(df['tiempo'], df['peticiones'], label='Peticiones / seg (Demanda Externa)', color='#a855f7', linewidth=1.5)
    ax2.set_ylabel('Req / seg', color='#c084fc')
    ax2.tick_params(axis='y', labelcolor='#c084fc')
    ax2.legend(loc='upper left', facecolor='#1E2530', edgecolor='gray', labelcolor='white')

    ax2_twin = ax2.twinx()
    ax2_twin.plot(df['tiempo'], df['temperatura'], label='Temp Silicio (°C)', color='#f43f5e', linewidth=1.5, alpha=0.85)
    ax2_twin.axhline(y=90.0, color='#991b1b', linestyle='--', label='Límite Térmico PROCHOT# (90°C)')
    ax2_twin.set_ylabel('Temp (°C)', color='#fb7185')
    ax2_twin.tick_params(axis='y', labelcolor='#fb7185')
    ax2_twin.set_ylim(30, 110)
    ax2_twin.legend(loc='upper right', facecolor='#1E2530', edgecolor='gray', labelcolor='white')
    ax2.set_title('Perturbaciones del Sistema: Carga Externa (DoS) e Interna (Temperatura)', fontweight='bold')

    # Gráfico 3: Actuación del Controlador (DVFS)
    ax3 = axes[2]
    ax3.step(df['tiempo'], df['frecuencia'], label='Frecuencia CPU (DVFS)', color='#10b981', linewidth=2.0, where='post')
    ax3.axhline(y=frec_max, color='#34d399', linestyle=':', label=f'Máx Turbo ({frec_max} GHz)')
    ax3.axhline(y=frec_min, color='#9ca3af', linestyle=':', label=f'Mín ({frec_min} GHz)')
    ax3.set_xlabel('Tiempo (ciclos de scan - segundos)')
    ax3.set_ylabel('Frecuencia (GHz)')
    ax3.set_ylim(frec_min - 0.3, frec_max + 0.5)
    ax3.legend(loc='upper right', facecolor='#1E2530', edgecolor='gray', labelcolor='white')
    ax3.set_title('Señal de Actuación: Frecuencia de Reloj del Procesador (GHz)', fontweight='bold')

    plt.tight_layout()
    return fig

# =============================================================================
# BUCLE DE EJECUCIÓN (REAL-TIME INDEFINIDO O RENDER ESTÁTICO)
# =============================================================================
if st.session_state.sim_running:
    # Bucle continuo e indefinido hasta que el usuario pause o reinicie
    while st.session_state.sim_running:
        t = st.session_state.sim_t
        step_data = run_step(
            t,
            st.session_state.sim_frec,
            st.session_state.sim_int_err,
            st.session_state.sim_prev_err,
            st.session_state.sim_uso_previo
        )
        st.session_state.sim_history.append(step_data)
        st.session_state.sim_t += 1
        st.session_state.sim_frec = step_data["frecuencia"]
        st.session_state.sim_int_err = step_data["int_err"]
        st.session_state.sim_prev_err = step_data["prev_err"]
        st.session_state.sim_uso_previo = step_data["cpu_usage"]

        # Actualizar KPIs en cada segundo
        kpi_tiempo.metric("Tiempo Scan", f"{t} s", "En vivo ⚡")
        kpi_cpu.metric("CPU Actual", f"{step_data['cpu_usage']:.1f}%", f"{step_data['error']:+.1f}%")
        kpi_volt.metric("Voltaje Medido", f"{step_data['volts']:.2f} V", f"Ref: {setpoint_volts:.2f} V")
        kpi_frec.metric("Frecuencia DVFS", f"{step_data['frecuencia']:.2f} GHz", f"u(t): {step_data['salida_pid']:+.2f}")
        kpi_temp.metric("Temperatura", f"{step_data['temperatura']:.1f} °C", "Normal" if step_data['temperatura'] < 90 else "THROTTLING!")
        kpi_estado.metric("Estado Lazo", step_data['estado'])

        # Refrescar gráficos y tabla de logs
        if t % frecuencia_refresco == 0:
            df_full = pd.DataFrame(st.session_state.sim_history)
            df_plot = df_full.tail(ventana_segundos) if ventana_segundos > 0 else df_full
            fig = render_plots(df_plot)
            chart_container.pyplot(fig)
            plt.close(fig)

            recent_logs = df_full.tail(10)[
                ['tiempo', 'cpu_usage', 'volts', 'error', 'peticiones', 'temperatura', 'frecuencia', 'salida_pid', 'estado']
            ]
            log_container.dataframe(recent_logs, use_container_width=True)

        if velocidad_animacion > 0:
            time.sleep(velocidad_animacion)
else:
    # Estado pausado o estático: mostrar datos actuales
    if len(st.session_state.sim_history) > 0:
        ultimo = st.session_state.sim_history[-1]
        kpi_tiempo.metric("Tiempo Scan", f"{ultimo['tiempo']} s", "Pausado ⏸️")
        kpi_cpu.metric("CPU Final", f"{ultimo['cpu_usage']:.1f}%", f"{ultimo['error']:+.1f}%")
        kpi_volt.metric("Voltaje", f"{ultimo['volts']:.2f} V", f"Ref: {setpoint_volts:.2f} V")
        kpi_frec.metric("Frecuencia", f"{ultimo['frecuencia']:.2f} GHz", f"u(t): {ultimo['salida_pid']:+.2f}")
        kpi_temp.metric("Temperatura", f"{ultimo['temperatura']:.1f} °C", "Normal" if ultimo['temperatura'] < 90 else "THROTTLING!")
        kpi_estado.metric("Estado Lazo", ultimo['estado'])

        df_full = pd.DataFrame(st.session_state.sim_history)
        df_plot = df_full.tail(ventana_segundos) if ventana_segundos > 0 else df_full
        fig = render_plots(df_plot)
        chart_container.pyplot(fig)
        plt.close(fig)

        log_container.dataframe(
            df_full.tail(20)[['tiempo', 'cpu_usage', 'volts', 'error', 'peticiones', 'temperatura', 'frecuencia', 'salida_pid', 'estado']],
            use_container_width=True
        )
    else:
        chart_container.info("💡 **Presiona ▶️ 'Iniciar / Reanudar'** para comenzar la simulación continua o **⚡ 'Ejecutar Lote (300 s)'** para generar un ciclo completo de inmediato.")

# =============================================================================
# EXPORTACIÓN DE RESULTADOS
# =============================================================================
if len(st.session_state.sim_history) > 0:
    st.markdown("---")
    st.markdown("### 💾 Exportación de Datos Registrados")
    df_export = pd.DataFrame(st.session_state.sim_history)
    col_d1, col_d2 = st.columns(2)

    col_d1.download_button(
        label=f"📥 Descargar Historial Completo ({len(df_export)} puntos - CSV)",
        data=df_export.to_csv(index=False),
        file_name=f"simulacion_cpu_control_t{st.session_state.sim_t}.csv",
        mime="text/csv",
        use_container_width=True
    )

    log_txt = "\n".join([
        f"[Seg {row.tiempo:04d}] | CPU: {row.cpu_usage:5.1f}% ({row.volts:4.2f}V) | Error: {row.error:+5.1f}% | "
        f"Req: {int(row.peticiones):5d} req/s | Temp: {row.temperatura:4.1f}°C | DVFS: {row.frecuencia:4.2f} GHz | "
        f"u(t): {row.salida_pid:+5.3f} | [{row.estado}]"
        for row in df_export.itertuples()
    ])

    col_d2.download_button(
        label=f"📄 Descargar Tablero de Control Completo ({len(df_export)} líneas - TXT)",
        data=log_txt,
        file_name=f"tablero_control_cpu_t{st.session_state.sim_t}.txt",
        mime="text/plain",
        use_container_width=True
    )
