// ============================================================================
// INFORME FORMAL DE TEORÍA DE CONTROL - UTN FRBA
// Estilo de Documento: Paper Académico / LaTeX
// Tipografía: New Computer Modern (LaTeX estándar)
// ============================================================================

#set page(
  paper: "a4",
  margin: (top: 2.5cm, bottom: 2.5cm, left: 2.5cm, right: 2.5cm),
  header: context {
    let i = here().page()
    if i > 1 {
      text(size: 8.5pt, fill: luma(80))[
        Universidad Tecnológica Nacional (FRBA) --- Teoría de Control (K-4521)
        #h(1fr)
        Cátedra Civale
      ]
      v(-2pt)
      line(length: 100%, stroke: 0.5pt + luma(160))
    }
  },
  footer: context {
    let i = here().page()
    if i > 1 {
      align(center)[#text(size: 9pt)[#i]]
    }
  }
)

#set text(
  font: "New Computer Modern",
  size: 10.5pt,
  lang: "es"
)

#set par(justify: true, leading: 0.6em)
#set heading(numbering: none)

#show heading.where(level: 1): it => block(spacing: 1.2em)[
  #text(weight: "bold", size: 13.5pt)[#it.body]
  #v(0.25em)
  #line(length: 100%, stroke: 0.8pt + black)
]

#show heading.where(level: 2): it => block(spacing: 0.95em)[
  #text(weight: "bold", size: 11pt)[#it.body]
]

#show heading.where(level: 3): it => block(spacing: 0.8em)[
  #text(weight: "bold", size: 10pt)[#it.body]
]

#show raw.where(block: true): it => block(
  fill: luma(252),
  inset: (x: 8pt, y: 6pt),
  radius: 2pt,
  stroke: 0.5pt + luma(190),
  width: 100%,
  text(size: 7.2pt, font: ("Menlo", "Courier New"), it)
)

// ============================================================================
// CARÁTULA ACADÉMICA FORMAL
// ============================================================================
#align(center)[
  #v(1cm)
  #text(size: 16pt, weight: "bold")[UNIVERSIDAD TECNOLÓGICA NACIONAL]\
  #v(0.2cm)
  #text(size: 13pt, weight: "bold")[FACULTAD REGIONAL BUENOS AIRES]\
  #v(0.1cm)
  #text(size: 11pt)[Departamento de Ingeniería en Sistemas de Información]\
  #text(size: 11pt)[Cátedra de Tecnologías de Automatización / Teoría de Control (K-4521)]\
  
  #v(0.5cm)
  #line(length: 100%, stroke: 1.5pt + black)
  #v(1.8cm)

  #text(size: 18pt, weight: "bold")[
    Sistema de Control de Lazo Cerrado para Administración de CPU Mediante Escalado Dinámico de Voltaje y Frecuencia (DVFS)
  ]

  #v(0.8cm)
  #text(size: 11.5pt, style: "italic")[
    Modelado formal de arquitectura multinúcleo, ley de control PID digital con banda muerta de tolerancia ($plus.minus 5.0%$), caracterización de estabilidad ante contingencias térmicas y ataques DoS, e implementación de simulador de tiempo real.
  ]

  #v(3.5cm)
  #align(left)[
    #line(length: 100%, stroke: 0.5pt + luma(150))
    #v(0.2cm)
    #grid(
      columns: (1fr, 1fr),
      gutter: 20pt,
      [
        *Profesor a Cargo:* Prof. Omar Oscar Civale\
        *Cátedra:* K4521 (Tecnologías para la Automatización / Control)\
        *Institución:* UTN --- FRBA (DISI)\
        *Versión:* 1.0 (Unificada Final)
      ],
      [
        *Integrantes del Equipo:*\
        Garmon, Gonzalo Gabriel --- Leg. 175.613-8\
        #text(size: 8.5pt, fill: luma(80))[ggarmn\@frba.utn.edu.ar]\
        Fernandez Cruz, Mateo --- Leg. 209.986-0\
        #text(size: 8.5pt, fill: luma(80))[mfernandezcruz\@frba.utn.edu.ar]\
        *Fecha:* 01/11/2026
      ]
    )
  ]
]

#pagebreak()

// ============================================================================
// PAUTAS OFICIALES DE CÁTEDRA
// ============================================================================
#block[
#set text(size: 9.3pt)
#set par(leading: 0.52em, justify: true)
= Pautas para el Desarrollo del Trabajo Final
#text(size: 8pt, style: "italic")[
  (Transcripción textual de la consigna oficial provista por la Cátedra de Tecnologías de Automatización / Teoría de Control --- Cátedra Civale)
]

== 1. Objeto de este documento
Proporcionar una guía de orientación para el desarrollo del Trabajo de Integración de la materia, en lo concerniente al bloque temático de la Teoría de Control (oportunamente explicitado en sucesivas clases desde el inicio de la cursada). Contiene el propósito, objetivos del trabajo, las pautas a seguir y las recomendaciones correspondientes.

== 2. Propósito
Aplicar la totalidad de los conceptos fundamentales de la Teoría de Control a un sistema elegido por cada equipo de trabajo.

== 3. Objetivos Generales
- Seleccionar un sistema de control aplicado a una solución tecnológica (preferentemente, del área de Sistemas de la Información). Es importante destacar que el sistema elegido deberá existir en el mercado, siendo utilizado a modo de modelo de análisis.
- Fundamentar el sistema propuesto utilizando, a modo de marco teórico, los conceptos, fundamentos, enfoques y estrategias de la Ingeniería de Control.
- Aplicar diferentes técnicas o herramientas informáticas, en forma creativa, para realizar gráficos, modelos, cuadros comparativos, y, en general para expresar el análisis del problema y la solución propuesta.
- Basar el desarrollo del trabajo en el análisis y criterio individual de los integrantes del equipo, de manera tal de elaborar una producción propia basada en los aspectos descriptivo, funcionales y prospectivo del sistema en cuestión.

== 4. Pautas de Desarrollo y Evaluación
- *Desarrollo del trabajo:* El trabajo de investigación será desarrollado por equipos de no más de dos integrantes. La fecha de entrega del Trabajo Final será informada mediante la plataforma del webcampus. Esta fecha permitirá la corrección del mismo antes de la primera fecha de llamado a final.
- *Instancias de evaluación:* Para el caso de que el TP no sea aprobado y requiera de correcciones y/o mayor desarrollo, o no haya sido presentado hasta la fecha indicada, se estipulará una nueva fecha tope de entrega mediante el mismo procedimiento.
- *Condición de firma:* Una vez aprobado el TP, y en caso de tener cumplimentadas la totalidad de las actividades obligatorias pautadas, el alumno estará en condiciones de firmar la materia.
- *Modalidad de entrega:* La entrega se realizará en formato de archivo PDF por cada alumno en el web campus del curso. En cada trabajo se incluirá en la carátula el listado de integrantes del grupo.
- *Requisito de Simulación:* El trabajo deberá incluir un programa confeccionado en lenguaje de alto nivel a elección, que permita simular y verificar en tiempo real la funcionalidad del sistema mediante la interrelación de las señales / variables del mismo.

#v(0.3em)
#block(
  fill: luma(248),
  inset: 7pt,
  radius: 2pt,
  stroke: 0.8pt + black,
  [
    *IMPORTANTE (Criterio Rector de Cátedra):* Tal lo explicitado en clase, no se solicita la descripción genérica del sistema controlado sino la identificación y descripción de su estructura. En definitiva, _"encontrar"_ la totalidad de los contenidos y conceptos trabajados y estudiados desde el dominio de la teoría de control.
  ]
)
]

#pagebreak()

// ============================================================================
// ÍNDICE GENERAL AUTOMÁTICO
// ============================================================================
#outline(
  title: [Índice General],
  indent: auto
)

#pagebreak()

// ============================================================================
// CONTENIDO FORMAL DEL TRABAJO
// ============================================================================

= 1. Introducción
La principal problemática operacional en la infraestructura de computación en la nube (_Cloud Computing_), centros de datos masivos y entornos de alto rendimiento (HPC) reside en el consumo energético, la generación térmica y la utilización eficiente de los recursos de hardware. En estos entornos, los servidores se encuentran expuestos a cargas de trabajo altamente estocásticas y variables: el volumen de peticiones fluctúa de manera continua según los ciclos diurnos de actividad, promociones comerciales o picos repentinos de demanda externa.

Mantener los procesadores operando de forma continua a su frecuencia de reloj máxima es energéticamente prohibitivo e incrementa exponencialmente la probabilidad de falla por fatiga electromecánica y estrés térmico del silicio. Por otro lado, la técnica clásica de *escalado horizontal* (encendido y apagado de servidores físicos o máquinas virtuales mediante balanceadores de carga) adolece de una inercia temporal considerable: inicializar una nueva instancia, cargar el sistema operativo y desplegar la pila de servicios insume habitualmente entre 30 y 120 segundos. Frente a una perturbación impulsiva de tráfico, ese lapso de demora conduce de forma indefectible a la saturación de los servidores activos, degradando severamente la calidad de servicio (QoS) y violando los acuerdos de nivel de servicio (SLA).

Como alternativa y complemento de respuesta ultrarrápida, los microprocesadores contemporáneos incorporan el mecanismo de *Escalado Dinámico de Voltaje y Frecuencia (DVFS - Dynamic Voltage and Frequency Scaling)*. DVFS permite reajustar en tiempo de ejecución, en el orden de microsegundos a milisegundos, tanto la frecuencia de reloj del procesador (en GHz) como la tensión de alimentación de los núcleos ($V_("core")$). Mediante la modulación de estados de desempeño (P-States, normalizados en la especificación ACPI y tecnologías propietarias como Intel Speed Shift), es posible adaptar la capacidad de procesamiento de silicio al flujo instantáneo de trabajo.

El presente trabajo aborda el diseño, modelado, formalización y simulación de un *Sistema de Control de Lazo Cerrado* aplicado a la administración de utilización de CPU mediante DVFS. A través de los fundamentos canónicos de la Teoría de Control, se demuestra cómo una arquitectura de realimentación negativa con ley PID digital y banda muerta permite gobernar de manera estable y precisa el uso del procesador frente a perturbaciones extremas de tráfico externo (DoS) y contingencias térmicas de hardware (Thermal Throttling).

= 2. Objetivos del Sistema de Control

== 2.1. Objetivo Principal
Mantener regulado de manera automática, estable y robusta el porcentaje de utilización promedio de la CPU en un *setpoint nominal del 75.0%* (correspondiente a una tensión eléctrica normalizada de *3.75 V*), garantizando una reserva dinámica de capacidad del 25.0% para digerir oscilaciones de demanda sin experimentar saturación ni pérdida de paquetes.

== 2.2. Objetivos Específicos
- *Mitigación de Perturbaciones Externas Severas:* Neutralizar de forma ágil la saturación originada por ataques de Denegación de Servicio (DoS), acelerando la frecuencia del procesador mediante el actuador DVFS hasta la cota Turbo Boost (3.60 GHz).
- *Protección Activa de Silicio y Contingencia Térmica:* Responder de forma físicamente compatible ante contingencias de refrigeración (Thermal Throttling a $T >= 90 degree C$), respetando las restricciones de protección de hardware impuestas por la señal PROCHOT\# y evitando la destrucción térmica del encapsulado.
- *Erradicación del Fenómeno de Chattering:* Incorporar una *banda muerta de tolerancia de $plus.minus 5.0%$* en la ley de control, impidiendo que el ruido blanco y las fluctuaciones estocásticas ordinarias de tráfico conmuten continuamente los multiplicadores de frecuencia del PLL (Phase-Locked Loop) y reguladores de tensión.
- *Garantía de Acuerdos de Nivel de Servicio (SLA):* Asegurar que el uso de CPU no sobrepase de forma sostenida el umbral crítico de falla del 85.0%, salvaguardando los tiempos de respuesta y la experiencia del usuario.

= 3. Alcance y Definición Estructural del Sistema

== 3.1. Contexto Tecnológico y Hardware de Referencia
El sistema modelado se encuadra en la arquitectura física de un servidor de cómputo en rack dentro de un centro de datos corporativo. Siguiendo las directivas de cátedra respecto a la selección de sistemas reales existentes en el mercado, se adopta como modelo de referencia un servidor x86_64 multinúcleo con procesador *Intel Core / Xeon de 64 bits con tecnología DVFS / Speed Shift*.

El microprocesador cuenta con un rango de frecuencia de operación continua entre *1.20 GHz* (frecuencia mínima en estado de ahorro energético $P_n$) y *3.60 GHz* (frecuencia máxima en estado Turbo Boost $P_0$), con una frecuencia base nominal de *2.40 GHz* ($P_1$). La disipación térmica se ejecuta a través de un conjunto de cámara de vapor y ventiladores de velocidad variable regulados por PWM. El umbral seguro de temperatura de juntura de silicio ($T_j$) se especifica en $90 degree C$, ingresando en modo de protección física obligatoria si la temperatura alcanza o supera dicho valor.

== 3.2. Puntos de Interconexión con el Mundo Exterior
Los puntos de interconexión física y funcional que vinculan el sistema bajo control con su entorno operacional son:
- *Canal de Comunicaciones de Red (NIC / Interfaz Ethernet):* Constituye el punto de ingreso del flujo de solicitudes externas enviadas por los clientes HTTP/API y de los paquetes anómalos de ataques DoS (entrada de la perturbación externa $P_1$).
- *Módulo Regulador de Voltaje (VRM) y Alimentación Eléctrica:* Vínculo con la línea de alimentación de potencia continua (12 V DC) proveniente de la fuente del chasis, responsable de generar la tensión escalonada de núcleo ($V_("core")$ entre 0.85 V y 1.35 V) gobernada por el actuador DVFS.
- *Frontera de Disipación Térmica:* Interfaz mecánica entre el dispersor térmico integrado (IHS) del procesador y el flujo de aire del centro de datos. Una alteración en la refrigeración ambiente constituye la entrada de la perturbación interna $P_2$.
- *Buses de Instrumentación y Telemetría Industrial:* Conexión analógica y digital (bus I2C/SMBus, líneas de conversión ADC/DAC) mediante la cual se mide la variable de salida y se inyecta la realimentación hacia el sumador.

== 3.3. Diagrama de Bloques y Elementos del Sistema
La estructura canónica de lazo cerrado desarrollada para el sistema se detalla en la @fig-bloques:

#figure(
  image("fig_bloques.png", width: 95%),
  caption: [Diagrama de bloques funcional del sistema de control en lazo cerrado para CPU con actuador DVFS, conversión de instrumentación y canales de perturbación.]
) <fig-bloques>

Los elementos del lazo cerrado corresponden a los bloques funcionales clásicos de la Teoría de Control:
- *Entrada / Setpoint ($theta_i$):* Tensión analógica de consigna de *3.75 V*, representativa del nivel nominal deseado del 75.0% de uso de CPU.
- *Punto Suma ($Sigma$):* Dispositivo operacional comparador que computa analógicamente la señal instantánea de error: $e(t) = theta_i - f(t)$.
- *Conversor ADC:* Conversor analógico-digital de 10 bits de resolución (rango 0 a 5 V, resolución de $4.88 "mV"$ por LSB), que cuantiza el error continuo en la secuencia discreta $e(k)$.
- *Controlador Digital PID ($G_c$):* Algoritmo discreto que implementa la ley proporcional-integral-derivativa con banda muerta ($plus.minus 5.0%$) y protección anti-windup, emitiendo la señal de corrección $u(k)$.
- *Actuador DVFS:* Subsistema compuesto por el oscilador de fase (PLL) y el regulador de tensión (VRM), que ajusta la frecuencia física del procesador ($f_("cpu")$) entre 1.20 y 3.60 GHz en pasos discretos de 0.05 GHz.
- *Planta / Proceso ($G_p$):* Procesador multinúcleo cuya tasa de servicio responde a la frecuencia de reloj y a la degradación térmica por estrangulamiento.
- *Perturbaciones ($P_1, P_2$):* Inyecciones estocásticas no manipulables: $P_1$ representa la carga externa de peticiones (ataques DoS) y $P_2$ modela la falla térmica de refrigeración.
- *Transductor de Medición y Realimentación ($H$):* Cadena de adquisición compuesta por los contadores MSR del silicio, microcontrolador de telemetría y un Conversor Digital-Analógico (DAC MCP4725 de 12 bits) con ganancia de escala $H = 0.05 "V/%"$, generando la tensión analógica realimentada $f(t)$.

== 3.4. Carga del Sistema y Acuerdos de Nivel de Servicio (SLA / QoS)
La carga del sistema corresponde a la demanda computacional impuesta por el flujo de solicitudes de usuarios ($R(t)$, en peticiones por segundo). La calidad de servicio (QoS) se formaliza exigiendo tiempos de latencia inferiores a 15 milisegundos por solicitud y una disponibilidad operativa del 99.99%. 

Si la tasa de uso de CPU excede el 85.0% de forma persistente, la longitud de las colas de hilos de ejecución en el planificador del kernel crece de forma hiperbólica, provocando degradación severa de latencia y timeouts en los clientes.

== 3.5. Transferencias del Sistema
Siguiendo las pautas estructurales de la cátedra, el comportamiento de las transferencias se formaliza como:
- *Transferencia del Proceso ($G_p$):* Relaciona la capacidad de procesamiento con la demanda. La utilización instantánea de CPU ($y(t)$, en $\%$) responde a la relación:
  $ y(t) = min(100%, frac(R(t), f_("cpu")(t) dot K_("cap") dot eta(t)) times 100) $
  donde $K_("cap") = 2500 "req/s por GHz"$ y $eta(t) = 0.60$ si $T >= 90 degree C$ (caso contrario $eta = 1.0$).
  En el dominio transformado de Laplace, la dinámica de inercia térmica y colas de buffers se modeliza canónicamente mediante una función de transferencia de primer orden:
  $ G_p (s) = frac(K, tau s + 1) $
- *Transferencia del Controlador ($G_c$):* Ley discreta de control PID con zona muerta:
  $ u(k) = cases(
    0 & "si" |e(k)| <= 5.0%,
    K_p frac(e(k), 100) + K_i frac(sum e(k) Delta t, 100) + K_d frac(e(k) - e(k-1), 100 Delta t) & "si" |e(k)| > 5.0%
  ) $
- *Transferencia de la Realimentación ($H$):* Conversión analógica pura gobernada por el DAC:
  $ H = frac(5.0 "V", 100%) = 0.05 "V/%" quad arrow.double quad f(t) = H dot y(t) $

== 3.6. Variable a Controlar y Normalización Eléctrica [0V a 5V]
La variable controlada $y(t)$ es el porcentaje de uso de CPU $[0%, 100%]$. Para posibilitar la instrumentación analógica y la compatibilidad con instrumental de medición estándar, se adopta un mapeo lineal estricto en el rango de tensión de *0.0 V a 5.0 V*:

#align(center)[#block(breakable: false)[
#table(
  columns: (2.5fr, 1.8fr, 2.2fr, 2.5fr),
  align: (left, center, center, left),
  stroke: (x, y) => if y == 0 { (bottom: 1.2pt + black) } else { (bottom: 0.5pt + luma(180)) },
  fill: (x, y) => if y == 0 { luma(235) } else if y == 3 { luma(245) } else { none },
  [*Condición Operativa de CPU*], [*Uso Porcentual*], [*Tensión Eléctrica*], [*Interpretación de Control*],
  [Carga Nula / Reposo], [0.0 %], [0.00 V], [Subutilización Severa],
  [Banda de Tolerancia Inferior], [70.0 %], [3.50 V], [Límite Inferior de Zona Normal],
  [*Setpoint Nominal Deseado*], [*75.0 %*], [*3.75 V*], [*Punto de Consigna ($theta_i$)*],
  [Banda de Tolerancia Superior], [80.0 %], [4.00 V], [Límite Superior de Zona Normal],
  [Umbral Crítico de Pre-falla], [85.0 %], [4.25 V], [Alerta de Sobrecarga],
  [Saturación Máxima de Hardware], [100.0 %], [5.00 V], [Saturación de Planta]
)
]]

== 3.7. Relación de Solidaridad Matemática y Frecuencia de Reloj
En los procesadores existe una relación de solidaridad directa entre la frecuencia de reloj y el volumen de instrucciones evacuadas por unidad de tiempo. En base a caracterizaciones empíricas sobre silicio x86_64, a la frecuencia base de *2.40 GHz* y al 100% de uso de CPU, la máquina procesa un caudal de *6000 req/s*. De este modo, la constante de solidaridad de capacidad resulta:
$ K_("cap") = frac(6000 "req/s", 2.40 "GHz") = 2500 "req/s por cada GHz" $

A la frecuencia máxima de Turbo Boost (3.60 GHz), la capacidad máxima asciende a $3.60 times 2500 = 9000 "req/s"$, mientras que a la frecuencia mínima (1.20 GHz) la capacidad se reduce a $1.20 times 2500 = 3000 "req/s"$. Para el setpoint nominal del 75.0%, a la frecuencia base de 2.40 GHz la carga admisible es exactamente de $4500 "req/s"$.

== 3.8. Señal de Entrada (Setpoint de Referencia)
La señal de entrada del sistema ($theta_i$) corresponde a una función escalón de amplitud constante de *3.75 V* (equivalente al 75.0% de uso de CPU). Se selecciona el 75.0% como consigna óptima de ingeniería: maximiza la rentabilidad del hardware minimizando el gasto ocioso, pero reteniendo un margen de reserva dinámica (headroom del 25.0%) indispensable para amortiguar picos repentinos de demanda sin desbordar los buffers del sistema operativo.

== 3.9. Ley de Control: PID Digital con Banda Muerta (Deadband)
El lazo de control aplica un algoritmo *PID Digital con Banda Muerta*:
- *Acción Proporcional ($K_p = 0.45$):* Produce una respuesta correctiva inmediata proporcional a la magnitud del error instantáneo, acelerando la reacción del actuador.
- *Acción Integral ($K_i = 0.08$ con Anti-Windup):* Acumula el error en el tiempo para anular de forma exacta el error en estado estacionario ($e_("ss") arrow 0$). Incorpora un corte de saturación anti-windup estricto en el rango $[-25.0, +25.0]$ para impedir la sobre-integración cuando el actuador alcanza sus cotas físicas.
- *Acción Derivativa ($K_d = 0.25$):* Evalúa la tasa de variación temporal del error ($dif e / dif t$). Cumple una función de anticipación fundamental: ante el inicio súbito de un ataque DoS, la elevada derivada genera un impulso que eleva inmediatamente la frecuencia antes de que la planta colapse al 100%.
- *Banda Muerta de Tolerancia ($plus.minus 5.0%$):* Si $|e(k)| <= 5.0%$ (esto es, $3.50 "V" <= f(t) <= 4.00 "V"$), la acción de control se fija estrictamente en cero ($u(k) = 0$). Este mecanismo erradica el fenómeno de *chattering* (micro-oscilaciones de alta frecuencia), el cual fatigaría los reguladores VRM y degradaría la vida útil del silicio.

== 3.10. Señales de Error y Realimentación (Amplificador de Error)
El punto suma efectúa la resta analógica $e(t) = theta_i - f(t)$. 

*Análisis de Signos y Realimentación Negativa:* La ganancia de la planta es negativa ($K_g = frac(partial y, partial f) < 0$), dado que un incremento de frecuencia reduce el porcentaje de uso de CPU. Para asegurar que la realimentación sea globalmente negativa y el lazo permanezca estable, el algoritmo de control compatibiliza los signos de modo tal que una tensión realimentada mayor a la consigna ($f(t) > theta_i$, indicativa de sobrecarga) produzca una señal de corrección $u(k) > 0$ que ordene al actuador *aumentar* la frecuencia del procesador.

== 3.11. Transductores e Instrumentación
Siguiendo las pautas de cátedra respecto al uso de dispositivos reales existentes en el mercado, la instrumentación se conforma de:
- *Contadores MSR de Silicio (Intel APERF / MPERF):* Registros de hardware de 64 bits (`IA32_APERF` y `IA32_MPERF`) accesibles por el kernel que contabilizan ciclos de reloj efectivos frente a ciclos a frecuencia de referencia, computando el uso real de CPU con exactitud a nivel de microcódigo.
- *Sensor Térmico DTS (Digital Thermal Sensor):* Diodo sensor on-die integrado en cada núcleo, calibrado con resolución de $1 degree C$. Al detectar $T >= 90 degree C$, conmuta a nivel eléctrico la señal de hardware *PROCHOT\# (Processor Hot)* forzando la degradación de capacidad del procesador.
- *Transductor Digital-Analógico (DAC MCP4725 de Microchip):* Conversor DAC comercial de 12 bits con interfaz I2C y referencia de tensión de 5.0 V (resolución de $1.22 "mV"$ por LSB). Convierte el valor porcentual computado a la tensión analógica $f(t)$ con ganancia $H = 0.05 "V/%"$.

== 3.12. Características y Tipo de Error (Zonas de Operación y Falla)
Se delimitan cuatro zonas cualitativas de operación en función de la señal de error:
- *Zona de Normalidad (Banda Muerta, $|e(t)| <= 5.0%$):* Rango de operación óptimo entre 70% y 80% (3.50 V a 4.00 V). Salida del controlador nula ($u = 0$).
- *Zona de Corrección Moderada ($5.0% < |e(t)| <= 10.0%$):* Desvíos leves donde el PID actúa con suavidad para reintegrar la variable a la banda de tolerancia.
- *Zona de Corrección Enérgica ($|e(t)| > 10.0%$):* Desvíos severos generados por eventos abruptos. Las acciones proporcional y derivativa intervienen con su máxima pendiente.
- *Zona de Falla Crítica ($y(t) > 85.0%$ sostenido o saturación al 100%):* Si el uso supera el 85% durante más de 3 segundos consecutivos, el sistema emite una alarma de violación inminente de SLA.

== 3.13. Caracterización de la Estabilidad y Saturación del Actuador
El lazo de control diseñado exhibe *estabilidad asintótica local en régimen normal*, asegurando un retorno rápido y amortiguado al setpoint nominal.

*Saturación Física del Actuador (Criterio Ingenieril Crítico):* En rigor de ingeniería, la estabilidad del lazo cerrado está acotada por las restricciones físicas del hardware: el actuador DVFS no puede superar los *3.60 GHz* en modo turbo ni rebasar los *2.60 GHz* durante una contingencia térmica. Si la demanda impuesta por una perturbación extrema supera la capacidad máxima de cómputo asociada a dichas frecuencias límites, el actuador satura. En condición de saturación, el lazo queda dinámicamente abierto y la acción integral es incapaz de anular el error estacionario. Reconocer esta limitación física en lugar de pretender una estabilidad matemática ideal e incondicional constituye un pilar esencial del criterio de control.

== 3.14. Perturbaciones Externas e Internas
El sistema contempla dos perturbaciones de gran rigor físico:
- *Perturbación Externa $P_1$ (Ataques DoS / DDoS):* Inyección súbita de tráfico malicioso en los intervalos $t in [80, 90] "s"$ y $t in [200, 210] "s"$, sumando $+4500 "req/s"$ y llevando la carga a más de $9100 "req/s"$ (más del doble del valor nominal).
- *Perturbación Interna $P_2$ (Falla Térmica / Thermal Throttling):* Detención emulada de la refrigeración forzada en el intervalo $t in [140, 160] "s"$. La temperatura se eleva a $95.0 degree C$, disparando la señal PROCHOT\#, la degradación del 40% de capacidad y fijando el tope de contingencia en 2.60 GHz.
- *Otras perturbaciones consideradas en el análisis:*
  - *Problemas de software:* Bucles de espera activa (busy-waiting) y deadlocks que consumen ciclos de cálculo sin generar trabajo útil.
  - *Acumulación de polvo:* Bloqueo paulatino de los conductos de disipación, reduciendo el coeficiente de transferencia térmica con el ambiente.
  - *Degradación de hardware:* Envejecimiento de la pasta térmica e incremento de la corriente de fuga por electromigración en el silicio.

== 3.15. Características de la Respuesta (Transitorio y Régimen Permanente)
- *Régimen Permanente:* La variable controlada permanece confinada de manera estable dentro de la banda muerta ($75.0 plus.minus 5.0%$). En régimen ordinario la media se ubica en *74.73%* con un desvío estándar de apenas *1.85%* y un error estacionario medio de *-0.27%*, corroborando la eficacia del término integral.
- *Régimen Transitorio:* Ante la extinción de un ataque DoS, el sistema experimenta una transición descendente controlada gobernada por la constante de tiempo $tau = 4.0 "s"$: el lazo reduce gradualmente los GHz restituyendo la CPU a la zona de normalidad en un tiempo de recuperación medio de 19 a 21 segundos sin sobrepasos inestables.

== 3.16. Relación entre Señales Analógicas y Digitales / Tiempo de Escaneo y Equivalencia Temporal
El período de muestreo se establece en *$Delta t = 1.0 "segundo"$*. Esta tasa se fundamenta plenamente en la física del proceso: si bien el lazo PLL conmuta frecuencias en microsegundos, la medición representativa del uso de CPU en el kernel demanda una ventana de integración estadística de al menos 500 ms a 1 s para disipar el ruido estocástico de las transiciones de hilos de ejecución. Con $Delta t = 1.0 "s"$ y $tau = 4.0 "s"$, el retenedor de orden cero (ZOH) arroja un factor $a = e^(-1/4) approx 0.7788$, garantizando una discretización numéricamente estable y precisa.

*Equivalencia exacta entre tiempo simulado ($t$) y tiempo físico real:* En toda la modelización y en las herramientas de simulación, cada unidad discreta del índice temporal $t$ equivale estrictamente a *$1.0$ segundo real* de operación del servidor ($t = 60$ corresponde a $1$ minuto real y el ensayo completo de $T_("total") = 300$ representa exactamente $5$ minutos reales). En el aplicativo interactivo de escritorio, el modo nominal *1x (Tiempo Real 1:1)* ejecuta cada ciclo de scan a razón de $1000 "ms"$ de reloj de pared por paso; las opciones de cámara lenta (*0.5x*, $2000 "ms/paso"$) o reproducción acelerada (*2x* a *20x*, hasta $50 "ms/paso"$) modifican únicamente la velocidad visual de trazado sin alterar jamás el paso físico $Delta t = 1.0 "s"$ ni el factor ZOH $a = 0.7788$.

#pagebreak()

= 4. Descripción, Desarrollo y Fundamentación de la Propuesta

== 4.1. Parámetros de Simulación y Condiciones de Ensayo
La simulación se ejecutó sobre un horizonte de *300 ciclos de scan* ($T_("total") = 300 "s"$) bajo condiciones determinísticas reproducibles (semilla seed = 2026):

#align(center)[
#table(
  columns: (2.5fr, 1.3fr, 1.8fr, 3fr),
  align: (left, center, center, left),
  stroke: (x, y) => if y == 0 { (bottom: 1.2pt + black) } else { (bottom: 0.5pt + luma(180)) },
  fill: (x, y) => if y == 0 { luma(235) } else { none },
  [*Parámetro de Ensayo*], [*Símbolo*], [*Valor Asignado*], [*Unidad / Justificación Física*],
  [Duración de la Simulación], [$T_("total")$], [300], [Ciclos de scan (segundos)],
  [Período de Muestreo (Scan)], [$Delta t$], [1.0], [Segundo por ciclo de evaluación],
  [Tensión de Fondo de Escala], [$V_("max")$], [5.0], [Voltios (0 V = 0%, 5 V = 100%)],
  [Setpoint Deseado de CPU], [$theta_i$], [75.0 % (3.75 V)], [Punto óptimo de operación y reserva],
  [Banda Muerta de Tolerancia], [$Delta e_("db")$], [$plus.minus 5.0%$], [Supresión de chattering (70% a 80%)],
  [Frecuencia Mínima de Silicio], [$f_("min")$], [1.20], [GHz (Estado de ahorro energético)],
  [Frecuencia Nominal Base], [$f_("base")$], [2.40], [GHz (Frecuencia inicial)],
  [Frecuencia Máxima Turbo], [$f_("max")$], [3.60], [GHz (Límite máximo de silicio)],
  [Factor de Solidaridad de Planta], [$K_("cap")$], [2500.0], [req/s evacuadas por cada GHz],
  [Constante de Tiempo de Planta], [$tau$], [4.0], [Segundos (Inercia dinámica y colas SO)],
  [Factor Retenedor ZOH], [$a = e^(-Delta t / tau)$], [0.7788], [Discretización exacta de orden cero],
  [Ganancia Proporcional PID], [$K_p$], [0.45], [Corrección inmediata ante error],
  [Ganancia Integral PID], [$K_i$], [0.08], [Anulación de error en régimen],
  [Ganancia Derivativa PID], [$K_d$], [0.25], [Amortiguamiento y anticipación a DoS],
  [Umbral Térmico de Hardware], [$T_("crit")$], [90.0], [°C (Disparo de señal PROCHOT\#)],
  [Degradación por Throttling], [$eta_("th")$], [0.60], [Reducción al 60% de capacidad]
)
]

== 4.2. Tablero de Control: Análisis Cronológico Segundo a Segundo
El log detallado segundo a segundo (`tablero_control.txt`) registra el comportamiento del lazo en cada instante clave:

=== Fase 1: Régimen Normal Inicial (Segundos 76 a 79)
Bajo tráfico ordinario (4600 a 4780 req/s) y temperatura de 40°C, la CPU opera en 2.40 GHz. El error oscila entre +1.6% y +2.3% (dentro de la banda de tolerancia). La señal de control es idénticamente nula ($u(t) = +0.000$), confirmando que la banda muerta evita conmutaciones del PLL:
```
[Seg 076] | CPU:  76.6% (3.83V) | Error:  +1.6% | Req: 4787 req/s | Temp: 38.9°C | DVFS: 2.40 GHz | u(t): +0.000 | [NORMAL]
[Seg 077] | CPU:  76.6% (3.83V) | Error:  +1.6% | Req: 4604 req/s | Temp: 40.8°C | DVFS: 2.40 GHz | u(t): +0.000 | [NORMAL]
[Seg 078] | CPU:  76.7% (3.84V) | Error:  +1.7% | Req: 4626 req/s | Temp: 40.1°C | DVFS: 2.40 GHz | u(t): +0.000 | [NORMAL]
[Seg 079] | CPU:  77.3% (3.86V) | Error:  +2.3% | Req: 4752 req/s | Temp: 38.8°C | DVFS: 2.40 GHz | u(t): +0.000 | [NORMAL]
```

=== Fase 2: Irrupción del Primer Ataque DoS (Segundos 80 a 91)
En el segundo 80 la carga se duplica abruptamente a 8725 req/s. Debido a la inercia dinámica de primer orden ($tau = 4.0 "s"$), el uso asciende progresivamente en rampa física (82.3%, 86.2%, 89.3%, 91.6% hasta 98.5% en el segundo 90). El PID responde aumentando de forma suave y escalonada el DVFS (2.45, 2.53, 2.62 hasta 3.56 GHz):
```
[Seg 080] | CPU:  82.3% (4.12V) | Error:  +7.3% | Req: 8725 req/s | Temp: 38.9°C | DVFS: 2.45 GHz | u(t): +0.051 | [ALERTA SOBRECARGA]
[Seg 081] | CPU:  86.2% (4.31V) | Error: +11.2% | Req: 8892 req/s | Temp: 41.4°C | DVFS: 2.53 GHz | u(t): +0.075 | [ALERTA SOBRECARGA]
[Seg 082] | CPU:  89.3% (4.46V) | Error: +14.3% | Req: 9108 req/s | Temp: 39.5°C | DVFS: 2.62 GHz | u(t): +0.092 | [ALERTA SOBRECARGA]
[Seg 083] | CPU:  91.6% (4.58V) | Error: +16.6% | Req: 9202 req/s | Temp: 38.9°C | DVFS: 2.72 GHz | u(t): +0.101 | [ALERTA SOBRECARGA]
[Seg 084] | CPU:  93.5% (4.67V) | Error: +18.5% | Req: 9209 req/s | Temp: 40.1°C | DVFS: 2.83 GHz | u(t): +0.108 | [ALERTA SOBRECARGA]
[Seg 085] | CPU:  94.9% (4.75V) | Error: +19.9% | Req: 8839 req/s | Temp: 40.6°C | DVFS: 2.94 GHz | u(t): +0.113 | [ALERTA SOBRECARGA]
[Seg 086] | CPU:  96.1% (4.80V) | Error: +21.1% | Req: 9283 req/s | Temp: 39.0°C | DVFS: 3.06 GHz | u(t): +0.118 | [ALERTA SOBRECARGA]
[Seg 087] | CPU:  96.9% (4.85V) | Error: +21.9% | Req: 8807 req/s | Temp: 41.1°C | DVFS: 3.18 GHz | u(t): +0.121 | [ALERTA SOBRECARGA]
[Seg 088] | CPU:  97.6% (4.88V) | Error: +22.6% | Req: 9210 req/s | Temp: 40.6°C | DVFS: 3.30 GHz | u(t): +0.123 | [ALERTA SOBRECARGA]
[Seg 089] | CPU:  98.1% (4.91V) | Error: +23.1% | Req: 9278 req/s | Temp: 39.0°C | DVFS: 3.43 GHz | u(t): +0.125 | [ALERTA SOBRECARGA]
[Seg 090] | CPU:  98.5% (4.93V) | Error: +23.5% | Req: 8728 req/s | Temp: 39.3°C | DVFS: 3.56 GHz | u(t): +0.127 | [ALERTA SOBRECARGA]
[Seg 091] | CPU:  87.1% (4.36V) | Error: +12.1% | Req: 4173 req/s | Temp: 40.9°C | DVFS: 3.60 GHz | u(t): +0.046 | [ALERTA SOBRECARGA]
```
Al cesar el ataque en el segundo 91, la inercia del sistema desacelera suavemente la CPU hacia la zona de ahorro.

=== Fase 3: Recuperación Post-Ataque DoS (Segundos 108 a 112)
En el segundo 111 el lazo confina el error en -3.7%, estabilizando la frecuencia en 2.27 GHz e inhibiendo la acción de control ($u = +0.000$):
```
[Seg 108] | CPU:  66.2% (3.31V) | Error:  -8.8% | Req: 4393 req/s | Temp: 39.8°C | DVFS: 2.37 GHz | u(t): -0.055 | [SUBUTILIZADO (AHORRO)]
[Seg 109] | CPU:  67.1% (3.35V) | Error:  -7.9% | Req: 4152 req/s | Temp: 39.3°C | DVFS: 2.32 GHz | u(t): -0.054 | [SUBUTILIZADO (AHORRO)]
[Seg 110] | CPU:  68.4% (3.42V) | Error:  -6.6% | Req: 4242 req/s | Temp: 41.1°C | DVFS: 2.27 GHz | u(t): -0.046 | [SUBUTILIZADO (AHORRO)]
[Seg 111] | CPU:  71.3% (3.57V) | Error:  -3.7% | Req: 4623 req/s | Temp: 40.5°C | DVFS: 2.27 GHz | u(t): +0.000 | [NORMAL]
[Seg 112] | CPU:  72.2% (3.61V) | Error:  -2.8% | Req: 4267 req/s | Temp: 39.0°C | DVFS: 2.27 GHz | u(t): +0.000 | [NORMAL]
```

#pagebreak()

=== Fase 4: Contingencia Térmica y Thermal Throttling (Segundos 137 a 164)
Entre los segundos 140 y 160 la temperatura trepa a 95°C. El hardware activa el estrangulamiento térmico, reduciendo la capacidad un 40% e imponiendo el techo seguro en *2.60 GHz*. La CPU evoluciona de forma continua hasta alcanzar el 99.9% bajo saturación física:
```
[Seg 137] | CPU:  77.1% (3.86V) | Error:  +2.1% | Req: 4203 req/s | Temp: 40.0°C | DVFS: 2.27 GHz | u(t): +0.000 | [NORMAL]
[Seg 138] | CPU:  76.6% (3.83V) | Error:  +1.6% | Req: 4251 req/s | Temp: 41.3°C | DVFS: 2.27 GHz | u(t): +0.000 | [NORMAL]
[Seg 139] | CPU:  75.7% (3.79V) | Error:  +0.7% | Req: 4116 req/s | Temp: 41.2°C | DVFS: 2.27 GHz | u(t): +0.000 | [NORMAL]
[Seg 140] | CPU:  81.1% (4.05V) | Error:  +6.1% | Req: 4370 req/s | Temp: 95.0°C | DVFS: 2.30 GHz | u(t): +0.035 | [CRÍTICO (THROTTLING)]
[Seg 141] | CPU:  85.3% (4.26V) | Error: +10.3% | Req: 4517 req/s | Temp: 95.4°C | DVFS: 2.36 GHz | u(t): +0.059 | [CRÍTICO (THROTTLING)]
[Seg 142] | CPU:  88.5% (4.43V) | Error: +13.5% | Req: 4771 req/s | Temp: 94.7°C | DVFS: 2.44 GHz | u(t): +0.082 | [CRÍTICO (THROTTLING)]
[Seg 143] | CPU:  91.1% (4.55V) | Error: +16.1% | Req: 4362 req/s | Temp: 95.1°C | DVFS: 2.54 GHz | u(t): +0.099 | [CRÍTICO (THROTTLING)]
[Seg 144] | CPU:  93.0% (4.65V) | Error: +18.0% | Req: 4534 req/s | Temp: 94.5°C | DVFS: 2.60 GHz | u(t): +0.106 | [CRÍTICO (THROTTLING)]
...
[Seg 158] | CPU:  99.8% (4.99V) | Error: +24.8% | Req: 4538 req/s | Temp: 94.8°C | DVFS: 2.60 GHz | u(t): +0.132 | [CRÍTICO (THROTTLING)]
[Seg 159] | CPU:  99.8% (4.99V) | Error: +24.8% | Req: 4329 req/s | Temp: 95.7°C | DVFS: 2.60 GHz | u(t): +0.132 | [CRÍTICO (THROTTLING)]
[Seg 160] | CPU:  99.9% (4.99V) | Error: +24.9% | Req: 4694 req/s | Temp: 95.3°C | DVFS: 2.60 GHz | u(t): +0.132 | [CRÍTICO (THROTTLING)]
[Seg 161] | CPU:  92.0% (4.60V) | Error: +17.0% | Req: 4180 req/s | Temp: 38.7°C | DVFS: 2.68 GHz | u(t): +0.077 | [ALERTA SOBRECARGA]
[Seg 162] | CPU:  86.8% (4.34V) | Error: +11.8% | Req: 4600 req/s | Temp: 39.9°C | DVFS: 2.74 GHz | u(t): +0.060 | [ALERTA SOBRECARGA]
[Seg 163] | CPU:  82.6% (4.13V) | Error:  +7.6% | Req: 4640 req/s | Temp: 40.4°C | DVFS: 2.78 GHz | u(t): +0.044 | [ALERTA SOBRECARGA]
[Seg 164] | CPU:  78.9% (3.95V) | Error:  +3.9% | Req: 4576 req/s | Temp: 39.8°C | DVFS: 2.78 GHz | u(t): +0.000 | [NORMAL]
```

== 4.3. Análisis de Curvas y Gráficos Formales
La @fig-simulacion presenta el registro temporal sincrónico de las variables a lo largo de los 300 segundos:

#figure(
  image("simulacion_cpu.png", width: 95%),
  caption: [Registro temporal de simulación (300 segundos). Gráfico superior: % CPU con zonas de tolerancia. Gráfico medio: Perturbaciones de tráfico DoS y temperatura. Gráfico inferior: Actuación DVFS.]
) <fig-simulacion>

El análisis cuantitativo de los registros ratifica el éxito del diseño:
- *Eficacia en Régimen Ordinario:* Durante el régimen normal, la CPU permaneció el *98.9% del tiempo* dentro de la banda de tolerancia ($plus.minus 5.0%$), con una media de *74.73%* y un error estacionario residual de apenas *-0.27%*.
- *Ahorro Energético Comprobado:* De los 185 ciclos de régimen ordinario, el actuador solo intervino en 2 ciclos (1.1% de intervenciones); en el 98.9% de los ciclos el sistema operó con $u(t) = 0$, demostrando que la banda muerta suprime el desgaste y la fatiga por conmutación del silicio.

#pagebreak()

== 4.4. Vistas de Zoom a Eventos de Perturbación
Para evaluar la respuesta dinámica transitoria con máxima resolución temporal, las @fig-zoom-dos y @fig-zoom-throt ilustran el comportamiento ampliado ante DoS y Throttling:

#figure(
  image("fig_zoom_dos.png", width: 95%),
  caption: [Detalle del primer ataque DoS ($t = 70$ a $125 "s"$). Obsérvese la aceleración en rampa del actuador DVFS hasta 3.60 GHz y la recuperación controlada hacia $t = 110 "s"$.]
) <fig-zoom-dos>

#figure(
  image("fig_zoom_throttling.png", width: 95%),
  caption: [Detalle de la contingencia térmica ($t = 130$ a $175 "s"$). Nótese la saturación del actuador en el límite de contingencia (2.60 GHz) y la inmediata normalización al cesar el recalentamiento.]
) <fig-zoom-throt>

== 4.5. Aplicativo Interactivo de Escritorio en Tiempo Real con Tkinter
Dando estricto cumplimiento al requerimiento de cátedra de incorporar un programa en lenguaje de alto nivel para verificar en tiempo real la funcionalidad del lazo, se desarrolló el aplicativo de escritorio `codigo/app.py` mediante *Tkinter* (biblioteca gráfica estándar de Python) con gráficos embebidos en vivo vía *Matplotlib* (`FigureCanvasTkAgg`).

La migración a una arquitectura nativa de escritorio basada en bucle de eventos (`after`) elimina las recargas de página propias de entornos web y brinda control fino de laboratorio sobre la planta:
- *Sintonización en Caliente sin Reinicio:* La modificación interactiva del Setpoint (40% a 90%), banda muerta ($plus.minus 0%$ a $plus.minus 10%$), ganancias PID ($K_p, K_i, K_d$), límites del actuador DVFS e inyección de perturbaciones se aplica inmediatamente en el siguiente ciclo de scan ($t + 1$) *sin reiniciar jamás la simulación ni borrar el historial*. Cada ajuste en vivo queda registrado en el tablero y marcado verticalmente sobre las curvas para auditar la respuesta transitoria exacta.
- *Escala Temporal Real Explícita y Control de Reproducción:* La interfaz exhibe en todo momento la relación física *$1 "paso" (Delta t) = 1.0 "segundo real"$* junto al reloj acumulado (`mm:ss`). Permite iniciar/reanudar, pausar en cualquier instante, avanzar paso a paso ($+1 "s"$ real), saltar bloques ($+60 "s"$), reproducir en *Tiempo Real 1:1* (`1x`, $1000 "ms/paso"$), en cámara lenta (`0.5x`) o acelerado (`2x` a `20x`) sin distorsionar la constante de tiempo $tau = 4.0 "s"$.
- *Inyección Flexible de Perturbaciones:* Soporta tanto inyección manual instantánea en vivo (interruptores para ataques DoS y falla térmica a 95°C) como ventanas programadas ($t_("inicio")$ y duración), configurables sin detener el ensayo.
- *Múltiples Simulaciones Simultáneas y Comparativas:* Incorpora tres capacidades integradas: (i) pestaña *Comparativa en Vivo (Lazo A vs. Lazo B)*, que ejecuta dos lazos independientes sincronizados segundo a segundo bajo idénticas perturbaciones con tabla de métricas en tiempo real (error medio $|e|$, porcentaje en banda, cantidad de conmutaciones DVFS y potencia cúbica relativa $f^3$) y escenarios prearmados (con vs. sin banda muerta, PID vs. solo proporcional, entre otros); (ii) pestaña *Comparativa de Corridas Guardadas (Snapshots)* para superponer múltiples ensayos completos; y (iii) botón *Nueva Ventana* para abrir instancias independientes en paralelo.
- *Ventana Deslizante y Exportación:* Horizonte dinámico seleccionable (últimos 100 s, 200 s, 300 s o historial completo), tablero cronológico en vivo y exportación directa a archivos CSV y TXT.

#pagebreak()

= 5. Conclusión y Criterio Ingenieril
El desarrollo de este Trabajo Práctico Integrador permitió diseñar, modelar y contrastar experimentalmente un sistema de control de lazo cerrado aplicado a una tecnología real de vanguardia en centros de datos: la administración dinámica de CPU mediante DVFS.

La aplicación de los conceptos canónicos de la Teoría de Control permitió arribar a las siguientes conclusiones ingenieriles:
- *Indispensabilidad del Lazo Cerrado:* Siendo la demanda de usuarios y las fallas de refrigeración fenómenos estrictamente estocásticos y no anticipables, un sistema en lazo abierto resultaría incapaz de evitar el colapso del procesador o la degradación de los servicios.
- *Eficacia de la Banda Muerta:* La inclusión de una zona muerta de tolerancia ($plus.minus 5.0%$) demostró ser una solución de compromiso óptima: amortigua las micro-fluctuaciones estocásticas de tráfico, reduce en más del 83% las intervenciones del actuador y suprime el desgaste del silicio sin sacrificar la estabilidad.
- *Saturación Física vs. Control Teórico:* Ningún controlador puede violar las leyes de conservación de energía y capacidad de silicio. Durante el Thermal Throttling, la restricción de hardware en 2.60 GHz satura el actuador. En la práctica profesional, el lazo de control debe complementarse con sistemas de monitoreo de segundo nivel que redirijan tráfico en la capa de red si la saturación se prolonga.
- *Sinergia con el Escalado Horizontal:* DVFS no compite con el balanceo horizontal entre servidores, sino que constituye su primer anillo de defensa: actúa en escalas de milisegundos a segundos para absorber el choque inicial de un ataque DoS, otorgando el tiempo necesario para que orquestadores como Kubernetes enciendan nuevos nodos de servidores.

= 6. Consideraciones Especiales

Para garantizar la confiabilidad operativa del procesador en el centro de datos o nodo de Edge Computing, el lazo de control principal de CPU (DVFS) se complementa con aspectos de sustentabilidad energética, resiliencia ante ciberataques e instrumentación avanzada basada en IoT industrial:

== 6.1. Eficiencia Energética y Ley de Potencia Cúbica
La potencia dinámica consumida por un procesador CMOS responde a la relación física:
$ P_("dinamica") = C dot (V_("core"))^2 dot f_("cpu") $

Dado que la tensión de núcleo se escala concomitantemente con la frecuencia ($V prop f$), la potencia dinámica disipada escala de forma aproximadamente *cúbica con la frecuencia* ($P prop f^3$). Reducir la frecuencia un 20% en momentos de baja demanda permite recortar el consumo eléctrico en casi un 45%, demostrando el impacto ecológico y financiero masivo del lazo cerrado en centros de cómputo.

== 6.2. Ciberseguridad y Resiliencia Activa ante DoS/DDoS
Desde la perspectiva de la seguridad informática, el lazo de control actúa como una línea de defensa activa ante ataques DoS/DDoS. La acción derivativa ($K_d$) detecta la tasa de variación instantánea del error ($partial e / partial t$), llevando de inmediato la CPU a Turbo Boost antes de que se desborden las colas del kernel, preservando la operatividad del sistema operativo mientras las defensas perimetrales (WAF/Firewalls) filtran el ataque.

== 6.3. Red de Sensores IoT para Telemetría Ambiental del Rack
Para robustecer la supervisión física del servidor en entornos de misión crítica, se incorpora una arquitectura de sensado IoT exterior e interior:
- *Nodo Concentrador IoT:* Basado en un microcontrolador industrial (ESP32 / Arduino MKR WiFi) conectado al chasis del servidor mediante canal serie y bus de instrumentación.
- *Sensores Físicos Ambientales:*
  - Sensor combinado *BME280 / DHT22* para el censado de temperatura ambiente y humedad relativa en los pasillos fríos/calientes del rack, evitando condensación o choque térmico.
  - Sensor radiométrico infrarrojo sin contacto *MLX90614* apuntado a los disipadores de los módulos reguladores de voltaje (*VRM*) de la placa madre, monitoreando el estrés térmico del circuito de potencia.
- *Transmisión por Protocolo IoT:* El concentrador publica las métricas físicas en tiempo real utilizando el protocolo ligero *MQTT* (Message Queuing Telemetry Transport) sobre TCP/IP con una cadencia de 1 Hz hacia un broker central (e.g., Eclipse Mosquitto), integrándose a tableros SCADA y sistemas de mantenimiento predictivo.

== 6.4. Actuación Física Complementaria ante Alerta Térmica Preventiva (80°C)
La protección térmica se desacopla en una estrategia de control en dos escalones jerárquicos:
+ *Nivel Preventivo IoT (80°C):* Cuando los sensores detectan que la temperatura del silicio o del VRM supera los 80°C (antes de alcanzar el umbral de emergencia de 90°C), el lazo de control notifica al broker IoT. Éste comanda actuadores electromecánicos auxiliares mediante un relé de estado sólido (*SSR*) o modulación de ancho de pulsos (*PWM de 25 kHz*):
  - Aceleración forzada al 100% de los ventiladores axiales del rack.
  - Apertura progresiva de electroválvulas solenoides del circuito de refrigeración líquida circulante, disipando calor antes de recurrir a la degradación de frecuencias.
+ *Nivel de Emergencia PROCHOT\# (90°C):* Si la contingencia persiste o falla la refrigeración forzada, el hardware de la CPU dispara la señal PROCHOT\#, degradando la capacidad de procesamiento al 60% y limitando la frecuencia a 2.60 GHz para impedir el daño irreversible de la unión PN de silicio.

== 6.5. Servidor como Edge Gateway para Tráfico Masivo IoT (Zero Packet Loss)
En infraestructuras de Industria 4.0, el nodo bajo control funciona como un *Edge Gateway* receptor de flujos de carga masivos provenientes de miles de sensores remotos distribuidos. La capacidad del lazo cerrado para adaptar el reloj de la CPU en milisegundos asegura la absorción de ráfagas estocásticas de datagramas MQTT/CoAP sin saturar los búferes de red del kernel, garantizando una tasa de pérdida de paquetes nula (*Zero Packet Loss*) y el cumplimiento estricto de acuerdos de nivel de servicio (SLA).

== 6.6. Declaración sobre el Uso de Inteligencia Artificial Generativa (IAG)
Para la asistencia en la elaboración de este Trabajo Final Integrador se utilizaron modelos de Inteligencia Artificial Generativa (*Gemini* y *ChatGPT*) como herramientas de apoyo puntual. Su uso estuvo orientado principalmente a la maquetación del documento en LaTeX/Typst, la revisión de redacción técnica y la aceleración en la codificación de la interfaz gráfica de escritorio en Tkinter y los scripts de graficación en Python (`matplotlib`). El aporte resultó valioso para agilizar la parte visual y de programación del simulador, permitiendo dedicar mayor tiempo al análisis del lazo de control. Sin embargo, se descartaron varias sugerencias iniciales de la IAG: entre ellas, formulaciones idealizadas que asumían estabilidad incondicional sin contemplar la saturación física del actuador DVFS (topes de $3.60$ GHz y $2.60$ GHz en _throttling_), propuestas de sintonización PID que introducían _chattering_ y debieron recalibrarse manualmente con la banda muerta de $plus.minus 5%$ y protección _anti-windup_, así como descripciones genéricas de arquitectura _cloud_ que se apartaban del foco estructural pedido por la cátedra.

#pagebreak()

= 7. Bibliografía y Referencias Técnicas

== 7.1. Bibliografía Académica de Teoría de Control
- *Ogata, Katsuhiko.* _Ingeniería de Control Moderna_. 5ta Edición, Pearson Educación, Madrid, 2010. (Capítulos de diseño de controladores PID, estabilidad en lazo cerrado y sistemas en tiempo discreto).
- *Kuo, Benjamin C.* _Sistemas de Control Automático_. 7ma Edición, Prentice Hall Hispanoamericana, México, 1996. (Capítulos sobre respuesta transitoria, error en estado estable y saturación de actuadores).
- *Áström, Karl J. & Hägglund, Tore.* _Advanced PID Control_. ISA - The Instrumentation, Systems, and Automation Society, 2006. (Fundamentos de bandas muertas y anti-windup).
- *Hellerstein, J. L., Diao, Y., Parekh, S., & Tilbury, D. M.* _Feedback Control of Computing Systems_. John Wiley & Sons, 2004.
- *Civale, Omar O.* _Material de Cátedra y Apuntes Teóricos de Teoría de Control y Tecnologías de Automatización_. UTN FRBA, 2024–2026.

== 7.2. Hojas de Datos (Datasheets) y Estándares de Hardware e IoT
- *IEEE Standards Association.* _IEEE Standard for an Architectural Framework for the Internet of Things (IoT)_. IEEE Std 2413-2019.
- *Microchip Technology Inc.* _MCP4725: 12-Bit Digital-to-Analog Converter with EEPROM Memory in SOT-23-6_. Datasheet DS22039D, 2009.
- *Intel Corporation.* _Intel® 64 and IA-32 Architectures Software Developer’s Manual. Volume 3B: System Programming Guide, Part 2_. Order Number 253669. (Especificación de contadores MSR, APERF, MPERF y señal PROCHOT\#).
- *Unified EFI Forum (UEFI).* _Advanced Configuration and Power Interface (ACPI) Specification_. Release 6.5, 2022. (Definición de estados de desempeño del procesador P-States).
- *Texas Instruments.* _LM2907/LM2917 Tachometer Speed Switch / Frequency to Voltage Converter_. Datasheet SNOSAC2C, 2013.
- *Bosch Sensortec.* _BME280 Combined humidity and pressure sensor_. Datasheet BST-BME280-DS002, 2021.
- *Melexis Technologies.* _MLX90614 Family Single and Dual Zone Infra-Red Thermometer in TO-39_. Datasheet Rev. 012, 2019.

== 7.3. Papers Científicos y Documentación Oficial de Sistemas
- *Lefurgy, C., Wang, X., & Ware, M.* _"Server-Level Power Control with Peak Power Tracking"_. IEEE Transactions on Computers, Vol. 57, No. 1, pp. 26-39, 2008.
- *Horvath, T., & Skadron, K.* _"Multi-Mode Energy Management for Multi-Tier Web Servers"_. Proceedings of PACT, 2008.
- *Linux Kernel Organization.* _CPU Performance Scaling (CPUFreq & Schedutil Governor)_. https://www.kernel.org/doc/html/latest/admin-guide/pm/cpufreq.html
- *ArchLinux Project.* _CPU frequency scaling documentation_. https://wiki.archlinux.org/title/CPU_frequency_scaling

== 7.4. Repositorio Oficial de Código Fuente y Artefactos
#v(0.5em)
#align(center)[
  #block(
    fill: luma(250),
    inset: 14pt,
    stroke: 0.5pt + luma(180),
    radius: 4pt,
    [
      #grid(
        columns: (1fr, auto),
        gutter: 20pt,
        align: (left + horizon, center),
        [
          *Repositorio Oficial del Proyecto en GitHub:*\
          #link("https://github.com/GonzaloGarmon/TDLA")[https://github.com/GonzaloGarmon/TDLA]\
          #v(4pt)
          #text(size: 8.5pt, fill: luma(70))[
            El repositorio aloja el código fuente completo (`codigo/simulacion.py`), el aplicativo de escritorio en tiempo real con Tkinter (`codigo/app.py`), el registro temporal completo (`simulacion/tablero_control.txt`) y las figuras en resolución nativa.
          ]
        ],
        [
          #image("qr_repo.png", width: 2.8cm)\
          #text(size: 7.5pt, fill: luma(90))[Acceso al Repositorio]
        ]
      )
    ]
  )
]
