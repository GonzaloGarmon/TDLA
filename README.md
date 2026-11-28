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

## 2. Estructura del Repositorio

```text
TDLA/
├── codigo/
│   ├── app.py                     # Aplicativo web interactivo en tiempo real (Streamlit)
│   ├── simulacion.py              # Simulador CLI (300 s), tablero de control y gráficos
│   └── ejecutar_en_cmd.bat        # Acceso rápido para ejecutar el simulador en Windows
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

## 3. Recursos Necesarios

- **Sistema Operativo:** Windows, macOS o Linux.
- **Python:** versión **3.10 o superior** (con `pip` habilitado).
- **Librerías de Python** (listadas en `requirements.txt`):
  - `numpy` (cálculo numérico del lazo discreto)
  - `matplotlib` (generación de curvas y gráficos temporales)
  - `streamlit` (interfaz web interactiva en tiempo real)
  - `pandas` (tabulación y exportación de telemetría a CSV/TXT)
- **Navegador web** moderno (para visualizar la interfaz de Streamlit en `http://localhost:8501`).

---

## 4. Instrucciones de Acceso y Ejecución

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

#### Opción A — Simulación por consola (CLI)
Ejecuta los 300 ciclos de *scan* (1 segundo por ciclo), actualiza `simulacion/tablero_control.txt` y regenera `simulacion/simulacion_cpu.png`:

```bash
python codigo/simulacion.py
```

Para ver la evolución en vivo segundo a segundo en consola:

```bash
python codigo/simulacion.py --live
```

*(En Windows también se puede hacer doble clic sobre `codigo/ejecutar_en_cmd.bat`.)*

#### Opción B — Aplicativo web interactivo en tiempo real (Streamlit)
Inicia el tablero interactivo en el navegador (`http://localhost:8501`):

```bash
streamlit run codigo/app.py
```

Desde la interfaz se puede:
- Iniciar, pausar y reiniciar la simulación continua en tiempo real.
- Modificar en caliente el **Setpoint**, la **banda muerta** y las ganancias **$K_p$, $K_i$, $K_d$**.
- Inyectar ataques DoS y fallas térmicas de forma manual instantánea o programada.
- Exportar el historial completo en formato **CSV** y **TXT**.

---

## 5. Resumen del Modelo Matemático

- **Capacidad de planta ($G_p$):** $\text{Capacidad}(t) = f_{\text{cpu}}(t) \cdot 2500\text{ req/s/GHz} \cdot \eta(t)$, con $\eta(t) = 0.60$ si $T \ge 90^\circ\text{C}$ (en caso contrario $\eta = 1.0$).
- **Normalización eléctrica:** $0\%\text{--}100\% \iff 0.0\text{ V--}5.0\text{ V}$ ($H = 0.05\text{ V/\%}$, setpoint $75\% = 3.75\text{ V}$).
- **Controlador PID con banda muerta ($\pm 5\%$):** $u(k) = 0$ si $|e(k)| \le 5\%$; fuera de la banda actúa con $K_p = 0.45$, $K_i = 0.08$ (anti-windup) y $K_d = 0.25$.
