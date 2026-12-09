TÍTULO:
paperaudit: un revisor de papers que enseña sus pruebas

SUBTÍTULO:
Cada hallazgo apunta a una frase del paper, una celda de sus datos o una línea de su código, y antes de entregar vuelve a comprobarlo en el archivo.

PROJECT LINKS:
- GitHub: https://github.com/Lemango-hue/paperaudit
- Video: https://youtu.be/fSwqLKiml1g

──────────────── CUERPO (pegar desde aquí) ────────────────

## Qué hace

`python review.py <colección>` lee cada carpeta de paper (PDF, tablas de datos, suplementos, código y README) y escribe un dossier por paper, más un resumen de la colección. Cada dossier tiene las secciones que pide el reto:
- un resumen de 150 palabras o menos;
- las afirmaciones principales, numeradas;
- la comprobación de cada una contra la evidencia;
- la revisión de datos y código;
- los huecos de reporte;
- preguntas para los autores;
- una recomendación con su nivel de confianza.

En la versión HTML, cada cita abre la página del PDF con las palabras marcadas en amarillo, o la fila de datos o la línea de código citada.

Cada afirmación recibe una de las tres etiquetas del reto, siempre con la prueba en que se apoya:
- **Verified:** la confirma una evidencia independiente: otro pasaje del paper, una celda de datos, una estadística recalculada, la salida del código de los autores o una figura leída de la imagen.
- **Contradicted:** la evidencia dice otra cosa, y lo confirma un segundo modelo.
- **Cannot be assessed:** siempre dice por qué y qué parte sí se comprobó. Por ejemplo: los datos están en dbGaP con acceso controlado, la tabla entregada no tiene esa columna, el script no corrió porque falta un archivo, o es una interpretación de los autores.

La regla que manda en todo el diseño es que **nada se cita si el sistema no lo leyó**. Antes de escribir el dossier, el programa vuelve a buscar cada cita en su fuente: la frase en esa página del PDF, la celda en esa fila y columna, la línea en ese archivo de código. La que no aparece se borra. `verify_citations.py` permite a cualquiera repetir esa comprobación sin el pipeline.

## Cómo usarlo

paperaudit es un ayudante del revisor humano, no un juez. Encuentra dónde mirar y enseña la prueba, para que una persona confirme cada hallazgo en segundos. Un veredicto importante, como un error o un «Verified» sobre el que alguien va a actuar, lo debe confirmar esa persona antes. Por lo mismo, una afirmación cuya propia comprobación dice que exagera la evidencia nunca queda como Verified.

## Cómo funciona

1. **Lectura.** PyMuPDF con fuentes y posiciones produce frases con identificador estable (`p4.s12`), secciones, tablas celda a celda, leyendas y referencias.
2. **Afirmaciones.** Un modelo lista los hallazgos propios del paper con los identificadores de las frases que los dicen. Quedan fuera los antecedentes, las recomendaciones y las frases cortadas por un salto de página. Cada frase afirmativa del resumen y de la conclusión se audita aunque el modelo la haya saltado.
3. **Evidencia.** BM25, coincidencia de números y prioridad por sección. Sigue «Tabla 2» o «Fig. 3» hasta su leyenda y sus filas. Una cita textual solo se conserva si está literalmente en la frase citada.
4. **Datos.** CSV, XLSX y XLS se convierten en hechos con ubicación: celdas, conteos, sumas, medias y fracciones como 37/105. Un número se da por *reproducido* solo si la fila y la columna que lo contienen están nombradas.
5. **Estadística sin modelo.** Se recalculan:
   - el P frente a su estadístico;
   - la Z que implican dos estimaciones;
   - si la estimación cae dentro de su intervalo de confianza;
   - k de n frente al porcentaje;
   - la prueba de tendencia de Cochran-Armitage y la chi-cuadrado de 2×2.

   Cada cálculo queda guardado como `reproduction/reproduce_NN.py`, para que se pueda volver a correr.
6. **El código de los autores, ejecutado.** Los scripts de R y Python corren en una copia aparte, con límite de tiempo. Los paquetes de CRAN se instalan una sola vez, `setwd()` queda neutralizado y, si falta un archivo, se descarga del repositorio que el paper cita. Lo que imprimen se usa como evidencia citable. Las salidas ya guardadas en notebooks y logs también se leen. Lo que no corre queda explicado: el paquete, el archivo que falta o el error.
7. **Código contra métodos.** Un modelo compara lo que dice la sección de métodos con lo que hace el código. Cada diferencia cita la frase del paper y la línea de código, y ambas se vuelven a buscar en sus archivos.
8. **Lo que el paper cita pero no trae se descarga.** Zenodo, Figshare, Dryad, OSF, Dataverse, GEO, ArrayExpress y GitHub, siempre que sea el repositorio que el propio paper nombra. Lo que no se puede bajar (dbGaP, EGA, «disponible a petición») se lista con su motivo.
9. **Cada parte, contra el paper entero.** Sonnet 5.5 lee el paper completo con sus identificadores y divide cada afirmación en sus partes («ganan un 4,2 % menos» y «sobre todo mujeres»). Una afirmación es Verified solo si cada parte la muestra otra frase de los resultados o los métodos, una fila de tabla, una leyenda de figura o los datos. Una repetición en el resumen, la introducción o la discusión nunca cuenta, y una parte con cifras necesita una frase que las tenga. Una parte que solo muestra una figura se lee de su imagen; una cifra cuenta solo si está escrita en ella. Si no, queda verificada en parte y el dossier nombra la parte que falta. Cada frase que cita se vuelve a comprobar como cualquier otra cita.
10. **Opinión experta con la misma regla.** Claude Opus 5.5 lee el paper completo y escribe la evaluación de un revisor senior. Cada punto tiene que citar una frase numerada, y el punto que no la cita se descarta.
11. **Nunca se queda sin entregar.** Una pasada por reglas escribe todos los dossiers primero; la pasada con modelos los reemplaza uno a uno. Si un modelo no responde, se queda la versión por reglas.

## Decisiones de diseño

- **Tres modelos, cada uno donde rinde.** Haiku 5.5 hace todos los pasos. Sonnet 5.5 da una segunda opinión cuando Haiku ve un apoyo parcial o nulo. Opus 5.5 arbitra cada «Contradicted» antes de que cuente.
  - Haiku solo: detecta el 100 % de los errores, pero acusa en falso al 2 % de las afirmaciones limpias.
  - Opus solo: no acusa en falso, pero cuesta 19 veces más.
  - Con Opus de árbitro: el precio de Haiku sin sus falsas acusaciones.
- **«Cannot be assessed» antes que adivinar.** Una afirmación solo es VERIFIED con evidencia distinta de su propia frase: no cuenta el resumen repetido en los resultados ni un número compartido sobre otra cosa. De 220 afirmaciones en 15 papers reales, 79 quedaron verificadas, 4 contradichas (las cuatro son errores reales de los papers) y 137 no evaluables, cada una con su motivo.
- **Lo que la herramienta no pudo comprobar** baja la confianza, pero nunca empeora la recomendación.

## Resultados

- **Auditoría ciega de los veredictos en 15 papers reales:** jueces aparte (Claude Opus 5.5) leyeron cada paper completo y revisaron cada afirmación Verified sin saber qué versión de la herramienta la produjo.
  - Antes de la comprobación por partes, 25 de 59 Verified estaban respaldadas en todas sus partes; el resto solo en parte, ninguna falsa.
  - Con ella, 49 de 57 (86 %), y ninguna falsa. Otra ronda de jueces a ciegas, ya con las figuras leídas, dio 57 de 60 (95 %), ninguna falsa: los jueces varían, así que léase entre 86 y 95 %.
- **Prueba a ciegas en 8 papers que la herramienta nunca había visto** (un estudio de casos y controles de epidemiología, dos estudios clínicos, una revisión, un estudio cualitativo de políticas, un software de astrofísica, uno de aprendizaje automático y un paper retractado):
  - de las afirmaciones marcadas Verified, 37 de 49 (76 %) estaban respaldadas en todas sus partes y el resto en parte; ninguna falsa. En papers nuevos, esta es la cifra honesta.
  - las dos marcadas Contradicted eran errores reales: el resumen dice 43 pacientes de un tipo; los resultados y la tabla, 45.
  - el paper retractado no se avisaba al principio; ahora un paper marcado RETRACTED en su primera página se recomienda rechazar, y el dossier dice por qué.
- **Errores plantados al azar** y puntuados de forma automática:
  - con todo activado: 33 de 33 detectados (100 %), y 0 de 114 afirmaciones limpias acusadas;
  - con 8 semillas en la colección inicial: 98 % de 130 errores, y 0 de 460 afirmaciones limpias acusadas;
  - en 28 papers nuevos de PLOS y arXiv: 100 %.
- **Citas:**
  - 405 de 405 confirmadas en la colección inicial;
  - 813 de 813 en 10 papers nuevos de 10 campos distintos, entre ellos economía, ecología marina, genómica y mecánica de fluidos.
- **Hallazgos reales en esos 10 papers:**
  - «ninguno la tenía controlada» en los resultados, frente a «el 44,7 % la tenía controlada» en la discusión;
  - regresión logística en el resumen, frente a Poisson modificada en los métodos;
  - un test de permutación que en el código mezcla la tabla entera de SNPs cuando el paper dice que solo los de mujeres;
  - un P de una cola donde el paper dice que es de dos colas.
- **Estadística:** Strittmatter et al. (1993) reportan Z = 2,44, pero sus propias estimaciones (0,50 ± 0,06 frente a 0,16 ± 0,03) dan Z ≈ 5,1. La diferencia se sostiene, pero el paper la subestima.
- **Pruebas:** 146 pruebas automáticas, y una prueba de arranque sin clave de API.

## Detalles de ejecución

- **Modelos:** Claude Haiku 5.5, Sonnet 5.5 y Opus 5.5, mediante la API de Anthropic (SDK `anthropic`).
- **Servicios externos:** la API de Anthropic y las API públicas de los repositorios donde se descargan los datos que cita cada paper.
- **Por paper:** unos 70 s y entre $0,28 y $0,34.
- **Colección inicial (5 papers):** 347 s y $1,41 en total.
- **Sin modelo:** `--llm none` revisa por reglas en menos de un minuto y a $0, y también corre sin clave de API.
- **Requisitos:** Python 3.12; R es opcional y solo hace falta para correr los scripts de los autores.

## Un fallo documentado

Un recálculo escrito por el modelo contó las 1820 filas de la Tabla S4 de CancerSEEK (1005 pacientes, 812 controles sanos y 3 filas sin etiqueta) y «encontró» 1820 donde el paper dice 1005. El fallo estaba en el paso de comparación, que emparejaba el resultado con el número más cercano de la afirmación, y así convirtió un recálculo mal hecho en un supuesto error del paper.

Se corrigió así:
- el modelo tiene que nombrar el número que reproduce;
- un resultado muy lejano cuenta como recálculo fallido;
- un recálculo por sí solo ya nunca cambia un veredicto.

Desde entonces, los fallos del recálculo se atribuyen a la herramienta y no al paper.
