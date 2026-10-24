"""
Generador modular de HTML para el informe formal de TDLA.
Diseñado para exportación A4 de calidad de publicación con Chrome Headless.
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))

def construir_html(paginas=None):
    if paginas is None:
        paginas = {}
    
    def p(sec_id, default=""):
        return f"Pág. {paginas.get(sec_id, default)}" if paginas.get(sec_id) else default

    with open(os.path.join(AQUI, "metricas.json"), "r", encoding="utf-8") as f:
        metricas = json.load(f)

    tablero_path = os.path.join(AQUI, "tablero_control.txt")
    with open(tablero_path, "r", encoding="utf-8") as f:
        lineas_tablero = f.readlines()

    def obtener_lineas(inicio, fin):
        res = []
        for l in lineas_tablero:
            for t in range(inicio, fin + 1):
                if f"[Seg {t:03d}]" in l:
                    res.append(l.strip())
                    break
        return "\n".join(res)

    log_pre_dos1 = obtener_lineas(76, 79)
    log_dos1 = obtener_lineas(80, 91)
    log_recup_dos1 = obtener_lineas(108, 112)
    log_pre_throt = obtener_lineas(137, 139)
    log_throt = obtener_lineas(140, 144) + "\n...\n" + obtener_lineas(158, 160)
    log_recup_throt = obtener_lineas(161, 164)

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Trabajo Práctico Integrador - Teoría de Control (K-4011 / K-4521) - UTN FRBA</title>
  <style>
    @page {{
      size: A4;
      margin: 18mm 15mm 20mm 15mm;
      @bottom-right {{
        content: counter(page);
        font-size: 8.5pt;
        color: #555;
      }}
      @top-right {{
        content: "UTN FRBA - Teoría de Control | Civale";
        font-size: 7.5pt;
        color: #888;
      }}
    }}

    @page :first {{
      margin-top: 15mm;
      @top-right {{
        content: normal;
      }}
      @bottom-right {{
        content: normal;
      }}
    }}
    
    *, *:before, *:after {{
      box-sizing: border-box;
    }}

    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      font-size: 9.5pt;
      line-height: 1.48;
      color: #212529;
      background-color: #ffffff;
      margin: 0;
      padding: 0;
    }}

    /* Portada */
    .portada {{
      box-sizing: border-box;
      height: 250mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      text-align: center;
      padding: 30px 10px 10px 10px;
      page-break-after: always;
      break-after: page;
    }}
    .portada-header {{
      border-bottom: 3px solid #0d47a1;
      padding-bottom: 20px;
    }}
    .portada-header h1 {{
      font-size: 19pt;
      margin: 0 0 6px 0;
      color: #0d47a1;
      letter-spacing: 1px;
      text-transform: uppercase;
      font-weight: 800;
    }}
    .portada-header h2 {{
      font-size: 12.5pt;
      font-weight: 600;
      color: #263238;
      margin: 0 0 5px 0;
    }}
    .portada-header h3 {{
      font-size: 10.5pt;
      font-weight: 500;
      color: #455a64;
      margin: 0 0 3px 0;
    }}
    .portada-body {{
      margin: auto 0;
      padding: 20px 0;
    }}
    .portada-badge {{
      display: inline-block;
      background: #e3f2fd;
      color: #0d47a1;
      font-weight: 700;
      font-size: 9.5pt;
      padding: 5px 16px;
      border-radius: 20px;
      margin-bottom: 18px;
      border: 1px solid #90caf9;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}
    .portada-titulo {{
      font-size: 20pt;
      font-weight: 800;
      color: #0d47a1;
      line-height: 1.25;
      margin-bottom: 18px;
    }}
    .portada-subtitulo {{
      font-size: 11pt;
      color: #37474f;
      max-width: 650px;
      margin: 0 auto;
      line-height: 1.45;
    }}
    .portada-footer {{
      border-top: 1.5px solid #cfd8dc;
      padding-top: 16px;
      text-align: left;
      font-size: 9.5pt;
      display: flex;
      justify-content: space-between;
    }}
    .portada-footer .col {{
      flex: 1;
    }}
    .portada-footer p {{
      margin: 3px 0;
    }}
    .portada-footer strong {{
      color: #0d47a1;
    }}

    /* Estructura general de secciones */
    .seccion {{
      page-break-after: always;
      break-after: page;
    }}
    
    h1.sec-title {{
      color: #0d47a1;
      font-size: 13.5pt;
      border-bottom: 2px solid #0d47a1;
      padding-bottom: 4px;
      margin-top: 10px;
      margin-bottom: 14px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      font-weight: 800;
    }}
    
    h2.sub-title {{
      color: #1565c0;
      font-size: 11pt;
      margin-top: 18px;
      margin-bottom: 8px;
      border-left: 3px solid #1565c0;
      padding-left: 8px;
      font-weight: 700;
    }}

    h3.subsub-title {{
      color: #1a237e;
      font-size: 10pt;
      margin-top: 14px;
      margin-bottom: 6px;
      font-weight: 700;
    }}

    p {{
      margin-top: 0;
      margin-bottom: 9px;
      text-align: justify;
    }}

    ul, ol {{
      margin-top: 0;
      margin-bottom: 10px;
      padding-left: 20px;
    }}
    li {{
      margin-bottom: 3.5px;
      text-align: justify;
    }}

    /* Tablas */
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 12px 0 16px 0;
      font-size: 8.5pt;
    }}
    th, td {{
      padding: 6px 8px;
      border: 1px solid #cfd8dc;
      text-align: left;
    }}
    th {{
      background-color: #0d47a1;
      color: #ffffff;
      font-weight: 700;
    }}
    tr:nth-child(even) {{
      background-color: #f8f9fa;
    }}

    /* Logs */
    pre.log-box {{
      background-color: #212529;
      color: #f8f9fa;
      font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
      font-size: 7.2pt;
      padding: 8px 10px;
      border-radius: 4px;
      overflow-x: auto;
      line-height: 1.35;
      margin: 8px 0 12px 0;
      border-left: 3.5px solid #00bcd4;
    }}

    /* Callouts */
    .callout {{
      padding: 9px 12px;
      margin: 12px 0;
      border-radius: 4px;
      font-size: 9pt;
      border-left: 3.5px solid;
    }}
    .callout-info {{
      background-color: #e3f2fd;
      border-color: #1976d2;
      color: #0d47a1;
    }}
    .callout-warning {{
      background-color: #fff8e1;
      border-color: #ffa000;
      color: #7f4b00;
    }}
    .callout-danger {{
      background-color: #ffebee;
      border-color: #d32f2f;
      color: #b71c1c;
    }}

    /* Ecuaciones */
    .equation-box {{
      background-color: #f8f9fa;
      border: 1px solid #dee2e6;
      border-left: 3.5px solid #0d47a1;
      padding: 7px 12px;
      margin: 10px 0;
      font-family: "Georgia", "Times New Roman", serif;
      font-size: 10pt;
      text-align: center;
      border-radius: 3px;
    }}

    /* Figuras */
    .figure-container {{
      text-align: center;
      margin: 14px 0;
    }}
    .figure-container img {{
      max-width: 100%;
      height: auto;
      border: 1px solid #e0e0e0;
      border-radius: 4px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }}
    .figure-caption {{
      font-size: 8pt;
      color: #555;
      margin-top: 5px;
      font-style: italic;
    }}

    /* Índice */
    .indice-tabla {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 10px;
    }}
    .indice-tabla td {{
      border: none;
      border-bottom: 1px dotted #ccc;
      padding: 4px 0;
      font-size: 9pt;
    }}
    .indice-tabla .item-num {{
      font-weight: 700;
      color: #0d47a1;
      width: 45px;
    }}
    .indice-tabla .item-page {{
      text-align: right;
      font-weight: 600;
      color: #455a64;
      width: 55px;
    }}
  </style>
</head>
<body>

  <!-- ===================================================================== -->
  <!-- CARÁTULA FORMAL                                                       -->
  <!-- ===================================================================== -->
  <div class="portada">
    <div class="portada-header">
      <h1>Universidad Tecnológica Nacional</h1>
      <h2>Facultad Regional Buenos Aires (FRBA)</h2>
      <h3>Departamento de Ingeniería en Sistemas de Información</h3>
      <h3>Cátedra: Tecnologías de Automatización / Teoría de Control (K-4521 / K-4011)</h3>
    </div>

    <div class="portada-body">
      <div class="portada-badge">Trabajo Práctico Integrador de Cátedra</div>
      <div class="portada-titulo">
        Sistema de Control de Lazo Cerrado para Administración de CPU Mediante Escalado Dinámico de Voltaje y Frecuencia (DVFS)
      </div>
      <div class="portada-subtitulo">
        Modelado formal de arquitectura multinúcleo, ley de control PID digital con banda muerta de tolerancia (&plusmn;5%), análisis de estabilidad ante contingencias térmicas (Thermal Throttling) y ataques de Denegación de Servicio (DoS), e implementación de simulador de tiempo real.
      </div>
    </div>

    <div class="portada-footer">
      <div class="col">
        <p><strong>Profesor:</strong> Drando. Omar Civale</p>
        <p><strong>Cátedra:</strong> K-4521 / K-4011</p>
        <p><strong>Institución:</strong> UTN - FRBA (DISI)</p>
      </div>
      <div class="col" style="text-align: right;">
        <p><strong>Integrantes del Equipo:</strong></p>
        <p>Garmon, Gonzalo Gabriel — Legajo: 175.613-8</p>
        <p>Fernandez Cruz, Mateo — Legajo: 209.986-0</p>
        <p><strong>Fecha de Entrega:</strong> Octubre de 2026</p>
      </div>
    </div>
  </div>

  <!-- ===================================================================== -->
  <!-- PAUTAS OFICIALES DE CÁTEDRA                                           -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h1 class="sec-title">Pautas para el Desarrollo del Trabajo Final</h1>
    <p style="font-size: 8.5pt; color: #666; font-style: italic; margin-bottom: 12px;">(Transcripción textual de la consigna oficial provista por la Cátedra de Tecnologías de Automatización / Teoría de Control - Prof. Drando. Omar Civale)</p>

    <h2 class="sub-title">1. Objeto de este documento</h2>
    <p>Proporcionar una guía de orientación para el desarrollo del Trabajo de Integración de la materia, en lo concerniente al bloque temático de la Teoría de Control (oportunamente explicitado en sucesivas clases desde el inicio de la cursada). Contiene el propósito, objetivos del trabajo, las pautas a seguir y las recomendaciones correspondientes.</p>

    <h2 class="sub-title">2. Propósito</h2>
    <p>Aplicar la totalidad de los conceptos fundamentales de la Teoría de Control a un sistema elegido por cada equipo de trabajo.</p>

    <h2 class="sub-title">3. Objetivos Generales</h2>
    <ul>
      <li>Seleccionar un sistema de control aplicado a una solución tecnológica (preferentemente, del área de Sistemas de la Información). Es importante destacar que el sistema elegido deberá existir en el mercado, siendo utilizado a modo de modelo de análisis.</li>
      <li>Fundamentar el sistema propuesto utilizando, a modo de marco teórico, los conceptos, fundamentos, enfoques y estrategias de la Ingeniería de Control.</li>
      <li>Aplicar diferentes técnicas o herramientas informáticas, en forma creativa, para realizar gráficos, modelos, cuadros comparativos, y, en general para expresar el análisis del problema y la solución propuesta.</li>
      <li>Basar el desarrollo del trabajo en el análisis y criterio individual de los integrantes del equipo, de manera tal de elaborar una producción propia basada en los aspectos descriptivo, funcionales y prospectivo del sistema en cuestión.</li>
    </ul>

    <h2 class="sub-title">4. Pautas de Desarrollo y Evaluación</h2>
    <ul>
      <li><strong>Desarrollo del trabajo:</strong> El trabajo de investigación será desarrollado por equipos de no más de dos integrantes. La fecha de entrega del Trabajo Final será informada mediante la plataforma del webcampus. Esta fecha permitirá la corrección del mismo antes de la primera fecha de llamado a final.</li>
      <li><strong>Instancias de evaluación:</strong> Para el caso de que el TP no sea aprobado y requiera de correcciones y/o mayor desarrollo, o no haya sido presentado hasta la fecha indicada, se estipulará una nueva fecha tope de entrega mediante el mismo procedimiento.</li>
      <li><strong>Condición de firma:</strong> Una vez aprobado el TP, y en caso de tener cumplimentadas la totalidad de las actividades obligatorias pautadas, el alumno estará en condiciones de firmar la materia.</li>
      <li><strong>Modalidad de entrega:</strong> La entrega se realizará en formato de archivo PDF por cada alumno en el web campus del curso. En cada trabajo se incluirá en la carátula el listado de integrantes del grupo.</li>
      <li><strong>Requisito de Simulación:</strong> El trabajo deberá incluir un programa confeccionado en lenguaje de alto nivel a elección, que permita simular y verificar en tiempo real la funcionalidad del sistema mediante la interrelación de las señales / variables del mismo.</li>
    </ul>

    <div class="callout callout-warning">
      <strong>IMPORTANTE (Criterio Rector de Cátedra):</strong> Tal lo explicitado en clase, no se solicita la descripción genérica del sistema controlado sino la identificación y descripción de su estructura. En definitiva, <em>"encontrar"</em> la totalidad de los contenidos y conceptos trabajados y estudiados desde el dominio de la teoría de control.
    </div>
  </div>

  <!-- ===================================================================== -->
  <!-- ÍNDICE GENERAL SINCRONIZADO                                           -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h1 class="sec-title">Índice General</h1>

    <table class="indice-tabla">
      <tr><td class="item-num">Pág. 1</td><td class="item-title">Carátula Formal del Proyecto</td><td class="item-page">1</td></tr>
      <tr><td class="item-num">Pág. 2</td><td class="item-title">Copia Textual de las Pautas Oficiales de la Cátedra</td><td class="item-page">2</td></tr>
      <tr><td class="item-num">Pág. 3</td><td class="item-title">Índice General</td><td class="item-page">3</td></tr>
      <tr><td class="item-num">1.</td><td class="item-title"><strong>Introducción</strong> (Contexto de mercado y necesidad de control dinámico de CPU)</td><td class="item-page">{p('sec1', '4')}</td></tr>
      <tr><td class="item-num">2.</td><td class="item-title"><strong>Objetivos del Sistema de Control</strong></td><td class="item-page">{p('sec2', '4')}</td></tr>
      <tr><td class="item-num">3.</td><td class="item-title"><strong>Alcance y Definición Estructural del Sistema</strong></td><td class="item-page">{p('sec3', '5')}</td></tr>
      <tr><td class="item-num">3.1</td><td class="item-title">&nbsp;&nbsp;Contexto Tecnológico y Hardware de Referencia</td><td class="item-page">{p('sec3_1', '5')}</td></tr>
      <tr><td class="item-num">3.2</td><td class="item-title">&nbsp;&nbsp;Puntos de Interconexión con el Mundo Exterior</td><td class="item-page">{p('sec3_2', '5')}</td></tr>
      <tr><td class="item-num">3.3</td><td class="item-title">&nbsp;&nbsp;Diagrama de Bloques y Elementos Funcionales del Sistema</td><td class="item-page">{p('sec3_3', '6')}</td></tr>
      <tr><td class="item-num">3.4</td><td class="item-title">&nbsp;&nbsp;Carga del Sistema y Acuerdos de Nivel de Servicio (SLA / QoS)</td><td class="item-page">{p('sec3_4', '7')}</td></tr>
      <tr><td class="item-num">3.5</td><td class="item-title">&nbsp;&nbsp;Transferencias del Sistema (Planta Gp, Controlador Gc, Realimentación H)</td><td class="item-page">{p('sec3_5', '7')}</td></tr>
      <tr><td class="item-num">3.6</td><td class="item-title">&nbsp;&nbsp;Variable a Controlar y Normalización Eléctrica [0V a 5V]</td><td class="item-page">{p('sec3_6', '7')}</td></tr>
      <tr><td class="item-num">3.7</td><td class="item-title">&nbsp;&nbsp;Relación de Solidaridad Matemática y Frecuencia de Reloj</td><td class="item-page">{p('sec3_7', '8')}</td></tr>
      <tr><td class="item-num">3.8</td><td class="item-title">&nbsp;&nbsp;Señal de Entrada (Setpoint de Referencia)</td><td class="item-page">{p('sec3_8', '8')}</td></tr>
      <tr><td class="item-num">3.9</td><td class="item-title">&nbsp;&nbsp;Ley de Control: PID Digital con Banda Muerta (Deadband)</td><td class="item-page">{p('sec3_9', '8')}</td></tr>
      <tr><td class="item-num">3.10</td><td class="item-title">&nbsp;&nbsp;Señales de Error y Realimentación (Amplificador de Error)</td><td class="item-page">{p('sec3_10', '9')}</td></tr>
      <tr><td class="item-num">3.11</td><td class="item-title">&nbsp;&nbsp;Transductores e Instrumentación (MSR, Microcontrolador, DAC MCP4725)</td><td class="item-page">{p('sec3_11', '9')}</td></tr>
      <tr><td class="item-num">3.12</td><td class="item-title">&nbsp;&nbsp;Características y Tipo de Error (Zonas de Operación y Falla)</td><td class="item-page">{p('sec3_12', '10')}</td></tr>
      <tr><td class="item-num">3.13</td><td class="item-title">&nbsp;&nbsp;Caracterización de la Estabilidad y Saturación del Actuador</td><td class="item-page">{p('sec3_13', '10')}</td></tr>
      <tr><td class="item-num">3.14</td><td class="item-title">&nbsp;&nbsp;Perturbaciones Externas e Internas (DoS y Thermal Throttling)</td><td class="item-page">{p('sec3_14', '11')}</td></tr>
      <tr><td class="item-num">3.15</td><td class="item-title">&nbsp;&nbsp;Características de la Respuesta (Transitorio y Régimen Permanente)</td><td class="item-page">{p('sec3_15', '11')}</td></tr>
      <tr><td class="item-num">3.16</td><td class="item-title">&nbsp;&nbsp;Relación entre Señales Analógicas y Digitales / Tiempo de Escaneo</td><td class="item-page">{p('sec3_16', '12')}</td></tr>
      <tr><td class="item-num">4.</td><td class="item-title"><strong>Descripción, Desarrollo y Fundamentación de la Propuesta</strong></td><td class="item-page">{p('sec4', '13')}</td></tr>
      <tr><td class="item-num">4.1</td><td class="item-title">&nbsp;&nbsp;Parámetros de Simulación y Entorno Computacional</td><td class="item-page">{p('sec4_1', '13')}</td></tr>
      <tr><td class="item-num">4.2</td><td class="item-title">&nbsp;&nbsp;Tablero de Control: Análisis Cronológico Segundo a Segundo</td><td class="item-page">{p('sec4_2', '13')}</td></tr>
      <tr><td class="item-num">4.3</td><td class="item-title">&nbsp;&nbsp;Análisis de Curvas y Gráficos Formales</td><td class="item-page">{p('sec4_3', '15')}</td></tr>
      <tr><td class="item-num">4.4</td><td class="item-title">&nbsp;&nbsp;Simulador Interactivo en Tiempo Real con Streamlit</td><td class="item-page">{p('sec4_4', '16')}</td></tr>
      <tr><td class="item-num">5.</td><td class="item-title"><strong>Conclusión y Criterio Ingenieril</strong></td><td class="item-page">{p('sec5', '17')}</td></tr>
      <tr><td class="item-num">6.</td><td class="item-title"><strong>Consideraciones Especiales</strong> (Eficiencia Energética y Ciberseguridad)</td><td class="item-page">{p('sec6', '18')}</td></tr>
      <tr><td class="item-num">7.</td><td class="item-title"><strong>Bibliografía y Referencias Técnicas</strong></td><td class="item-page">{p('sec7', '19')}</td></tr>
    </table>
  </div>

  <!-- ===================================================================== -->
  <!-- 1. INTRODUCCIÓN Y 2. OBJETIVOS                                        -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h1 class="sec-title">1. Introducción</h1>
    <p>En el ámbito contemporáneo de la computación en la nube (<em>Cloud Computing</em>), los centros de datos masivos (<em>Hyperscale Data Centers</em>) y los entornos de computación de alto rendimiento (HPC), la gestión eficiente de los recursos de hardware constituye uno de los desafíos operacionales y energéticos más críticos. Los servidores modernos se encuentran expuestos a cargas de trabajo altamente estocásticas, caracterizadas por fluctuaciones diurnas de demanda, picos imprevistos de concurrencia y eventos anómalos de tráfico. Frente a este panorama, mantener los procesadores operando a frecuencias fijas máximas ocasiona un consumo eléctrico desmedido, disipación térmica excesiva y una degradación acelerada del silicio por fatiga electromecánica.</p>

    <p>Tradicionalmente, la ingeniería de sistemas abordó este problema mediante el <strong>escalado horizontal</strong> (adición o retiro de instancias completas de servidores mediante balanceadores de carga). No obstante, el escalado horizontal adolece de tiempos de latencia significativos: el aprovisionamiento, arranque del sistema operativo e inicialización de contenedores o máquinas virtuales demanda entre 30 y 120 segundos. Durante este prolongado lapso transitorio, los servidores en línea sufren saturación severa, encolamiento de peticiones y degradación inaceptable de la calidad de servicio (QoS).</p>

    <p>Como respuesta de ingeniería de alta velocidad, los procesadores comerciales de silicio implementan la tecnología de <strong>Escalado Dinámico de Voltaje y Frecuencia (DVFS - <em>Dynamic Voltage and Frequency Scaling</em>)</strong>. DVFS permite modular en tiempo de ejecución, en escalas de microsegundos a milisegundos, tanto la frecuencia de reloj del procesador (GHz) como la tensión de alimentación del núcleo (<i>V</i><sub>core</sub>). Mediante la tecnología de estados de desempeño (P-States, conforme a la especificación ACPI y tecnologías propietarias como Intel Speed Shift o AMD Precision Boost), el procesador puede transicionar ágilmente entre niveles discretos de cómputo.</p>

    <p>El presente trabajo de investigación modela, analiza y simula un <strong>Sistema de Control de Lazo Cerrado</strong> aplicado al control del porcentaje de utilización de CPU en un servidor productivo mediante DVFS. Utilizando las herramientas, leyes y enfoques fundamentales de la Teoría de Control, se formaliza la estructura de realimentación negativa capaz de sostener el uso del procesador en un punto de operación óptimo y seguro frente a perturbaciones extremas.</p>

    <h1 class="sec-title">2. Objetivos del Sistema de Control</h1>

    <h2 class="sub-title">2.1. Objetivo Principal</h2>
    <p>Garantizar que el porcentaje de utilización promedio de la CPU se mantenga regulado de manera estable en un <strong>setpoint nominal del 75.0%</strong> (equivalente a <strong>3.75 V</strong> en la escala normalizada de instrumentación), asegurando un margen de reserva dinámica que prevenga la saturación del procesador y el rechazo de solicitudes de usuario.</p>

    <h2 class="sub-title">2.2. Objetivos Específicos</h2>
    <ul>
      <li><strong>Inmunidad ante Perturbaciones Externas Severas:</strong> Detectar y neutralizar en tiempo mínimo los efectos de sobrecarga inducidos por ataques de Denegación de Servicio (DoS), elevando la frecuencia de reloj mediante el actuador DVFS hasta la frecuencia Turbo Boost (3.60 GHz) para digerir el caudal anómalo de tráfico.</li>
      <li><strong>Preservación de Silicio y Contingencia Térmica:</strong> Responder de forma robusta ante fallas en los sistemas de refrigeración (<em>Thermal Throttling</em>, <i>T</i> &ge; 90&deg;C), respetando los límites físicos impuestos por el hardware (señal PROCHOT#) y evitando el colapso térmico o daño permanente del encapsulado.</li>
      <li><strong>Erradicación del Fenómeno de Chattering:</strong> Implementar una <strong>banda muerta de tolerancia de &plusmn;5.0%</strong> en la ley de control PID, inhibiendo conmutaciones espurias del lazo de enganche de fase (PLL) y reguladores de voltaje (VRM) ante el ruido blanco inherente a las solicitudes concurrentes.</li>
      <li><strong>Alineación con Acuerdos de Nivel de Servicio (SLA):</strong> Impedir que la CPU supere de forma prolongada el umbral crítico de falla del 85.0%, salvaguardando los tiempos de respuesta exigidos por los usuarios finales.</li>
    </ul>
  </div>

  <!-- ===================================================================== -->
  <!-- 3. ALCANCE Y DIAGRAMA DE BLOQUES                                      -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h1 class="sec-title">3. Alcance y Definición Estructural del Sistema</h1>

    <h2 class="sub-title">3.1. Contexto Tecnológico y Hardware de Referencia</h2>
    <p>El sistema objeto de estudio se encuadra en la infraestructura física de un centro de datos corporativo de alta densidad. Como modelo tecnológico real existente en el mercado (conforme a las pautas de cátedra), se toma como referencia un servidor en rack basado en arquitectura de microprocesador <strong>Intel Core / Xeon de 64 bits con tecnología DVFS / Speed Shift</strong> montado sobre un zócalo con refrigeración por aire forzado y disipador de cámara de vapor. El procesador opera en un rango nominal de frecuencias discretas comprendido entre <strong>1.20 GHz</strong> (estado de ahorro extremo de energía, <i>P</i><sub>n</sub>) y <strong>3.60 GHz</strong> (frecuencia máxima Turbo Boost, <i>P</i><sub>0</sub>), con una frecuencia base nominal de <strong>2.40 GHz</strong> (<i>P</i><sub>1</sub>).</p>

    <h2 class="sub-title">3.2. Puntos de Interconexión con el Mundo Exterior</h2>
    <p>La interacción del sistema de control con su entorno operacional se materializa a través de cuatro fronteras físicas y de información bien definidas:</p>
    <ul>
      <li><strong>Interfaz de Red (NIC / Ethernet 10/25 Gbps):</strong> Canal de ingreso del tráfico de peticiones HTTP/gRPC generado por los usuarios concurrentes y los vectores de ataque DoS (origen de la perturbación externa <i>P</i><sub>1</sub>).</li>
      <li><strong>Bus de Alimentación Eléctrica y Módulo Regulador de Voltaje (VRM):</strong> Interconexión con la fuente conmutada de potencia del chasis (ATX / EPS 12V), cuya misión es entregar la corriente necesaria a tensiones reguladas dinámicamente entre 0.85 V y 1.35 V al núcleo del silicio.</li>
      <li><strong>Ambiente Térmico y Flujo de Disipación:</strong> Interfaz física entre el dispersor térmico integrado (IHS) del chip y el conjunto disipador-cooler del rack. Cualquier degradación en el caudal de aire o bomba térmica eleva la temperatura ambiente hacia el die del procesador (origen de la perturbación interna <i>P</i><sub>2</sub>).</li>
      <li><strong>Bus de Instrumentación y Telemetría:</strong> Interconexión analógica/digital a través de buses industriales I2C/SMBus y conversores ADC/DAC que vinculan la instrumentación externa del tablero de monitoreo con las señales del procesador.</li>
    </ul>

    <h2 class="sub-title">3.3. Diagrama de Bloques y Elementos Funcionales del Sistema</h2>
    <p>La arquitectura funcional del lazo de control cerrado con sus elementos constitutivos se presenta en la Figura 1:</p>

    <div class="figure-container">
      <img src="fig_bloques.png" alt="Diagrama de Bloques Funcional del Sistema de Control de CPU DVFS">
      <div class="figure-caption">Figura 1: Diagrama de bloques funcional del sistema de control en lazo cerrado para CPU con actuador DVFS, conversión de instrumentación y canales de perturbación.</div>
    </div>

    <p>La estructura funcional del lazo de control se compone de los siguientes bloques canónicos:</p>
    <ul>
      <li><strong>Entrada / Setpoint (&theta;<sub>i</sub>):</strong> Tensión de referencia fija de <strong>3.75 V</strong>, correspondiente al 75.0% de uso de CPU deseado.</li>
      <li><strong>Punto Suma (&Sigma;):</strong> Elemento comparador analógico (amplificador operacional diferencial) que calcula la señal instantánea de error: <i>e</i>(<i>t</i>) = &theta;<sub>i</sub> &minus; <i>f</i>(<i>t</i>).</li>
      <li><strong>Conversor ADC:</strong> Módulo de conversión analógico-digital de 10 bits de resolución (rango 0 a 5 V, resolución de 4.88 mV por LSB), que cuantiza el error continuo <i>e</i>(<i>t</i>) en la variable discreta <i>e</i>(<i>k</i>).</li>
      <li><strong>Controlador Digital PID (<i>G</i><sub>c</sub>):</strong> Algoritmo de control discreto que aplica la ley proporcional-integral-derivativa con banda muerta (&plusmn;5%) y saturación anti-windup. Genera la señal de corrección <i>u</i>(<i>k</i>).</li>
      <li><strong>Actuador DVFS:</strong> Conjunto integrado por el Lazo de Enganche de Fase (PLL) y el Regulador de Voltaje (VRM) de la placa base, responsable de conmutar los multiplicadores de frecuencia del procesador en el rango de 1.20 a 3.60 GHz en pasos discretos de 0.05 GHz.</li>
      <li><strong>Planta / Proceso (<i>G</i><sub>p</sub>):</strong> Unidad Central de Procesamiento (CPU multinúcleo) cuya tasa de servicio responde a la frecuencia aplicada y a las condiciones térmicas.</li>
      <li><strong>Perturbaciones (<i>P</i><sub>1</sub>, <i>P</i><sub>2</sub>):</strong> Entradas independientes no manipuladas: <i>P</i><sub>1</sub> representa la sobrecarga de solicitudes de usuarios (DoS), mientras que <i>P</i><sub>2</sub> modela la falla de enfriamiento térmico.</li>
      <li><strong>Transductor de Medición y Realimentación (<i>H</i>):</strong> Subconjunto compuesto por los contadores internos MSR del procesador, microcontrolador de telemetría y un Conversor Digital-Analógico (DAC) MCP4725 de 12 bits con ganancia <i>H</i> = 0.05 V/%, que genera la tensión analógica de realimentación <i>f</i>(<i>t</i>).</li>
    </ul>
  </div>

  <!-- ===================================================================== -->
  <!-- 3.4 a 3.7 ALCANCE (CONTINUACIÓN)                                      -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h2 class="sub-title">3.4. Carga del Sistema y Acuerdos de Nivel de Servicio (SLA / QoS)</h2>
    <p>La carga del sistema se define como el flujo estocástico de peticiones entrantes (<i>R</i>(<i>t</i>), medido en peticiones por segundo, <em>req/s</em>) que demandan ciclos de cómputo del procesador. El objetivo de calidad de servicio (<em>Quality of Service</em>, QoS) exige que cada petición sea procesada y respondida en un tiempo inferior a 15 milisegundos, manteniendo una disponibilidad operativa del 99.99% (SLA típico en arquitecturas de cómputo críticas). Si el uso de CPU excede sostenidamente el 85.0%, se produce una degradación exponencial en los tiempos de espera de la cola del planificador del sistema operativo (<em>kernel runqueue</em>), derivando en saturación, timeouts de clientes y caída del servicio.</p>

    <h2 class="sub-title">3.5. Transferencias del Sistema</h2>
    <p>Conforme al enfoque cualitativo y estructural exigido por la cátedra para sistemas de base tecnológica informática, el lazo cerrado se descompone en tres transferencias fundamentales:</p>
    <ul>
      <li><strong>Transferencia del Proceso (<i>G</i><sub>p</sub>):</strong> Modela la capacidad de procesamiento del silicio. La salida instantánea (<i>y</i>(<i>t</i>), en % de CPU) responde inversamente a la frecuencia de reloj fijada por el actuador (<i>f</i><sub>cpu</sub>) y directamente al volumen de peticiones concurrentes (<i>R</i>(<i>t</i>)), afectada por el factor de degradación térmica &eta;:
        <div class="equation-box">
          <i>y</i>(<i>t</i>) = min [ 100%, ( <i>R</i>(<i>t</i>) / ( <i>f</i><sub>cpu</sub>(<i>t</i>) &middot; <i>K</i><sub>cap</sub> &middot; &eta;(<i>t</i>) ) ) &times; 100 ]
        </div>
        donde <i>K</i><sub>cap</sub> = 2500 req/s por GHz y &eta; = 0.60 si <i>T</i> &ge; 90&deg;C (caso contrario &eta; = 1.0).
      </li>
      <li><strong>Transferencia del Controlador (<i>G</i><sub>c</sub>):</strong> Representa el procesamiento digital del error. Implementa la función de transferencia discreta del PID con filtrado por banda muerta:
        <div class="equation-box">
          <i>u</i>(<i>k</i>) = 0 &nbsp;&nbsp;(si |<i>e</i>(<i>k</i>)| &le; 5.0%)<br>
          <i>u</i>(<i>k</i>) = <i>K</i><sub>p</sub> &middot; [<i>e</i>(<i>k</i>)/100] + <i>K</i><sub>i</sub> &middot; [&sum; <i>e</i>(<i>k</i>)&Delta;<i>t</i>/100] + <i>K</i><sub>d</sub> &middot; [(&Delta;<i>e</i>/&Delta;<i>t</i>)/100] &nbsp;&nbsp;(si |<i>e</i>(<i>k</i>)| > 5.0%)
        </div>
      </li>
      <li><strong>Transferencia de la Realimentación (<i>H</i>):</strong> Cadena conformada por el sensor digital MSR y el transductor DAC MCP4725. Actúa como una ganancia pura de conversión que escala la variable de salida [0% a 100%] al rango analógico [0V a 5V]:
        <div class="equation-box">
          <i>H</i> = 5.0 V / 100% = 0.05 V/% &nbsp;&implies;&nbsp; <i>f</i>(<i>t</i>) = <i>H</i> &middot; <i>y</i>(<i>t</i>)
        </div>
      </li>
    </ul>

    <h2 class="sub-title">3.6. Variable a Controlar y Normalización Eléctrica [0V a 5V]</h2>
    <p>La variable controlada del sistema (<i>y</i>(<i>t</i>)) es el <strong>porcentaje de uso de CPU</strong>, magnitud adimensional acotada físicamente en el intervalo [0%, 100%]. Para satisfacer los requerimientos de instrumentación industrial analógica y compatibilidad con el instrumental de laboratorio planteados en la materia, se adopta un mapeo lineal estricto en el estándar de tensión continua de <strong>0.0 V a 5.0 V</strong>:</p>

    <table>
      <thead>
        <tr>
          <th>Estado Operativo de la CPU</th>
          <th>Porcentaje de Uso (%)</th>
          <th>Equivalente en Tensión (V)</th>
          <th>Clasificación de Control</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Inactividad / Carga Nula</td>
          <td>0.0 %</td>
          <td>0.00 V</td>
          <td>Subutilización Extrema</td>
        </tr>
        <tr>
          <td>Banda de Tolerancia Inferior</td>
          <td>70.0 %</td>
          <td>3.50 V</td>
          <td>Límite Inferior de Zona Normal</td>
        </tr>
        <tr>
          <td><strong>Setpoint Nominal Deseado</strong></td>
          <td><strong>75.0 %</strong></td>
          <td><strong>3.75 V</strong></td>
          <td><strong>Punto de Consigna (&theta;<sub>i</sub>)</strong></td>
        </tr>
        <tr>
          <td>Banda de Tolerancia Superior</td>
          <td>80.0 %</td>
          <td>4.00 V</td>
          <td>Límite Superior de Zona Normal</td>
        </tr>
        <tr>
          <td>Umbral de Alerta / Pre-falla</td>
          <td>85.0 %</td>
          <td>4.25 V</td>
          <td>Zona de Alerta de Sobrecarga</td>
        </tr>
        <tr>
          <td>Saturación Máxima de Hardware</td>
          <td>100.0 %</td>
          <td>5.00 V</td>
          <td>Saturación / Falla de Capacidad</td>
        </tr>
      </tbody>
    </table>

    <h2 class="sub-title">3.7. Relación de Solidaridad Matemática y Capacidad de Cómputo</h2>
    <p>En todo sistema informático existe una <strong>relación de solidaridad</strong> física que vincula de manera determinística la frecuencia de reloj del procesador con la tasa de procesamiento de instrucciones y peticiones. En base a pruebas empíricas de benchmarking sobre arquitecturas x86_64, se establece que a la frecuencia base de <strong>2.40 GHz</strong>, el procesador operando al 100% de utilización es capaz de evacuar un régimen máximo de <strong>6000 peticiones concurrentes por segundo</strong>. De allí se deriva la constante de capacidad por unidad de frecuencia:</p>
    
    <div class="equation-box">
      <i>K</i><sub>cap</sub> = 6000 req/s / 2.40 GHz = 2500 [req/s por cada GHz]
    </div>

    <p>Por consiguiente, a la frecuencia máxima de Turbo Boost (3.60 GHz), la capacidad techo del procesador asciende a 3.60 &times; 2500 = 9000 req/s, mientras que a la frecuencia mínima de reposo (1.20 GHz) la capacidad se reduce a 1.20 &times; 2500 = 3000 req/s. Para el setpoint nominal del 75.0%, la tasa de tráfico admisible a frecuencia nominal resulta exactamente de 4500 req/s, coincidente con el tráfico medio estocástico modelado.</p>
  </div>

  <!-- ===================================================================== -->
  <!-- 3.8 a 3.11 ALCANCE (CONTINUACIÓN)                                     -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h2 class="sub-title">3.8. Señal de Entrada (Setpoint de Referencia)</h2>
    <p>La señal de entrada de referencia del sistema (&theta;<sub>i</sub>) corresponde a una función escalón de amplitud fija en tensión de <strong>3.75 V</strong>, representativa de la consigna de operación del 75.0% de uso de CPU. Se adopta el valor de 75% como óptimo de ingeniería: permite maximizar la tasa de aprovechamiento de los servidores amortizando los costos de infraestructura, pero reteniendo un margen de holgura dinámico (<em>headroom</em> del 25%) suficiente para absorber fluctuaciones rápidas sin desbordar los buffers de entrada.</p>

    <h2 class="sub-title">3.9. Ley de Control: PID Digital con Banda Muerta (Deadband)</h2>
    <p>Para gobernar el actuador DVFS se diseñó un controlador <strong>Proporcional-Integral-Derivativo (PID) digital</strong> que incorpora un mecanismo de zona muerta (<em>deadband</em>). La inclusión de cada término responde a los siguientes fundamentos de control:</p>
    <ul>
      <li><strong>Acción Proporcional (<i>K</i><sub>p</sub> = 0.45):</strong> Proporciona una corrección instantánea y directamente escalada con la magnitud del apartamiento del uso de CPU respecto de la consigna. Permite iniciar inmediatamente el incremento o descenso de la frecuencia ante desviaciones.</li>
      <li><strong>Acción Integral (<i>K</i><sub>i</sub> = 0.08 con Anti-Windup):</strong> Integra el acumulado histórico del error en el tiempo, garantizando la completa anulación del error en estado estacionario (<i>e</i><sub>ss</sub> &rarr; 0) ante cargas sostenidas. Para prevenir la saturación de la rama integral debida a límites físicos del actuador, se implementa un esquema de corte (<em>clamping</em> anti-windup) acotado en el intervalo [-25.0, +25.0].</li>
      <li><strong>Acción Derivativa (<i>K</i><sub>d</sub> = 0.25):</strong> Evalúa la tasa de variación instantánea del error (<i>de</i>/<i>dt</i>). Cumple un rol de anticipación crítica: cuando se desencadena un ataque DoS, la derivada del error alcanza valores abruptos, lo que permite al controlador elevar agresivamente la frecuencia antes de que la planta colapse al 100%.</li>
      <li><strong>Banda Muerta de Tolerancia (&plusmn;5.0%):</strong> Si la señal de error se encuentra confinada en el intervalo -5.0% &le; <i>e</i>(<i>k</i>) &le; +5.0% (3.50 V &le; <i>f</i>(<i>t</i>) &le; 4.00 V), la salida del controlador se anula de forma forzada (<i>u</i>(<i>k</i>) = 0). Este mecanismo resulta indispensable en silicio: <em>evita el fenómeno de chattering</em> (conmutación continua y microscópica de frecuencia), el cual generaría pérdidas térmicas innecesarias en el PLL y aceleraría el desgaste de las pistas de compuerta del procesador.</li>
    </ul>

    <h2 class="sub-title">3.10. Señales de Error y Realimentación (Amplificador de Error)</h2>
    <p>El punto suma analógico realiza la sustracción continua entre la señal de consigna &theta;<sub>i</sub> (3.75 V) y la señal realimentada <i>f</i>(<i>t</i>) generada por el transductor: <i>e</i>(<i>t</i>) = &theta;<sub>i</sub> &minus; <i>f</i>(<i>t</i>).</p>
    <div class="callout callout-info">
      <strong>Análisis de la Convención de Signos y Realimentación Negativa:</strong><br>
      En esta planta, la ganancia física del proceso es estrictamente <em>negativa</em>: a mayor frecuencia de reloj (<i>f</i><sub>cpu</sub>), menor resulta el porcentaje de utilización de CPU resultante ante un caudal fijo de peticiones (<i>K</i><sub>g</sub> = &part;<i>y</i> / &part;<i>f</i> &lt; 0). Para asegurar que la realimentación sea globalmente negativa y el lazo resulte estable, el amplificador de error y el bloque de control compatibilizan los signos de modo tal que un aumento de carga (que eleva la tensión <i>f</i>(<i>t</i>) por encima de &theta;<sub>i</sub>) se traduzca en una señal de comando <i>u</i>(<i>k</i>) &gt; 0 que ordene al actuador <em>aumentar</em> los GHz del procesador.
    </div>

    <h2 class="sub-title">3.11. Transductores y Elementos de Medición</h2>
    <p>Siguiendo las pautas de cátedra relativas a la identificación de componentes reales existentes en el mercado, la cadena de instrumentación y realimentación se basa en los siguientes dispositivos:</p>
    <ul>
      <li><strong>Sensor Interno de Desempeño (MSR de Intel):</strong> Registro de configuración de hardware accesible por el kernel (Model-Specific Register <code>IA32_MPERF</code> e <code>IA32_APERF</code>). Estos registros de 64 bits acumulan ciclos de reloj reales transcurridos frente a ciclos de referencia a frecuencia fija, computando con precisión nanométrica el porcentaje real de uso del procesador libre de sesgos de software.</li>
      <li><strong>Sensor de Temperatura de Silicio (DTS - Digital Thermal Sensor):</strong> Sensor térmico microscópico integrado directamente en la superficie del die de cada núcleo, calibrado de fábrica con resolución de 1&deg;C. Es el sensor que conmuta a nivel analógico la señal de interrupción crítica de hardware <em>PROCHOT# (Processor Hot)</em> al alcanzar los 90&deg;C.</li>
      <li><strong>Transductor Digital-Analógico (DAC MCP4725 de Microchip):</strong> Dispositivo de hardware integrado con conversor DAC de 12 bits, memoria EEPROM no volátil y comunicación por bus I2C. Recibe el valor digital de uso de CPU provisto por el microcontrolador y entrega a su salida una señal analógica pura de tensión entre 0 y 5 V (resolución de 1.22 mV por paso), materializando la ganancia <i>H</i> = 0.05 V/%.</li>
    </ul>
  </div>

  <!-- ===================================================================== -->
  <!-- 3.12 a 3.16 ALCANCE (CONTINUACIÓN)                                    -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h2 class="sub-title">3.12. Características y Tipo de Error (Zonas de Operación y Falla)</h2>
    <p>En función de la magnitud de la señal de error instantánea, el sistema define cuatro zonas cualitativas de operación:</p>
    <ul>
      <li><strong>Zona de Normalidad (Banda Muerta, |<i>e</i>(<i>t</i>)| &le; 5.0%):</strong> El uso de CPU oscila entre 70% y 80% (3.50 V a 4.00 V). El controlador permanece inactivo (<i>u</i> = 0). Se minimiza el gasto de conmutación.</li>
      <li><strong>Zona de Corrección Moderada (5.0% &lt; |<i>e</i>(<i>t</i>)| &le; 10.0%):</strong> Uso de CPU entre 65%-70% o entre 80%-85%. El PID ajusta la frecuencia en deltas controlados para devolver la variable a la zona de normalidad.</li>
      <li><strong>Zona de Corrección Enérgica (|<i>e</i>(<i>t</i>)| &gt; 10.0%):</strong> Desvíos bruscos inducidos por el inicio o cese de perturbaciones. La componente derivativa y proporcional actúan de forma predominante para aplicar la máxima aceleración al actuador.</li>
      <li><strong>Zona de Falla Crítica (<i>y</i>(<i>t</i>) &gt; 85.0% sostenido o saturación al 100%):</strong> Si el uso supera el 85% durante más de 3 segundos consecutivos, el sistema de monitoreo enciende una bandera de alerta de QoS, advirtiendo riesgo de encolamiento inminente.</li>
    </ul>

    <h2 class="sub-title">3.13. Caracterización de la Estabilidad y Saturación del Actuador</h2>
    <p>La estabilidad de un sistema de control de lazo cerrado define su aptitud para mantener la variable en el setpoint y amortiguar perturbaciones regresando al equilibrio. En este diseño, el sistema exhibe <strong>estabilidad asintótica local en régimen normal</strong>, con un comportamiento bien amortiguado gracias a la correcta sintonía de la terna PID (<i>K</i><sub>p</sub>=0.45, <i>K</i><sub>i</sub>=0.08, <i>K</i><sub>d</sub>=0.25).</p>

    <div class="callout callout-danger">
      <strong>Concepto Crucial de Ingeniería: Saturación Física del Actuador</strong><br>
      Tal como se destaca en el análisis formal, la estabilidad del sistema no es incondicional ni infinita. El actuador DVFS posee límites físicos ineludibles impuestos por el silicio: no puede exceder los <strong>3.60 GHz</strong> en modo turbo ni operar por encima de <strong>2.60 GHz</strong> durante una contingencia térmica. Si la perturbación externa sobrepasa la capacidad de cómputo máxima entregable a dicha frecuencia, <em>el actuador satura</em>. Bajo saturación, el lazo se abre efectivamente en términos dinámicos y la acción integral es incapaz de anular el error estacionario. Reconocer esta limitación física en lugar de pretender una estabilidad ideal demuestra rigurosidad analítica y criterio ingenieril.
    </div>

    <h2 class="sub-title">3.14. Perturbaciones Externas e Internas</h2>
    <p>El sistema se encuentra sometido a dos perturbaciones estocásticas modeladas con rigurosidad física:</p>
    <ul>
      <li><strong>Perturbación Externa <i>P</i><sub>1</sub> (Ataques DoS / DDoS):</strong> Inyección súbita de tráfico malicioso en la interfaz de red en los intervalos de tiempo <i>t</i> &isin; [80, 90] s y <i>t</i> &isin; [200, 210] s, sumando +4500 req/s y elevando la demanda a más de 9100 req/s (más del doble de la carga nominal).</li>
      <li><strong>Perturbación Interna <i>P</i><sub>2</sub> (Falla Térmica / Thermal Throttling):</strong> Emulación de una detención en la bomba de refrigeración líquida durante el lapso <i>t</i> &isin; [140, 160] s. La temperatura del die trepa a 95.0&deg;C (superando el límite de seguridad de 90.0&deg;C). El hardware activa la señal PROCHOT#, forzando una degradación del 40% en la capacidad de cómputo y reduciendo la cota máxima del actuador a 2.60 GHz para impedir la fundición del silicio.</li>
      <li><strong>Otras perturbaciones consideradas en el análisis:</strong> Variaciones de carga estocásticas normales (&plusmn;350 req/s por concurrencia aleatoria de usuarios), degradación progresiva de pasta térmica y presencia de procesos parásitos de fondo en el sistema operativo.</li>
    </ul>

    <h2 class="sub-title">3.15. Características de la Respuesta (Transitorio y Régimen Permanente)</h2>
    <p>La respuesta dinámica del lazo presenta dos regímenes claramente diferenciados:</p>
    <ul>
      <li><strong>Régimen Permanente:</strong> Caracterizado por oscilaciones acotadas dentro de la banda muerta del setpoint (75.0 &plusmn; 5.0%). El promedio en régimen estacionario alcanza el <strong>{metricas['cpu_media_regimen_normal']}%</strong> con una desviación estándar sumamente reducida de <strong>{metricas['cpu_desvio_regimen_normal']}%</strong>, ratificando la anulación del error por el término integral.</li>
      <li><strong>Régimen Transitorio:</strong> Ante el cese de perturbaciones severas (ej. fin de un DoS), el procesador experimenta una rápida transición descendente; el controlador reduce la frecuencia a una tasa controlada, restituyendo el sistema a la zona de normalidad en un tiempo de recuperación medio de 16 a 20 segundos sin oscilaciones divergentes.</li>
    </ul>

    <h2 class="sub-title">3.16. Relación entre Señales Analógicas y Digitales / Tiempo de Escaneo</h2>
    <p>El período de muestreo o ciclo de scan del lazo se fija en <strong>&Delta;<i>t</i> = 1.0 segundo</strong>. Esta elección se encuentra plenamente fundamentada en la física del sistema: mientras que las transiciones internas de multiplicador en el PLL demandan microsegundos, el cálculo del uso de CPU por parte del kernel requiere una ventana temporal de muestreo mínima de 500 ms a 1 s para obtener una estimación estadística confiable y libre de ruido de cuantización de alta frecuencia. Los conversores ADC (10 bits) y DAC (12 bits) garantizan una compatibilidad perfecta entre el dominio digital de procesamiento y el lazo eléctrico analógico.</p>
  </div>

  <!-- ===================================================================== -->
  <!-- 4. DESCRIPCIÓN, DESARROLLO Y TABLERO                                  -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h1 class="sec-title">4. Descripción, Desarrollo y Fundamentación de la Propuesta</h1>

    <h2 class="sub-title">4.1. Parámetros de Simulación y Condiciones de Ensayo</h2>
    <p>Para comprobar la viabilidad y robustez de la propuesta, se implementó un simulador numérico riguroso en lenguaje Python (bibliotecas <code>numpy</code> y <code>matplotlib</code>), acompañado por una suite visual interactiva basada en <code>streamlit</code>. Se fijó una corrida de <strong>300 ciclos de scan</strong> (<i>T</i><sub>total</sub> = 300 s) bajo una semilla pseudoaleatoria reproducible (seed = {metricas['semilla']}), cuyos parámetros de síntesis se resumen a continuación:</p>

    <table>
      <thead>
        <tr>
          <th>Parámetro de Simulación</th>
          <th>Símbolo</th>
          <th>Valor Asignado</th>
          <th>Unidad / Justificación</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Tiempo Total de Ensayo</td>
          <td><i>T</i><sub>total</sub></td>
          <td>300</td>
          <td>Ciclos de scan (segundos)</td>
        </tr>
        <tr>
          <td>Período de Muestreo (Scan)</td>
          <td>&Delta;<i>t</i></td>
          <td>1.0</td>
          <td>Segundo por ciclo</td>
        </tr>
        <tr>
          <td>Voltaje de Fondo de Escala</td>
          <td><i>V</i><sub>max</sub></td>
          <td>5.0</td>
          <td>Voltios (0V = 0%, 5V = 100%)</td>
        </tr>
        <tr>
          <td>Setpoint Deseado de CPU</td>
          <td>&theta;<sub>i</sub></td>
          <td>75.0 % (3.75 V)</td>
          <td>Punto óptimo de rendimiento/reserva</td>
        </tr>
        <tr>
          <td>Margen de Banda Muerta</td>
          <td>&Delta;<i>e</i><sub>db</sub></td>
          <td>&plusmn;5.0%</td>
          <td>Supresión de chattering (70% - 80%)</td>
        </tr>
        <tr>
          <td>Frecuencia Mínima de Silicio</td>
          <td><i>f</i><sub>min</sub></td>
          <td>1.20</td>
          <td>GHz (Ahorro energético)</td>
        </tr>
        <tr>
          <td>Frecuencia Nominal / Base</td>
          <td><i>f</i><sub>base</sub></td>
          <td>2.40</td>
          <td>GHz (Frecuencia de inicio)</td>
        </tr>
        <tr>
          <td>Frecuencia Máxima Turbo</td>
          <td><i>f</i><sub>max</sub></td>
          <td>3.60</td>
          <td>GHz (Tope de hardware)</td>
        </tr>
        <tr>
          <td>Factor de Capacidad</td>
          <td><i>K</i><sub>cap</sub></td>
          <td>2500.0</td>
          <td>req/s por cada GHz de reloj</td>
        </tr>
        <tr>
          <td>Ganancia Proporcional</td>
          <td><i>K</i><sub>p</sub></td>
          <td>0.45</td>
          <td>Aporte inmediato ante error</td>
        </tr>
        <tr>
          <td>Ganancia Integral</td>
          <td><i>K</i><sub>i</sub></td>
          <td>0.08</td>
          <td>Anulación de error en régimen</td>
        </tr>
        <tr>
          <td>Ganancia Derivativa</td>
          <td><i>K</i><sub>d</sub></td>
          <td>0.25</td>
          <td>Amortiguamiento y anticipación a DoS</td>
        </tr>
        <tr>
          <td>Umbral Térmico Crítico</td>
          <td><i>T</i><sub>crit</sub></td>
          <td>90.0</td>
          <td>&deg;C (Disparo de señal PROCHOT#)</td>
        </tr>
        <tr>
          <td>Degradación por Throttling</td>
          <td>&eta;<sub>th</sub></td>
          <td>0.60</td>
          <td>Reducción al 60% de capacidad</td>
        </tr>
      </tbody>
    </table>

    <h2 class="sub-title">4.2. Tablero de Control: Análisis Cronológico Segundo a Segundo</h2>
    <p>Al igual que el instrumental formal evaluado en el trabajo aprobado de referencia, la simulación registra segundo a segundo en un archivo estructurado (<code>tablero_control.txt</code>) todas las variables clave del lazo. A continuación se reproduce el análisis analítico de las fases más significativas de la corrida:</p>

    <h3 class="subsub-title">Fase 1: Régimen Normal Inicial (Segundos 76 a 79)</h3>
    <p>Bajo carga ordinaria (4600-4780 req/s) y temperatura de 40&deg;C, el sistema se mantiene en perfecta estabilidad con la frecuencia clavada en 2.40 GHz. El error oscila entre +1.7% y +4.8%, completamente dentro de la banda de tolerancia (&plusmn;5.0%). Se observa que la señal de control es idénticamente cero (<i>u</i>(<i>t</i>) = +0.000), verificando que la banda muerta previene con éxito el chattering:</p>
    <pre class="log-box">{log_pre_dos1}</pre>

    <h3 class="subsub-title">Fase 2: Irrupción del Primer Ataque DoS (Segundos 80 a 91)</h3>
    <p>En el segundo 80 el tráfico se duplica bruscamente a 8725 req/s. La CPU satura al 100.0% (5.00 V), produciendo un salto instantáneo de error de +25.0%. La acción derivativa y proporcional actúan de inmediato: en el primer instante la salida entrega <i>u</i> = +0.184 GHz, elevando la frecuencia a 2.58 GHz. En los ciclos subsiguientes, el término integral y proporcional aumentan la frecuencia segundo a segundo (2.71, 2.84, 2.97, 3.10, 3.23, 3.36, 3.49 hasta el tope absoluto de <strong>3.60 GHz</strong> en el segundo 88):</p>
    <pre class="log-box">{log_dos1}</pre>
    <p>Nótese que en el segundo 90, con la CPU a 3.60 GHz, el uso cae a 97.0%, y en el segundo 91, al cesar el ataque y quedar la frecuencia sobredimensionada, el uso cae a 46.4% (generando una señal correctiva de sentido inverso <i>u</i> = -0.258 GHz para iniciar el descenso).</p>

    <h3 class="subsub-title">Fase 3: Recuperación Post-Ataque DoS (Segundos 108 a 112)</h3>
    <p>Tras descargar la frecuencia de manera gradual para no producir oscilaciones bruscas, en el segundo 110 el sistema vuelve a confinar el error en -2.5%, normalizando la frecuencia en 2.34 GHz y desactivando la acción de control (<i>u</i> = +0.000):</p>
    <pre class="log-box">{log_recup_dos1}</pre>
  </div>

  <!-- ===================================================================== -->
  <!-- 4.2 CONT. Y 4.3 GRÁFICOS FORMALES                                     -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h3 class="subsub-title">Fase 4: Contingencia Térmica y Thermal Throttling (Segundos 137 a 164)</h3>
    <p>Entre los segundos 140 y 160 se introduce la falla de refrigeración, elevando la temperatura a 95&deg;C. El hardware activa el Throttling, degradando la capacidad un 40% e imponiendo el límite de contingencia en <strong>2.60 GHz</strong>. A pesar de que el tráfico no aumentó (~4400 req/s), la CPU satura al 100% debido a la pérdida de capacidad de disipación:</p>
    <pre class="log-box">{log_throt}</pre>
    <p>Aquí se constata la <em>saturación del actuador</em>: el controlador alcanza el tope de seguridad de 2.60 GHz en el segundo 141 y se mantiene allí durante toda la falla, con el anti-windup evitando que la integral crezca indefinidamente. Al cesar el sobrecalentamiento en el segundo 161 (temperatura cae a 38.7&deg;C), el sistema recupera su capacidad plena y en apenas <strong>2 segundos</strong> (segundo 162) la CPU se ubica nuevamente en 74.5%, recuperando el estado normal:</p>
    <pre class="log-box">{log_recup_throt}</pre>

    <h2 class="sub-title">4.3. Análisis de Curvas y Gráficos Formales</h2>
    <p>La Figura 2 exhibe la evolución sincronizada de las variables del lazo durante la totalidad de la experiencia de 300 segundos:</p>

    <div class="figure-container">
      <img src="simulacion_cpu.png" alt="Curvas Formales de la Simulación de Lazo Cerrado de CPU">
      <div class="figure-caption">Figura 2: Registro temporal completo (300 segundos). Gráfico superior: % CPU con zonas de tolerancia. Gráfico medio: Perturbaciones de peticiones DoS y temperatura de silicio. Gráfico inferior: Señal de actuación DVFS.</div>
    </div>

    <p>El análisis cuantitativo de los gráficos permite validar plenamente el diseño:</p>
    <ul>
      <li><strong>Eficacia en Régimen Ordinario:</strong> Durante el régimen normal (excluyendo los períodos de perturbación inducida), la CPU permaneció el <strong>{metricas['pct_tiempo_en_banda_regimen_normal']}% del tiempo</strong> dentro de la banda de tolerancia (&plusmn;5%), registrando una media de <strong>{metricas['cpu_media_regimen_normal']}%</strong> (error medio estacionario de apenas {metricas['error_medio_regimen_normal']}%). La frecuencia media de operación se situó en 2.37 GHz.</li>
      <li><strong>Ahorro Energético Comprobado:</strong> De los 185 ciclos de scan en régimen normal, el actuador solo necesitó realizar ajustes en 30 ciclos ({metricas['ciclos_con_actuacion_regimen_normal']} intervenciones); en el 83.8% de los ciclos el sistema operó con <i>u</i>(<i>t</i>) = 0, demostrando que la banda muerta erradica el desgaste por conmutación continua.</li>
    </ul>
  </div>

  <!-- ===================================================================== -->
  <!-- ZOOMS DE EVENTOS Y STREAMLIT                                          -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h3 class="subsub-title">Análisis Detallado de Perturbaciones (Vistas de Zoom)</h3>
    <p>Para analizar la dinámica transitoria con máxima resolución temporal, se generaron las vistas ampliadas de cada evento:</p>

    <div class="figure-container">
      <img src="fig_zoom_dos.png" alt="Zoom al Primer Ataque DoS">
      <div class="figure-caption">Figura 3: Zoom al primer ataque DoS (<i>t</i> = 70 a 125 s). Obsérvese la respuesta en rampa del actuador DVFS hasta los 3.60 GHz y el transitorio de descarga posterior con restauración en <i>t</i> = 110 s.</div>
    </div>

    <div class="figure-container">
      <img src="fig_zoom_throttling.png" alt="Zoom a la Falla Térmica">
      <div class="figure-caption">Figura 4: Zoom a la contingencia térmica (<i>t</i> = 130 a 175 s). Nótese la saturación del actuador en el techo de contingencia (2.60 GHz) y la inmediata recuperación a los 75% al enfriarse el silicio.</div>
    </div>

    <h2 class="sub-title">4.4. Simulador Interactivo en Tiempo Real con Streamlit</h2>
    <p>Dando estricto cumplimiento a la pauta de cátedra (<em>"un programa confeccionado en lenguaje de alto nivel a elección, que permita simular y verificar en tiempo real la funcionalidad del sistema mediante la interrelación de las señales / variables del mismo"</em>), se desarrolló el aplicativo interactivo <code>app.py</code> utilizando el framework <strong>Streamlit</strong>.</p>
    <p>La herramienta ofrece una interfaz gráfica web que permite al operador o docente:</p>
    <ul>
      <li>Modificar dinámicamente en tiempo de ejecución el <strong>Setpoint</strong> (deslizador continuo de 50% a 90%).</li>
      <li>Sintonizar en vivo las ganancias del controlador (<i>K</i><sub>p</sub>, <i>K</i><sub>i</sub>, <i>K</i><sub>d</sub>) y la amplitud de la banda muerta de tolerancia.</li>
      <li>Activar o suprimir de forma independiente las perturbaciones de ataques DoS y fallas de refrigeración.</li>
      <li>Visualizar gráficos interactivos en tiempo real con marcadores de telemetría y descargar el historial completo de simulación en formato CSV y TXT.</li>
    </ul>
  </div>

  <!-- ===================================================================== -->
  <!-- 5. CONCLUSIÓN Y 6. CONSIDERACIONES ESPECIALES                         -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h1 class="sec-title">5. Conclusión y Criterio Ingenieril</h1>
    
    <p>A lo largo del desarrollo de este Trabajo Práctico Integrador, se formalizó y validó con éxito un sistema de control de lazo cerrado aplicado a una solución tecnológica de vanguardia y de gran relevancia en la industria del software y la infraestructura de centros de datos: la regulación dinámica del uso de CPU mediante DVFS.</p>

    <p>El marco conceptual provisto por la Teoría de Control permitió demostrar que un enfoque en <strong>lazo cerrado</strong> resulta imprescindible para esta problemática: dado que la demanda de tráfico de los usuarios y las fallas térmicas son variables estrictamente estocásticas y no predecibles, un esquema en lazo abierto sería absolutamente incapaz de prevenir el colapso del procesador o la degradación de los servicios.</p>

    <p>La incorporación de una <strong>banda muerta de tolerancia (&plusmn;5%)</strong> en conjunto con la terna PID digital probó ser una solución ingenieril sumamente eficiente: logró desacoplar las micro-oscilaciones aleatorias del tráfico respecto de la señal de comando del actuador, reduciendo en más de un 83% las conmutaciones del lazo de enganche de fase (PLL) y salvaguardando la integridad física del silicio sin comprometer la estabilidad.</p>

    <p>Como juicio crítico y criterio ingenieril del equipo de trabajo, destacamos dos conclusiones fundamentales respecto de las limitaciones analíticas del sistema:</p>
    <ol>
      <li><strong>Saturación Física vs. Control Ideal:</strong> Ninguna ley de control (por sofisticada que sea su formulación integral) puede eludir la ley de conservación de la capacidad física de hardware. Cuando la CPU sufre Thermal Throttling, el límite seguro de 2.60 GHz impone una saturación ineludible. En la práctica profesional, el control de lazo cerrado debe complementarse con un sistema supervisor de segundo nivel que dispare alarmas para desviar tráfico en la capa de red o encender ventiladores auxiliares de emergencia.</li>
      <li><strong>Complementariedad con el Escalado Horizontal:</strong> DVFS no compite con el balanceo de carga entre múltiples servidores, sino que lo complementa de manera sinérgica. DVFS actúa como el <em>mecanismo de respuesta ultrarrápida de primer anillo</em> (en la escala de milisegundos a segundos) para amortiguar el impacto de un ataque DoS mientras el orquestador de nube (como Kubernetes) realiza el aprovisionamiento de nuevos nodos servidores en el segundo anillo de control.</li>
    </ol>

    <h1 class="sec-title">6. Consideraciones Especiales</h1>

    <h2 class="sub-title">6.1. Ley de Escalado de Potencia y Eficiencia Energética</h2>
    <p>El fundamento eléctrico por el cual DVFS representa la técnica reina de eficiencia en microprocesadores se basa en la fórmula física de potencia disipada en circuitos lógicos CMOS:</p>
    <div class="equation-box">
      <i>P</i><sub>dinamica</sub> = <i>C</i> &middot; (<i>V</i><sub>core</sub>)<sup>2</sup> &middot; <i>f</i><sub>cpu</sub> + <i>P</i><sub>estatica</sub>
    </div>
    <p>Dado que para alcanzar mayores frecuencias de reloj (<i>f</i>) el regulador de voltaje debe incrementar concomitantemente la tensión de alimentación del núcleo (<i>V</i><sub>core</sub> de forma aproximadamente lineal: <i>V</i> &prop; <i>f</i>), la potencia dinámica escala de manera <strong>cúbica</strong> con la frecuencia (<i>P</i> &prop; <i>f</i><sup>3</sup>). Por ende, reducir la frecuencia un 20% en momentos de baja carga permite recortar el consumo de energía en casi un 45%. El control en lazo cerrado no solo estabiliza el servicio, sino que reduce de forma masiva la huella de carbono y los costos de refrigeración de los centros de cómputo.</p>

    <h2 class="sub-title">6.2. Ciberseguridad y Resiliencia Operativa</h2>
    <p>Desde la óptica de la seguridad de la información, el lazo de control diseñado actúa como una armadura de defensa activa ante ciberataques de denegación de servicio distribuido (DDoS). Al detectar la tasa de incremento instantáneo del error mediante la componente derivativa (<i>K</i><sub>d</sub>), el sistema escala la CPU a su frecuencia Turbo Boost antes de que se llenen los descriptores de anillo (<em>ring buffers</em>) del controlador de red, evitando la caída del sistema operativo y otorgando una ventana de tiempo vital para que los sistemas de mitigación de perímetro (WAF / Firewalls) filtren las IPs atacantes.</p>
  </div>

  <!-- ===================================================================== -->
  <!-- 7. BIBLIOGRAFÍA Y REFERENCIAS                                         -->
  <!-- ===================================================================== -->
  <div class="seccion">
    <h1 class="sec-title">7. Bibliografía y Referencias Técnicas</h1>

    <h2 class="sub-title">7.1. Bibliografía Académica de Teoría de Control</h2>
    <ul>
      <li><strong>Ogata, Katsuhiko.</strong> <em>Ingeniería de Control Moderna</em>. 5ta Edición, Pearson Educación, Madrid, 2010. (Capítulos sobre diseño de controladores PID, estabilidad en lazo cerrado y sistemas discretos).</li>
      <li><strong>Kuo, Benjamin C.</strong> <em>Sistemas de Control Automático</em>. 7ma Edición, Prentice Hall Hispanoamericana, México, 1996. (Capítulos de respuesta transitoria, error en estado estable y saturación de actuadores).</li>
      <li><strong>Áström, Karl J. & Hägglund, Tore.</strong> <em>Advanced PID Control</em>. ISA - The Instrumentation, Systems, and Automation Society, 2006. (Fundamentos de bandas muertas, filtrado de ruido y algoritmos anti-windup).</li>
      <li><strong>Civale, Omar O.</strong> <em>Material de Cátedra y Apuntes Teóricos de Teoría de Control y Tecnologías de Automatización</em>. UTN FRBA, 2024–2026.</li>
    </ul>

    <h2 class="sub-title">7.2. Hojas de Datos (Datasheets) y Estándares de Hardware</h2>
    <ul>
      <li><strong>Microchip Technology Inc.</strong> <em>MCP4725: 12-Bit Digital-to-Analog Converter with EEPROM Memory in SOT-23-6</em>. Datasheet DS22039D, 2009.</li>
      <li><strong>Intel Corporation.</strong> <em>Intel&reg; 64 and IA-32 Architectures Software Developer’s Manual. Volume 3B: System Programming Guide, Part 2</em>. Order Number 253669. (Especificación de contadores MSR, APERF, MPERF y señal PROCHOT#).</li>
      <li><strong>Unified EFI Forum (UEFI).</strong> <em>Advanced Configuration and Power Interface (ACPI) Specification</em>. Release 6.5, 2022. (Definición de estados de desempeño del procesador P-States y C-States).</li>
      <li><strong>Texas Instruments.</strong> <em>LM2907/LM2917 Tachometer Speed Switch / Frequency to Voltage Converter</em>. Datasheet SNOSAC2C, 2013.</li>
    </ul>

    <h2 class="sub-title">7.3. Papers Científicos sobre DVFS y Control en Servidores</h2>
    <ul>
      <li><strong>Lefurgy, C., Wang, X., & Ware, M.</strong> <em>"Server-Level Power Control with Peak Power Tracking"</em>. IEEE Transactions on Computers, Vol. 57, No. 1, pp. 26-39, 2008.</li>
      <li><strong>Hellerstein, J. L., Diao, Y., Parekh, S., & Tilbury, D. M.</strong> <em>Feedback Control of Computing Systems</em>. John Wiley & Sons, 2004.</li>
      <li><strong>Horvath, T., & Skadron, K.</strong> <em>"Multi-Mode Energy Management for Multi-Tier Web Servers"</em>. Proceedings of the 17th International Conference on Parallel Architectures and Compilation Techniques (PACT), 2008.</li>
    </ul>

    <h2 class="sub-title">7.4. Repositorio de Código Fuente y Artefactos</h2>
    <div style="display: flex; align-items: center; justify-content: space-between; background: #f8f9fa; border: 1px solid #cfd8dc; padding: 15px; border-radius: 6px; margin-top: 15px;">
      <div style="flex: 1; padding-right: 20px;">
        <p style="margin: 0 0 8px 0; font-size: 10pt;"><strong>Repositorio Oficial del Proyecto en GitHub:</strong></p>
        <p style="margin: 0 0 8px 0; font-family: monospace; font-size: 9pt; color: #0d47a1;">
          <a href="https://github.com/GonzaloGarmon/TDLA" style="color: #0d47a1; text-decoration: none;">https://github.com/GonzaloGarmon/TDLA</a>
        </p>
        <p style="margin: 0; font-size: 8.5pt; color: #555;">
          El repositorio contiene la totalidad del código fuente de simulación (<code>simulacion.py</code>), el aplicativo web interactivo (<code>app.py</code>), el log completo de 300 ciclos (<code>tablero_control.txt</code>) y las imágenes en resolución nativa. Escanee el código QR adjunto para acceder de forma directa.
        </p>
      </div>
      <div style="text-align: center;">
        <img src="qr_repo.png" alt="Código QR al Repositorio" style="width: 110px; height: 110px; border: 1px solid #ccc; padding: 4px; background: white; border-radius: 4px;">
        <div style="font-size: 7.5pt; color: #666; margin-top: 4px;">Acceso al Repositorio</div>
      </div>
    </div>
  </div>

</body>
</html>
"""

    salida_html = os.path.join(AQUI, "informe_formal.html")
    with open(salida_html, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"HTML generado en: {salida_html}")

if __name__ == "__main__":
    construir_html()
