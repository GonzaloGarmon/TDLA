# Sistema de Control de Lazo Cerrado para Administración de CPU (DVFS)

**Universidad Tecnológica Nacional — Facultad Regional Buenos Aires (UTN FRBA)**  
**Cátedra:** Tecnologías de la Automatización / Teoría de Control (K-4521) — Cátedra Civale  
**Integrantes:**
- Garmon, Gonzalo Gabriel (Legajo: 175.613-8)
- Fernandez Cruz, Mateo (Legajo: 209.986-0)

**Repositorio público:** https://github.com/GonzaloGarmon/TDLA

---

## 1. Descripción del Proyecto

Este proyecto modela y simula un **Sistema de Control de Lazo Cerrado** aplicado a la regulación del porcentaje de utilización de CPU de un servidor mediante **DVFS (*Dynamic Voltage and Frequency Scaling*)**.

El lazo emplea un **controlador PID digital con banda muerta de tolerancia ($\pm 5\%$)** para sostener el uso del procesador en torno a un **setpoint nominal del 75% (3.75 V)**, escalando la frecuencia de reloj entre **1.20 GHz y 3.60 GHz** frente a dos perturbaciones principales:
1. **Perturbación externa ($P_1$) — Ataques DoS:** ráfagas abruptas de tráfico ($+4500\text{ req/s}$).
2. **Perturbación interna ($P_2$) — *Thermal Throttling*:** degradación física de capacidad al alcanzar $T \ge 90^\circ\text{C}$ (señal `PROCHOT#`, tope de contingencia en 2.60 GHz).

---

## 2. Escala Temporal y Equivalencia del Tiempo Simulado ($t$)

En tanto el simulador interactivo (`codigo/app.py`) como el script determinístico (`codigo/simulacion.py`), cada unidad discreta $t \to t + 1$ equivale estrictamente a **un ciclo de *scan* de $\Delta t = 1.0\text{ segundo real}$** de operación del servidor:

| Tiempo simulado ($t$) | Equivalencia física real |
| :--- | :--- |
| $\Delta t = 1\text{ paso}$ | **1.0 segundo real** (ventana de integración MSR y muestreo del controlador) |
| $t = 60$ | **1 minuto real** (60 s) |
| $t = 300$ | **5 minutos reales** (corrida estándar del informe) |

En el aplicativo de escritorio (`Tkinter`), el modo por defecto **`1x — Tiempo Real (1:1)`** ejecuta 1 paso cada **1000 ms de reloj real** (1 s simulado = 1 s real). Además se ofrecen velocidades de visualización (`0.5x` cámara lenta = 2000 ms/paso, hasta `2x`, `5x`, `10x` y `20x` acelerado) que **solo cambian el ritmo de dibujo en pantalla**, manteniendo siempre inalterado el paso físico $\Delta t = 1.0\text{ s}$ y la discretización ZOH ($a = e^{-\Delta t / \tau} = 0.7788$ con $\tau = 4.0\text{ s}$).

---

## 3. Estructura del Repositorio

```text
TDLA/
├── codigo/
│   ├── app.py                     # Aplicativo de escritorio en tiempo real (Tkinter + Matplotlib)
│   ├── simulacion.py              # Simulador CLI (300 s), tablero de control y gráficos
│   └── ejecutar_en_cmd.bat        # Lanzador rápido para Windows (Tkinter o CLI)
├── simulacion/
│   ├── simulacion_cpu.png         # Gráfico formal generado por el simulador
│   └── tablero_control.txt        # Registro segundo a segundo de las variables del lazo
├── documentacion/
│   ├── k4521 - Garmon G, Fernandez Cruz M - TFI 2026-II.pdf
│   ├── K4521 - Link TFI + ReadMe - Garmon G, Fernandez Cruz M - 2026-II.pdf
│   ├── enunciado.doc              # Consigna oficial del TFI
│   └── fuentes_informe/           # Fuentes LaTeX/Typst, scripts de figuras y gráficos
├── requirements.txt               # Dependencias de Python necesarias
└── README.md                      # Documentación general e instrucciones de acceso
```

---

## 4. Recursos Necesarios

- **Sistema Operativo:** Windows, macOS o Linux con entorno gráfico de escritorio.
- **Python:** versión **3.10 o superior** (con `pip` y módulo estándar `tkinter`).
  - *Nota:* En Windows y en el instalador oficial de `python.org`, `tkinter` viene incluido por defecto. En macOS con Homebrew instalar `brew install python-tk`; en Ubuntu/Debian `sudo apt-get install python3-tk`.
- **Librerías de Python** (listadas en `requirements.txt`):
  - `numpy` (cálculo numérico y discretización ZOH del lazo PID)
  - `matplotlib` (curvas temporales embebidas en Tkinter mediante `FigureCanvasTkAgg`)
  - `pandas` (exportación de telemetría a CSV)

---

## 5. Instrucciones de Acceso y Ejecución

### Paso 1: Obtener el código
Clonar el repositorio público con Git (o descargarlo como archivo ZIP desde GitHub en **Code → Download ZIP**):

```bash
git clone https://github.com/GonzaloGarmon/TDLA.git
cd TDLA
```

### Paso 2: Instalar dependencias
*(Opcional: crear y activar un entorno virtual `python -m venv .venv`)*

```bash
pip install -r requirements.txt
```

### Paso 3: Ejecutar el simulador

#### Opción A — Aplicativo interactivo de escritorio en tiempo real (Tkinter — recomendado)
```bash
python codigo/app.py
```

*(En Windows también puede iniciarse haciendo doble clic sobre `codigo/ejecutar_en_cmd.bat`.)*

Funciones principales de la aplicación:
- **Sintonización en caliente SIN reinicio:** modificar el **Setpoint**, la **banda muerta**, las ganancias **$K_p$, $K_i$, $K_d$**, los límites de DVFS o inyectar ataques DoS y fallas térmicas **nunca reinicia la simulación**; los cambios se aplican inmediatamente en el ciclo $t+1$ conservando el historial (y marcando el instante del ajuste en los gráficos).
- **Control total del tiempo real:** iniciar/reanudar (`▶`), pausar (`⏸`), avanzar paso a paso (`⏭ +1 s`), avanzar bloques (`+60 s`), ejecutar corrida estándar (`300 s`), seleccionar escala visual (`0.5x` a `20x`) y reiniciar explícitamente (`↺`).
- **Comparativa simultánea en vivo (Pestaña 2 — Lazo A vs. Lazo B):** corre dos lazos de control independientes al mismo tiempo bajo exactamente las mismas perturbaciones (con presets rápidos como *Con vs. Sin Banda Muerta*, *PID vs. Solo Proporcional* o *Setpoint 75% vs. 60%*), con tabla comparativa en vivo de error medio, tiempo en banda, conmutaciones DVFS y potencia relativa ($f^3$).
- **Comparativa de múltiples corridas (Pestaña 3 — Snapshots) y Múltiples Ventanas:** permite guardar y superponer varias corridas completas a la vez, o abrir nuevas ventanas independientes lado a lado con el botón **Nueva Ventana**.
- **Exportación:** descarga del historial completo en **CSV** y del tablero de control en **TXT**.

#### Opción B — Simulación determinística por consola (CLI)
Ejecuta los 300 ciclos de *scan* (5 minutos reales simulados), actualiza `simulacion/tablero_control.txt` y regenera `simulacion/simulacion_cpu.png`:

```bash
python codigo/simulacion.py
```

Para ver la evolución paso a paso en consola:

```bash
python codigo/simulacion.py --live
```

---

## 6. Resumen del Modelo Matemático

- **Capacidad de planta ($G_p$):** $\text{Capacidad}(t) = f_{\text{cpu}}(t) \cdot 2500\text{ req/s/GHz} \cdot \eta(t)$, con $\eta(t) = 0.60$ si $T \ge 90^\circ\text{C}$ (en caso contrario $\eta = 1.0$).
- **Dinámica discreta ZOH ($\Delta t = 1.0\text{ s}$, $\tau = 4.0\text{ s}$):** $y(k) = a \cdot y(k-1) + (1 - a) \cdot y_{\text{estático}}(k)$, con $a = e^{-1/4} \approx 0.7788$.
- **Normalización eléctrica:** $0\%\text{--}100\% \iff 0.0\text{ V--}5.0\text{ V}$ ($H = 0.05\text{ V/\%}$, setpoint $75\% = 3.75\text{ V}$).
- **Controlador PID con banda muerta ($\pm 5\%$):** $u(k) = 0$ si $|e(k)| \le 5\%$; fuera de la banda actúa con $K_p = 0.45$, $K_i = 0.08$ (anti-windup) y $K_d = 0.25$.
