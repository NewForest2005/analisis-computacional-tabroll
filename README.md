# TabRoll24: análisis computacional de Angine de Poitrine

![Python](https://img.shields.io/badge/python-3.10–3.12-blue)
![Afinación](https://img.shields.io/badge/afinación-24--EDO-orange)

**TabRoll24** es un programa que transcribe y analiza música en **24-EDO** (cuartos de tono) a partir del audio, aplicado al
álbum *Vol. II* de la banda microtonal Angine de Poitrine. Desde la grabación produce notas en cuartos de tono, compases, un acorde por compás
y un **tabroll**: un piano roll de 24 filas por octava con los acordes debajo. Después compara cada canción con corpus de
estilos (rock, jazz, práctica común, pop, radif persa, indostánica) para responder si su música
encaja en un estilo existente o es una propuesta nueva.

Trabajo de grado · Facultad de Ciencias, Departamento de Matemáticas · Universidad Nacional de Colombia, sede Bogotá.

## Resultados principales

| Dimensión | Resultado |
|---|---|
| Melodía | dos grados concentran entre el 48 y el 82 % de los cuartos de tono de cada canción (control: 28–37 %) |
| Campos | la guitarra y el bajo evitan sonar en campos distintos de 24-EDO; las seis canciones reúnen este rasgo y el anterior, frente a 3 de las 27 comparadas |
| Armonía | rock modal: 4 de 6 canciones tienen vecinos en el corpus de rock |
| Metro | ciclos de dos compases de 5 y de 7 pulsos (20 y 28 corcheas) en tres canciones |
| Síntesis | 5 de 6 canciones con algún bloque sin vecino, frente al 5.2 % de los análisis de rock |
| Exactitud | fundamental del acorde: 85 % en compases confiables; melodía: medida F de 49 (media de 4 canciones) |

La música de la banda parte de un lenguaje conocido, el rock modal, pero no encaja en ninguno de los estilos medidos; lo que
la distingue son sus cuartos de tono, fijos y en campos separados.

El detalle y la fuente de cada cifra están en [`docs/defensa/`](docs/defensa) y [`docs/guion_defensa.md`](docs/guion_defensa.md).

## Estructura del repositorio

```text
analisis-computacional-tabroll/
├── notebooks/            Tabroll_Angine_de_Poitrine.ipynb: versión de referencia del análisis
├── src/tabroll/cells/    una celda del notebook = un módulo (generados, no se editan a mano)
├── scripts/
│   ├── run_song.py       corre el notebook completo sobre una canción
│   ├── extract_cells.py  regenera src/tabroll/cells/ desde el notebook
│   ├── evaluar_melodia.py, completar_evaluacion.py, parse_gp.py   evaluación contra partituras
│   ├── todo.py, graficas_completas.py, presentacion_imagenes.py   lotes y gráficas
│   ├── separar_roformer.py                                        separación alternativa (BS-RoFormer)
│   ├── comparacion/      corpus, verosimilitud por bloques, ciclos métricos, figuras del álbum
│   ├── cuaderno/         pasos ya aplicados al notebook (armonía 24-EDO, funciones, ejes de Lendvai…)
│   └── diagnostico/      diagnósticos de la melodía, el looper y Basic Pitch
├── references/           fuentes del material de terceros, arbitraje, alineaciones y corpus de estilos
├── docs/                 notas de método, glosario, guion, referencias, artículo, póster y defensa
├── presentacion/         presentación de la defensa (reveal.js, funciona sin conexión)
├── web/                  círculo de 24-EDO interactivo
├── tests/                pruebas (pytest)
├── trabajo/              materiales y diagnósticos archivados
└── Makefile
```

`outputs/`, el audio y las pistas separadas no se suben a git.

## Instalación

Requiere Python 3.10–3.12 y, para separar guitarra y bajo, `ffmpeg`.

```bash
make install      # crea .venv e instala el proyecto con las dependencias de desarrollo
make demucs       # opcional: Demucs para la separación de fuentes
```

En macOS Intel conviene Python 3.12 (`brew install python@3.12 ffmpeg`). El proyecto fija `numpy==1.26.4`,
`librosa==0.10.2.post1`, `scipy==1.14.1`, `matplotlib==3.9.4`, `numba==0.62.1` y `llvmlite==0.45.1`, que tienen ruedas
binarias para esa plataforma y evitan que Demucs use NumPy 2.x. Demucs corre en CPU (varios minutos por canción) con
semilla fija.

## Uso

Los audios van en `Angine de Poitrine Audios/`. Para analizar una canción sin abrir Jupyter:

```bash
.venv/bin/python scripts/run_song.py Fabienk
.venv/bin/python scripts/run_song.py "Mata Zyklek" --set "BAR_LENGTHS=(5, 4, 2)"
```

Cada corrida queda en `outputs/<fecha>_<hora>_<canción>/`:

| Archivo | Contenido |
|---|---|
| `harmony_outputs/` | tabroll por páginas, imagen completa y mapa de ciclos |
| `resumen.md`, `resumen.json` | tempo, tonalidad, compases, ciclos, capas y huellas SHA-256 del audio usado |
| `salida.txt` | todo lo que imprime el notebook, con el tiempo de cada celda |

Si las pistas `<canción>_guitar` y `<canción>_bass` no existen junto al audio, Demucs las crea y las guarda. El notebook
no se modifica: los ajustes se aplican solo a esa corrida.

| Opción | Para qué |
|---|---|
| `--set VARIABLE=valor` | cambia una variable del notebook en esa corrida; se puede repetir |
| `--guitar ruta --bass ruta` | usa pistas con otro nombre o en otra carpeta |
| `--sin-pistas` | analiza solo la mezcla, sin pistas ni Demucs |
| `--separador roformer` | usa las pistas de BS-RoFormer ([`docs/separacion_roformer.md`](docs/separacion_roformer.md)) |
| `--nombre etiqueta` | agrega una etiqueta al nombre de la carpeta |
| `--conservar N` | deja solo las N corridas más recientes |

## Reproducir los resultados

| Comando | Qué hace |
|---|---|
| `make run-sarniezz` | analiza Sarniezz de punta a punta |
| `make todo` | corre todas las canciones |
| `make graficas` | gráficas comparativas de la banda, los repertorios y los corpus |
| `make graficas-diapositivas` | solo las gráficas de la presentación |
| `make presentacion` | sirve la presentación en `http://localhost:8000` (notas del orador con la tecla S) |
| `make presentacion-imagenes` | copia a `presentacion/img/` las gráficas y el tabroll más recientes |
| `make presentacion-video` | descarga el fragmento de KEXP de la diapositiva 2 |
| `make defensa` | PDF con los puntos de la defensa |

`make help` lista todos los objetivos.

## Desarrollo

El notebook es la versión de referencia. Los módulos de `src/tabroll/cells/` se generan desde él: el cambio se hace en la
celda y después se regenera.

```bash
make extract   # regenera los módulos y docs/cell-index.md
make check     # verifica la extracción (sin escribir), la sintaxis y las dependencias
make test      # todas las pruebas (unos 3 minutos)
```

`make extract` guarda la huella de cada módulo en `src/tabroll/cells/.extraccion.json`. Si un módulo se editó a mano, se
detiene y lo lista: hay que pasar el cambio al notebook o descartarlo con `scripts/extract_cells.py --force`.
`tests/test_extracted_cells.py` falla si notebook y módulos no coinciden.

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/architecture.md`](docs/architecture.md), [`docs/cell-index.md`](docs/cell-index.md) | organización del código y correspondencia notebook ↔ módulos |
| [`docs/armonia.md`](docs/armonia.md) | armonía en 24-EDO: fundamentales, calidades de Piston, funciones de Riemann y ejes de Lendvai |
| [`docs/evaluacion_melodia.md`](docs/evaluacion_melodia.md), [`docs/analisis_melodico.md`](docs/analisis_melodico.md) | evaluación y análisis de la melodía |
| [`docs/corpus_estilos.md`](docs/corpus_estilos.md), [`docs/verosimilitud_por_bloques.md`](docs/verosimilitud_por_bloques.md) | corpus usados, método de comparación y sus límites |
| [`docs/graficas.md`](docs/graficas.md) | cómo se generan y leen las gráficas |
| [`docs/leyendas_figuras.md`](docs/leyendas_figuras.md) | pies de figura de la presentación, para el artículo |
| [`docs/glosario.md`](docs/glosario.md), [`docs/guion_defensa.md`](docs/guion_defensa.md) | glosario y guion de la defensa |
| [`docs/referencias_compiladas.md`](docs/referencias_compiladas.md) | bibliografía, corpus y fuentes |
| [`docs/escrito/`](docs/escrito) | borrador del escrito del trabajo de grado (LaTeX y PDF; `make escrito`) |
| [`docs/articulo/`](docs/articulo), [`docs/poster/`](docs/poster), [`docs/formulas/`](docs/formulas) | artículo, póster y resumen de fórmulas (LaTeX y PDF) |

## Datos y licencias

El repositorio no distribuye el audio, las partituras ni los textos protegidos por derechos de autor, ni las referencias
nota a nota que derivan de ellos. El documento [`references/FUENTES.md`](references/FUENTES.md) identifica cada fuente, su
uso, su licencia y el sitio donde puede obtenerse. De los corpus en bruto solo se incluyen el de rock y el de jazz, ambos con
licencia CC BY 4.0 (ver [`docs/corpus_estilos.md`](docs/corpus_estilos.md)). Sin las partituras, la evaluación del acierto se
omite y las pruebas correspondientes se marcan como omitidas. Los pesos de BS-RoFormer SW no
declaran licencia y se usan solo con fines académicos.

## Declaración de uso de inteligencia artificial

En el desarrollo de este proyecto empleé Claude, de Anthropic, como asistente de apoyo técnico. Su uso no sustituyó el
trabajo intelectual: la pregunta de investigación, las hipótesis, el diseño del método, la interpretación de los
resultados y las conclusiones son de mi autoría y responsabilidad.

**Mi trabajo**

- La idea del tabroll, a partir de mi estudio previo de la armonía de Primus, y la pregunta de investigación.
- El primer cuaderno de Python, del que parte todo el análisis.
- La conducción del proyecto: sus etapas, el repertorio, los controles y la decisión de qué medir, conservar y descartar.
- La corrección de oído de las referencias y su arbitraje a ciegas.
- La corrección de la mayor parte de las propuestas del asistente, con frecuencia en varias rondas.

**Apoyo del asistente**, bajo mi dirección: escritura y depuración de código, propuesta y ejecución de pruebas
complementarias, y redacción y revisión del escrito, sus figuras y sus referencias.

**Verificación.** Cada propuesta pasó por mi revisión antes de incorporarse: el código, mediante las pruebas automáticas
(`make test`); las figuras, contra los datos que representan; y el texto, contra el rigor que exige un trabajo de grado.

**Los resultados no los genera un modelo de lenguaje.** Todas las cifras, transcripciones y veredictos se
obtienen mediante un procedimiento determinista y reproducible (ver [Reproducir los resultados](#reproducir-los-resultados))
y se validan frente a referencias corregidas de oído. La declaración completa está en el escrito
([`docs/escrito/`](docs/escrito)), en las páginas preliminares, después de los agradecimientos.

## Cómo citar

> Forero Rosales, S. (2026). *Análisis computacional de la banda Angine de Poitrine*. Departamento de Matemáticas,
> Facultad de Ciencias, Universidad Nacional de Colombia, sede Bogotá.
