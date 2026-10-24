"""
===============================================================================
UNIVERSIDAD TECNOLÓGICA NACIONAL - FACULTAD REGIONAL BUENOS AIRES
CÁTEDRA DE TEORÍA DE CONTROL / TECNOLOGÍAS PARA LA AUTOMATIZACIÓN
Prof. Omar Oscar Civale

TABLERO INTERACTIVO EN TIEMPO REAL CON STREAMLIT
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

# Título y encabezado institucional
st.title("⚡ Control de Lazo Cerrado para Porcentaje de Uso de CPU (DVFS)")
st.caption("UTN FRBA - Teoría de Control / Tecnologías para la Automatización | Prof. Omar Oscar Civale")
st.markdown("---")

# =============================================================================
# SIDEBAR - CONFIGURACIÓN DE PARÁMETROS EN VIVO
# =============================================================================
st.sidebar.header("🎛️ Parámetros de Control y Operación")

# 1. Setpoint y márgenes
st.sidebar.subheader("1. Referencia (Setpoint) y Umbrales")
setpoint_cpu = st.sidebar.slider("Setpoint CPU deseado (%)", min_value=40.0, max_value=90.0, value=75.0, step=1.0)
margen_tolerancia = st.sidebar.slider("Banda Muerta / Margen de Tolerancia (±%)", min_value=1.0, max_value=10.0, value=5.0, step=0.5)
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

# 3. Actuador DVFS
st.sidebar.subheader("3. Actuador DVFS (Límites Físicos)")
frec_min = st.sidebar.number_input("Frecuencia Mínima (GHz)", value=1.2, min_value=0.8, max_value=2.0, step=0.1)
frec_base = st.sidebar.number_input("Frecuencia Base (GHz)", value=2.4, min_value=1.5, max_value=3.2, step=0.1)
frec_max = st.sidebar.number_input("Frecuencia Máxima Turbo (GHz)", value=3.6, min_value=2.5, max_value=5.0, step=0.1)

# 4. Inyección de Perturbaciones
st.sidebar.subheader("4. Perturbaciones Dinámicas")
dos_activo = st.sidebar.checkbox("Inyectar Ataques DoS (t=80..90 y t=200..210)", value=True)
dos_magnitud = st.sidebar.slider("Magnitud del ataque DoS (+req/s)", min_value=2000, max_value=8000, value=4500, step=500) if dos_activo else 0

thermal_activo = st.sidebar.checkbox("Inyectar Falla Térmica (t=140..160)", value=True)
thermal_temp = st.sidebar.slider("Temperatura durante falla (°C)", min_value=80.0, max_value=105.0, value=95.0, step=1.0) if thermal_activo else 40.0

# 5. Modo de Simulación
st.sidebar.subheader("5. Modo de Ejecución")
modo_realtime = st.sidebar.toggle("Animación en Tiempo Real", value=False)
velocidad_animacion = st.sidebar.slider("Velocidad de refresco (seg)", min_value=0.01, max_value=0.20, value=0.03, step=0.01) if modo_realtime else 0.0

btn_iniciar = st.sidebar.button("🚀 Iniciar / Reiniciar Simulación", use_container_width=True)

# =============================================================================
# MODELO FÍSICO Y MOTOR DE SIMULACIÓN
# =============================================================================
TIEMPO_TOTAL = 300
FACTOR_CAPACIDAD_GHZ = 2500.0  # Req/seg por cada GHz al 100% de CPU
TAU_PLANTA = 4.0              # Constante de inercia de la planta (segundos)
A_ZOH = float(np.exp(-1.0 / TAU_PLANTA))  # Factor de discretización ZOH: a = e^(-T/tau)

def run_step(t, frec_actual, int_err, prev_err, uso_previo):
    # Generar carga externa
    req = np.random.uniform(4100, 4800)
    if dos_activo:
        if (80 <= t <= 90) or (200 <= t <= 210):
            req += dos_magnitud
            
    # Generar temperatura interna
    if thermal_activo and (140 <= t <= 160):
        temp = thermal_temp + np.random.uniform(-0.5, 1.0)
    else:
        temp = 40.0 + np.random.uniform(-1.5, 1.5)
        
    # Capacidad de la Planta y efecto Thermal Throttling
    capacidad = frec_actual * FACTOR_CAPACIDAD_GHZ
    throttling = False
    if temp >= 90.0:
        capacidad *= 0.60  # Reducción al 60% por seguridad del procesador
        throttling = True
        
    # 1. Uso estático instantáneo
    uso_estatico = min(100.0, (req / capacidad) * 100.0)
    
    # 2. Retardo dinámico de la Planta (Retenedor de Orden Cero ZOH sobre Gp(s) = K / (tau*s + 1))
    uso = (A_ZOH * uso_previo) + ((1.0 - A_ZOH) * uso_estatico)
    volts = (uso / 100.0) * voltaje_max
    
    # Error: e(t) = Medición - Setpoint
    err = uso - setpoint_cpu
    
    # Controlador PID con banda muerta
    if abs(err) <= margen_tolerancia:
        accion_p = 0.0
        accion_d = 0.0
        int_err *= 0.98  # Leve amortiguamiento
        salida_pid = 0.0
        estado = "NORMAL"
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
            
    # Actuador DVFS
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
        "throttling": throttling
    }

# =============================================================================
# CONTENEDOR PRINCIPAL Y VISUALIZACIÓN
# =============================================================================
# Métricas principales en la parte superior
kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(5)
kpi_cpu = kpi_col1.empty()
kpi_volt = kpi_col2.empty()
kpi_frec = kpi_col3.empty()
kpi_temp = kpi_col4.empty()
kpi_estado = kpi_col5.empty()

# Contenedores de gráficos y logs
chart_container = st.empty()
log_expander = st.expander("📋 Tablero de Control / Log de Eventos Segundo a Segundo", expanded=True)
log_container = log_expander.empty()

# Función de renderizado de gráficos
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

    # Gráfico 1: % CPU y Setpoint
    ax1 = axes[0]
    ax1.plot(df['tiempo'], df['cpu_usage'], label='% Uso de CPU', color='#38bdf8', linewidth=1.8)
    ax1.axhline(y=setpoint_cpu, color='#ef4444', linestyle='--', linewidth=2.0, label=f'Setpoint ({setpoint_cpu}%)')
    ax1.axhline(y=setpoint_cpu + margen_tolerancia, color='#f59e0b', linestyle=':', label='Banda Sup')
    ax1.axhline(y=setpoint_cpu - margen_tolerancia, color='#f59e0b', linestyle=':', label='Banda Inf')
    ax1.axhline(y=umbral_critico, color='#b91c1c', linestyle='-.', label='Umbral Crítico')
    ax1.set_ylabel('% CPU')
    ax1.set_ylim(25, 105)
    ax1.legend(loc='upper right', facecolor='#1E2530', edgecolor='gray', labelcolor='white')
    ax1.set_title('Variable Controlada: Uso de CPU (%) con Zonas de Control', fontweight='bold')

    # Gráfico 2: Perturbaciones
    ax2 = axes[1]
    ax2.plot(df['tiempo'], df['peticiones'], label='Peticiones / seg (DoS)', color='#a855f7', linewidth=1.5)
    ax2.set_ylabel('Req / seg', color='#c084fc')
    ax2.tick_params(axis='y', labelcolor='#c084fc')
    ax2.legend(loc='upper left', facecolor='#1E2530', edgecolor='gray', labelcolor='white')

    ax2_twin = ax2.twinx()
    ax2_twin.plot(df['tiempo'], df['temperatura'], label='Temp Silicio (°C)', color='#f43f5e', linewidth=1.5, alpha=0.85)
    ax2_twin.axhline(y=90.0, color='#991b1b', linestyle='--', label='Límite Térmico (90°C)')
    ax2_twin.set_ylabel('Temp (°C)', color='#fb7185')
    ax2_twin.tick_params(axis='y', labelcolor='#fb7185')
    ax2_twin.set_ylim(30, 110)
    ax2_twin.legend(loc='upper right', facecolor='#1E2530', edgecolor='gray', labelcolor='white')
    ax2.set_title('Perturbaciones Externas (Peticiones) e Internas (Temperatura)', fontweight='bold')

    # Gráfico 3: Actuación DVFS
    ax3 = axes[2]
    ax3.step(df['tiempo'], df['frecuencia'], label='Frecuencia CPU (DVFS)', color='#10b981', linewidth=2.0, where='post')
    ax3.axhline(y=frec_max, color='#34d399', linestyle=':', label=f'Max ({frec_max} GHz)')
    ax3.axhline(y=frec_min, color='#9ca3af', linestyle=':', label=f'Min ({frec_min} GHz)')
    ax3.set_xlabel('Tiempo (ciclos de scan - segundos)')
    ax3.set_ylabel('Frecuencia (GHz)')
    ax3.set_ylim(frec_min - 0.3, frec_max + 0.5)
    ax3.legend(loc='upper right', facecolor='#1E2530', edgecolor='gray', labelcolor='white')
    ax3.set_title('Señal de Actuación: Frecuencia de Reloj del Procesador (GHz)', fontweight='bold')

    plt.tight_layout()
    return fig

# =============================================================================
# EJECUCIÓN
# =============================================================================
historial = []
frec_actual = frec_base
int_err = 0.0
prev_err = 0.0
uso_previo = setpoint_cpu

if modo_realtime:
    progress_bar = st.progress(0)
    for t in range(TIEMPO_TOTAL):
        step_data = run_step(t, frec_actual, int_err, prev_err, uso_previo)
        frec_actual = step_data["frecuencia"]
        int_err = step_data["int_err"]
        prev_err = step_data["prev_err"]
        uso_previo = step_data["cpu_usage"]
        historial.append(step_data)

        # Actualizar KPIs
        kpi_cpu.metric("CPU Actual", f"{step_data['cpu_usage']:.1f}%", f"{step_data['error']:+.1f}%")
        kpi_volt.metric("Voltaje Medido", f"{step_data['volts']:.2f} V", f"Ref: {setpoint_volts:.2f} V")
        kpi_frec.metric("Frecuencia DVFS", f"{step_data['frecuencia']:.2f} GHz", f"u(t): {step_data['salida_pid']:+.2f}")
        kpi_temp.metric("Temperatura", f"{step_data['temperatura']:.1f} °C", "Normal" if step_data['temperatura'] < 90 else "THROTTLING!")
        kpi_estado.metric("Estado Lazo", step_data['estado'])

        # Refrescar gráficos cada 10 segundos para fluidez
        if t % 10 == 0 or t == TIEMPO_TOTAL - 1:
            df_temp = pd.DataFrame(historial)
            fig = render_plots(df_temp)
            chart_container.pyplot(fig)
            plt.close(fig)
            progress_bar.progress((t + 1) / TIEMPO_TOTAL)

            # Mostrar últimas líneas de log
            recent_logs = df_temp.tail(10)[['tiempo', 'cpu_usage', 'volts', 'error', 'peticiones', 'temperatura', 'frecuencia', 'estado']]
            log_container.dataframe(recent_logs, use_container_width=True)

        if velocidad_animacion > 0:
            time.sleep(velocidad_animacion)
else:
    # Modo instantáneo
    for t in range(TIEMPO_TOTAL):
        step_data = run_step(t, frec_actual, int_err, prev_err, uso_previo)
        frec_actual = step_data["frecuencia"]
        int_err = step_data["int_err"]
        prev_err = step_data["prev_err"]
        uso_previo = step_data["cpu_usage"]
        historial.append(step_data)

    df_final = pd.DataFrame(historial)
    
    ultimo = historial[-1]
    kpi_cpu.metric("CPU Promedio", f"{df_final['cpu_usage'].mean():.1f}%", f"Final: {ultimo['cpu_usage']:.1f}%")
    kpi_volt.metric("Voltaje Setpoint", f"{setpoint_volts:.2f} V", f"Final: {ultimo['volts']:.2f} V")
    kpi_frec.metric("Frecuencia Final", f"{ultimo['frecuencia']:.2f} GHz", f"Rango: [{frec_min} - {frec_max}]")
    kpi_temp.metric("Pico de Temp", f"{df_final['temperatura'].max():.1f} °C", "Máximo registrado")
    kpi_estado.metric("Estado Final", ultimo['estado'])

    fig = render_plots(df_final)
    chart_container.pyplot(fig)
    plt.close(fig)

    log_container.dataframe(df_final[['tiempo', 'cpu_usage', 'volts', 'error', 'peticiones', 'temperatura', 'frecuencia', 'salida_pid', 'estado']], use_container_width=True)

# Descarga de resultados
st.markdown("### 💾 Exportación de Datos para el Informe")
col_down1, col_down2 = st.columns(2)
df_export = pd.DataFrame(historial)

col_down1.download_button(
    label="📥 Descargar Historial Completo (CSV)",
    data=df_export.to_csv(index=False),
    file_name="simulacion_cpu_control.csv",
    mime="text/csv",
    use_container_width=True
)

# Generar log de texto
log_text = "\n".join([
    f"[Seg {row.tiempo:03d}] | CPU: {row.cpu_usage:5.1f}% ({row.volts:4.2f}V) | Error: {row.error:+5.1f}% | "
    f"Req: {int(row.peticiones):4d} req/s | Temp: {row.temperatura:4.1f}°C | DVFS: {row.frecuencia:4.2f} GHz | "
    f"u(t): {row.salida_pid:+5.3f} | [{row.estado}]"
    for row in df_export.itertuples()
])

col_down2.download_button(
    label="📄 Descargar Tablero de Control Completo (TXT)",
    data=log_text,
    file_name="tablero_control_cpu.txt",
    mime="text/plain",
    use_container_width=True
)
