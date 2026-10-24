"""
===============================================================================
UNIVERSIDAD TECNOLÓGICA NACIONAL - FACULTAD REGIONAL BUENOS AIRES
CÁTEDRA DE TEORÍA DE CONTROL / TECNOLOGÍAS PARA LA AUTOMATIZACIÓN
Prof. Omar Oscar Civale

PROYECTO: Sistema de Control de Lazo Cerrado para Administración de CPU (DVFS)
INTEGRANTES:
- Garmon, Gonzalo Gabriel (Legajo: 175.613-8)
- Fernandez Cruz, Mateo (Legajo: 209.986-0)

SCRIPT DE SIMULACIÓN Y TABLERO DE CONTROL EN CONSOLA
===============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt
import time
import sys
import os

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
TAU_PLANTA = 4.0               # Constante de tiempo del proceso (inercia térmica, colas de buffers del SO)
A_ZOH = float(np.exp(-TIEMPO_SCAN / TAU_PLANTA))  # Factor de retención de orden cero (ZOH): a = e^(-T/tau)

# Parámetros del Controlador PID
# Se sintonizan para responder rápidamente a picos sin generar oscilaciones inestables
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
def calcular_carga_trafico(t: int) -> float:
    """
    Genera el flujo estocástico de peticiones entrantes.
    Incluye tráfico base y perturbaciones externas (Ataques DoS).
    """
    # Tráfico base estocástico alrededor de 4500 peticiones/segundo
    carga = np.random.uniform(4100, 4800)
    
    # PERTURBACIÓN EXTERNA 1: Ataque DoS de alta intensidad (Pico 1)
    if 80 <= t <= 90:
        carga += 4500.0  # Sube a ~9000 req/s
        
    # PERTURBACIÓN EXTERNA 2: Ataque DoS de alta intensidad (Pico 2)
    elif 200 <= t <= 210:
        carga += 4600.0  # Sube a ~9200 req/s
        
    return carga


def calcular_temperatura(t: int) -> float:
    """
    Genera la señal de temperatura del encapsulado del procesador.
    Simula fallas de refrigeración interna (Thermal Throttling).
    """
    # PERTURBACIÓN INTERNA: Falla en bomba líquida / ventilador del rack
    if 140 <= t <= 160:
        return 95.0 + np.random.uniform(-0.5, 1.5)
    else:
        return TEMP_NORMAL + np.random.uniform(-1.5, 1.5)


def transductor_cpu_a_voltaje(porcentaje_cpu: float) -> float:
    """
    Modelo del transductor de realimentación (H):
    Convierte porcentaje digital de uso de CPU a nivel analógico de voltaje [0V a 5V].
    """
    return (porcentaje_cpu / 100.0) * VOLTAJE_MAXIMO


# =============================================================================
# 3. EJECUCIÓN PRINCIPAL DE LA SIMULACIÓN CON REGISTRO SEGUNDO A SEGUNDO
# =============================================================================
def ejecutar_simulacion(interactive_log: bool = False, delay: float = 0.0):
    """
    Ejecuta el lazo cerrado de control durante TIEMPO_TOTAL segundos.
    Registra cada ciclo de scan en consola y en un archivo de log.
    """
    # Vectores para almacenamiento histórico
    tiempos = np.arange(TIEMPO_TOTAL)
    cpu_usage = np.zeros(TIEMPO_TOTAL)
    voltaje_medido = np.zeros(TIEMPO_TOTAL)
    frecuencia_cpu = np.zeros(TIEMPO_TOTAL)
    peticiones = np.zeros(TIEMPO_TOTAL)
    temperatura = np.zeros(TIEMPO_TOTAL)
    errores_pct = np.zeros(TIEMPO_TOTAL)
    señal_control = np.zeros(TIEMPO_TOTAL)
    
    # Variables de estado del controlador PID
    integral_error = 0.0
    error_previo = 0.0
    frecuencia_actual = FREC_BASE
    uso_previo = SETPOINT_CPU_PCT
    
    logs_output = []
    
    header = (
        "=" * 90 + "\n"
        " TABLERO DE CONTROL - SIMULACIÓN DE LAZO CERRADO DE CPU (DVFS)\n"
        f" Setpoint: {SETPOINT_CPU_PCT:.1f}% ({SETPOINT_VOLTS:.2f} V) | "
        f"Banda muerta: ±{MARGEN_TOLERANCIA_PCT:.1f}% | Kp={KP}, Ki={KI}, Kd={KD}\n"
        + "=" * 90
    )
    print(header)
    logs_output.append(header)
    
    for t in range(TIEMPO_TOTAL):
        # 1. Simulación del entorno y perturbaciones
        peticiones[t] = calcular_carga_trafico(t)
        temperatura[t] = calcular_temperatura(t)
        
        # 2. Planta: Capacidad de procesamiento basada en frecuencia actual
        capacidad_maxima = frecuencia_actual * FACTOR_CAPACIDAD_GHZ
        
        # Efecto físico del Thermal Throttling
        throttling_activo = False
        if temperatura[t] >= LIMITE_TERMICO:
            capacidad_maxima *= DEGRADACION_THROTTLING
            throttling_activo = True
            
        # 1. Cálculo de uso estático/ideal de CPU (%)
        uso_estatico = min(100.0, (peticiones[t] / capacidad_maxima) * 100.0)
        
        # 2. Dinámica de la Planta: Retenedor de Orden Cero (ZOH) sobre Gp(s) = K / (tau*s + 1)
        uso_actual = (A_ZOH * uso_previo) + ((1.0 - A_ZOH) * uso_estatico)
        uso_previo = uso_actual
            
        cpu_usage[t] = uso_actual
        voltaje_medido[t] = transductor_cpu_a_voltaje(uso_actual)
        
        # 3. Punto Suma y Señal de Error: e(t) = Medición - Setpoint
        # Un error positivo indica sobrecarga (requiere aumentar GHz).
        # Un error negativo indica subutilización (permite bajar GHz para ahorrar energía).
        error = uso_actual - SETPOINT_CPU_PCT
        errores_pct[t] = error
        
        # 4. Controlador PID Digital con Banda Muerta
        if abs(error) <= MARGEN_TOLERANCIA_PCT:
            # Zona de normalidad: Banda muerta para evitar fatiga de conmutación (chattering)
            accion_p = 0.0
            accion_d = 0.0
            # Mantenemos integral estable o leve decaimiento
            integral_error *= 0.98
            salida_pid = 0.0
            estado = "NORMAL"
        else:
            # Zona de corrección activa
            integral_error += error * TIEMPO_SCAN
            # Anti-windup para evitar saturación de la rama integral
            integral_error = np.clip(integral_error, -25.0, 25.0)
            
            derivada = (error - error_previo) / TIEMPO_SCAN
            
            accion_p = KP * (error / 100.0)
            accion_i = KI * (integral_error / 100.0)
            accion_d = KD * (derivada / 100.0)
            
            salida_pid = accion_p + accion_i + accion_d
            
            if error > 0:
                estado = "ALERTA SOBRECARGA" if not throttling_activo else "CRÍTICO (THROTTLING)"
            else:
                estado = "SUBUTILIZADO (AHORRO)"
                
        error_previo = error
        señal_control[t] = salida_pid
        
        # 5. Actuador (Escalador DVFS)
        nueva_frecuencia = frecuencia_actual + salida_pid
        
        # Condición de protección térmica: si sobrecalienta, no permitimos Turbo Boost al máximo
        limite_superior = FREC_MAX if not throttling_activo else 2.6
        nueva_frecuencia = np.clip(nueva_frecuencia, FREC_MIN, limite_superior)
        
        # Redondeo a resolución de pasos DVFS de 0.05 GHz (pasos realistas de hardware)
        nueva_frecuencia = round(nueva_frecuencia, 2)
        
        frecuencia_cpu[t] = nueva_frecuencia
        frecuencia_actual = nueva_frecuencia
        
        # 6. Formateo de salida en consola (Tablero de Control)
        log_line = (
            f"[Seg {t:03d}] | CPU: {uso_actual:5.1f}% ({voltaje_medido[t]:4.2f}V) | "
            f"Error: {error:+5.1f}% | Req: {int(peticiones[t]):4d} req/s | "
            f"Temp: {temperatura[t]:4.1f}°C | DVFS: {nueva_frecuencia:4.2f} GHz | "
            f"u(t): {salida_pid:+5.3f} | [{estado}]"
        )
        print(log_line)
        logs_output.append(log_line)
        
        if interactive_log and delay > 0:
            time.sleep(delay)
            
    # Guardar log completo en archivo de texto
    with open("tablero_control.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(logs_output))
        
    print("\n" + "=" * 90)
    print("SIMULACIÓN FINALIZADA EXITOSAMENTE. Log guardado en 'tablero_control.txt'.")
    print("=" * 90)
    
    # =========================================================================
    # 4. GENERACIÓN DE GRÁFICOS FORMALES DE LA CÁTEDRA
    # =========================================================================
    plt.figure(figsize=(13, 11))
    
    # Gráfico 1: Variable Controlada (Porcentaje de Uso de CPU y Umbrales)
    plt.subplot(3, 1, 1)
    plt.plot(tiempos, cpu_usage, label='% Uso de CPU medido y realimentado', color='#1f77b4', linewidth=1.8)
    plt.axhline(y=SETPOINT_CPU_PCT, color='red', linestyle='--', linewidth=2.0, label=f'Setpoint ({SETPOINT_CPU_PCT}%)')
    plt.axhline(y=SETPOINT_CPU_PCT + MARGEN_TOLERANCIA_PCT, color='orange', linestyle=':', label='Banda de Tolerancia Sup. (80%)')
    plt.axhline(y=SETPOINT_CPU_PCT - MARGEN_TOLERANCIA_PCT, color='orange', linestyle=':', label='Banda de Tolerancia Inf. (70%)')
    plt.axhline(y=85.0, color='#d62728', linestyle='-.', alpha=0.8, label='Umbral Crítico de Falla (85%)')
    plt.axhline(y=100.0, color='black', linestyle='-', linewidth=1.0)
    plt.title('Variable Controlada: Porcentaje de Uso de CPU (%) con Zonas de Tolerancia', fontsize=12, fontweight='bold')
    plt.ylabel('% CPU', fontsize=10)
    plt.ylim(30, 105)
    plt.legend(loc='upper right', framealpha=0.9)
    plt.grid(True, linestyle='--', alpha=0.6)
    
    # Gráfico 2: Perturbaciones del Sistema (Carga externa y Térmica interna)
    plt.subplot(3, 1, 2)
    plt.plot(tiempos, peticiones, label='Peticiones de Usuarios (Perturbación Externa DoS)', color='#6f42c1', linewidth=1.5)
    plt.ylabel('Peticiones / segundo', fontsize=10, color='#6f42c1')
    plt.tick_params(axis='y', labelcolor='#6f42c1')
    plt.legend(loc='upper left', framealpha=0.9)
    
    ax2 = plt.twinx()
    ax2.plot(tiempos, temperatura, label='Temperatura de Silicio (Thermal Throttling)', color='#dc3545', linewidth=1.5, alpha=0.85)
    ax2.axhline(y=LIMITE_TERMICO, color='#721c24', linestyle='--', linewidth=1.5, label='Límite Térmico de Protección (90°C)')
    ax2.set_ylabel('Temperatura (°C)', fontsize=10, color='#dc3545')
    ax2.tick_params(axis='y', labelcolor='#dc3545')
    ax2.set_ylim(30, 110)
    ax2.legend(loc='upper right', framealpha=0.9)
    plt.title('Perturbaciones del Sistema: Carga Externa (DoS) e Interna (Temperatura)', fontsize=12, fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.4)
    
    # Gráfico 3: Actuación del Controlador (Frecuencia DVFS y Esfuerzo de Control)
    plt.subplot(3, 1, 3)
    plt.step(tiempos, frecuencia_cpu, label='Frecuencia CPU (Actuador DVFS)', color='#28a745', linewidth=2.0, where='post')
    plt.axhline(y=FREC_MAX, color='#28a745', linestyle=':', label='Frecuencia Máx. Turbo (3.6 GHz)')
    plt.axhline(y=FREC_MIN, color='#6c757d', linestyle=':', label='Frecuencia Mín. (1.2 GHz)')
    plt.title('Señal de Actuación: Escalado Dinámico de Frecuencia (DVFS)', fontsize=12, fontweight='bold')
    plt.xlabel('Tiempo (ciclos de scan - segundos)', fontsize=10)
    plt.ylabel('Frecuencia (GHz)', fontsize=10)
    plt.ylim(1.0, 4.0)
    plt.legend(loc='upper right', framealpha=0.9)
    plt.grid(True, linestyle='--', alpha=0.6)
    
    plt.tight_layout()
    plt.savefig('simulacion_cpu.png', dpi=300)
    print("Gráfico de alta resolución guardado en: 'simulacion_cpu.png'")
    try:
        # En VS Code o entorno con ventana se abre el gráfico
        plt.show(block=False)
        plt.pause(1)
    except Exception:
        pass
    plt.close()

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


if __name__ == "__main__":
    print("Iniciando simulación de control de CPU...")
    # Si se pasa el argumento --live, se simula con retardo visual por consola
    delay_arg = 0.03 if "--live" in sys.argv else 0.0
    ejecutar_simulacion(interactive_log=True, delay=delay_arg)
