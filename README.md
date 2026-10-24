# Sistema de Control de Lazo Cerrado para Administración de CPU (DVFS)

**Universidad Tecnológica Nacional (UTN - FRBA)**  
**Cátedra:** Teoría de Control / Tecnologías para la Automatización (K-4011 / K-4521)  
**Profesor:** Omar Oscar Civale  
**Integrantes:**
- Garmon, Gonzalo Gabriel (Legajo: 175.613-8)
- Fernandez Cruz, Mateo (Legajo: 209.986-0)

---

## 📌 1. Descripción del Proyecto

Este proyecto implementa y modela un **Sistema de Control de Lazo Cerrado** diseñado para regular el porcentaje de utilización de una Unidad Central de Procesamiento (CPU) en entornos de servidores y computación de alto rendimiento.

El sistema utiliza la tecnología de **Escalado Dinámico de Voltaje y Frecuencia (DVFS - Dynamic Voltage and Frequency Scaling)** como actuador para ajustar en tiempo de ejecución la frecuencia de reloj del procesador (en GHz). El objetivo de control es mantener el uso de CPU en un **setpoint nominal del 75% (3.75 V)** dentro de una banda de tolerancia de $\pm 5\%$, respondiendo de manera eficiente ante perturbaciones estocásticas severas:
1. **Ataques de Denegación de Servicio (DoS)**: Picos abruptos de demanda de tráfico externo ($+4500\text{ req/s}$).
2. **Estrangulamiento Térmico (Thermal Throttling)**: Degradación interna del rendimiento por sobrecalentamiento ($T \ge 90^\circ\text{C}$), emulando los mecanismos físicos de protección de silicio (señal PROCHOT#).

---

## 🏗️ 2. Diagrama de Bloques del Sistema de Control

```mermaid
graph LR
    R["Entrada / Setpoint<br/>θi = 75% (3.75 V)"] --> Sum((+ -))
    Sum -->|"Error e(t) = θi - f(t)"| ADC["Conversor ADC<br/>(10 bits)"]
    ADC --> PID["Controlador PID Digital<br/>+ Banda Muerta (±5%)"]
    PID -->|"Señal u(t)"| Act["Actuador DVFS<br/>(1.2 a 3.6 GHz)"]
    
    subgraph Perturbaciones
        P1["Perturbación Externa P1<br/>(Picos DoS)"]
        P2["Perturbación Interna P2<br/>(Thermal Throttling 90°C)"]
    end
    
    Act --> Gp["Planta: CPU Multicore<br/>Capacidad = f(GHz) * 2500 req/s"]
    P1 -.-> Gp
    P2 -.-> Gp
    
    Gp -->|"Salida y(t): % CPU"| Carga["Carga de Tareas<br/>y Usuarios"]
    Gp --> Trans["Transductor H<br/>(Monitoreo OS / MSR + DAC)"]
    Trans -->|"Realimentación f(t) [V]"| Sum
```

---

## 📐 3. Fundamentos Matemáticos y Relación de Solidaridad

### Relación de Solidaridad de la Planta ($G_p$)
La capacidad máxima de procesamiento en peticiones por segundo se modela en función de la frecuencia del procesador:
$$\text{Capacidad}(t) = f_{cpu}(t) \times 2500 \text{ [req/s por GHz]}$$

Si la temperatura supera el límite seguro ($T \ge 90^\circ\text{C}$), entra en acción el mecanismo de protección de hardware, reduciendo la capacidad efectiva en un 40%:
$$\text{Capacidad}_{throttling}(t) = \text{Capacidad}(t) \times 0.60$$

El uso instantáneo de CPU resulta de:
$$\text{CPU}(t) = \min\left(100\%, \frac{\text{Peticiones}(t)}{\text{Capacidad}(t)} \times 100\right)$$

### Mapeo Eléctrico (0 V a 5 V)
Para el modelado de instrumentación exigido por la cátedra, el porcentaje de uso se traduce a un rango normalizado de tensión:
$$V(t) = \frac{\text{CPU}(t)}{100} \times 5.0\text{ V}$$
$$\text{Setpoint: } 75\% \iff \theta_i = 3.75\text{ V}$$

### Ley de Control PID Digital con Banda Muerta
$$e(k) = \text{CPU}(k) - \text{Setpoint}$$

- **Si $|e(k)| \le 5\%$ (Zona de Normalidad)**:
  $$u(k) = 0 \quad \text{(Evita el desgaste por conmutación continua / Chattering)}$$

- **Si $|e(k)| > 5\%$ (Zona de Corrección Activa)**:
  $$u(k) = K_p \frac{e(k)}{100} + K_i \frac{\sum e(k) \Delta t}{100} + K_d \frac{e(k) - e(k-1)}{100 \cdot \Delta t}$$

Donde los parámetros sintonizados son:
- $K_p = 0.45$: Aporte proporcional rápido ante desvíos.
- $K_i = 0.08$: Aporte integral para anular el error estacionario (con anti-windup).
- $K_d = 0.25$: Aporte derivativo para anticipar los saltos abruptos de los ataques DoS.

---

## 🚀 4. Requisitos e Instalación

### Requisitos Previos
- Python 3.10 o superior.
- Visual Studio Code.

### Instalación de Dependencias
Abre una terminal (PowerShell o CMD) en el directorio del proyecto y ejecuta:

```bash
pip install numpy matplotlib streamlit pandas
```

---

## 💻 5. Modos de Ejecución

### Opción A: Simulación Tradicional con Tablero de Control en Consola (CLI)
Ejecuta el script base que simula los 300 ciclos de scan (segundo a segundo), muestra los logs detallados en la consola, guarda el archivo `tablero_control.txt` y genera el gráfico formal en alta resolución `simulacion_cpu.png`:

```bash
python simulacion.py
```

*Para verlo segundo a segundo de forma animada en la consola de VS Code:*
```bash
python simulacion.py --live
```

### Opción B: Aplicación Web Interactiva en Tiempo Real (Streamlit UI)
Para abrir la interfaz gráfica moderna recomendada para la presentación ante el docente:

```bash
streamlit run app.py
```

Se abrirá automáticamente en tu navegador web (`http://localhost:8501`).  
Desde la interfaz podrás:
- Modificar en vivo el **Setpoint** (ej. de 75% a 60% o a 80%).
- Cambiar las ganancias **$K_p$, $K_i$, $K_d$** y el **Margen de error (Banda muerta)** con deslizadores numéricos.
- Activar o desactivar ataques DoS y fallas de temperatura en tiempo real.
- Observar los gráficos dinámicos sincronizados.
- Descargar el historial completo en formato CSV y el log en TXT.

---

## 📊 6. Estructura de Archivos del Proyecto

```text
control-cpu-simulacion/
│
├── simulacion.py              # Script principal con lazo de control, logs y gráficos Matplotlib
├── app.py                     # Interfaz web interactiva en tiempo real (Streamlit)
├── README.md                  # Documentación técnica completa del proyecto
├── simulacion_cpu.png         # Gráfico formal generado para el informe escrito
└── tablero_control.txt        # Registro segundo a segundo (instante por instante) de la simulación
```

---

## 🎓 7. Guía Rápida para la Explicación ante el Profesor

Durante la defensa oral, se recomienda estructurar la respuesta en 4 pilares:
1. **¿Por qué lazo cerrado?**  
   Porque la demanda de cómputo y la temperatura ambiente son variables no predecibles (estocásticas). Un lazo abierto no puede corregir la pérdida de capacidad generada por el calentamiento ni la saturación por ataques DoS.
2. **¿Por qué se usa una Banda Muerta ($\pm 5\%$)?**  
   Para evitar el efecto *chattering*. Los cambios de frecuencia en el silicio implican transiciones de fase en el PLL (Phase-Locked Loop) y escalados de tensión que consumen energía y degradan los circuitos si se conmuta cada milisegundo por variaciones ínfimas.
3. **¿Cómo actúa el término Derivativo ($K_d$)?**  
   Detecta la derivada del error $\frac{de}{dt}$. Cuando comienza un ataque DoS en el segundo 80, el salto de error es enorme; el término derivativo eleva inmediatamente la frecuencia antes de que el procesador sature al 100%.
4. **¿Qué ocurre durante el Thermal Throttling?**  
   A $95^\circ\text{C}$ la CPU reduce su rendimiento por hardware para no quemarse. El uso de CPU se dispara a pesar de que el tráfico no aumentó. El controlador detecta el error y lleva la frecuencia al valor máximo seguro permitido en contingencia térmica para mantener el servicio activo.
