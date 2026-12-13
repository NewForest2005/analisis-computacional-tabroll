# Evaluación de la melodía y el bajo

La evaluación mide las notas que da el cuaderno (`raw_high` y `raw_bass` de `line_diagnostics.json`) contra las
partituras corregidas de Mata Zyklek, Sarniezz y Fabienk. No interviene en el análisis: el cuaderno nunca lee las
partituras, ni el `.gp`, ni este módulo.

## Cómo correrla

`run_song.py` la corre sola al final de cada corrida de esas tres canciones y guarda, en la carpeta de la corrida:

- `evaluacion_melodia.json`: las medidas globales y por sección.
- `evaluacion_melodia_por_seccion.csv`: la tabla por sección.
- Un resumen en `resumen.md` y en `resumen.json` (`evaluacion_melodia`).

Para medir corridas que ya existen:

```bash
python scripts/evaluar_melodia.py outputs/<carpeta> [outputs/<otra> ...] [--secciones]
```

## Qué se mide

Cada nota de la referencia cuenta como acierto si el cuaderno da una nota con el ataque a ±75 ms y la misma altura
(±25 cents, es decir, la misma casilla de 24-EDO). Con eso se calcula la F (media armónica de precisión y
exhaustividad). Las versiones «sin octava» aceptan la misma clase de altura en cualquier octava.

| Medida | Referencia |
|---|---|
| `principal` (medida primaria) | La melodía principal de cada sección: la guitarra que lleva la melodía según el autor (tabla `MELODIA_PRINCIPAL` en `src/tabroll/evaluation/melodia.py`). Donde esa guitarra calla, cuenta la nota más aguda de las demás. Las secciones sin asignar usan la nota más aguda. |
| `mas_aguda` (secundaria) | La nota más aguda de todas las guitarras en cada instante. Es más dura: castiga seguir la melodía cuando otra guitarra suena un momento más arriba. |
| `bajo` | La nota más grave de los bajos. |

Cuando dos instrumentos tocan la misma nota a la vez, cuenta una sola vez, porque el cuaderno da una sola nota.

La melodía principal se eligió por criterio musical, la voz que uno cantaría, y nunca mirando qué guitarra sigue el
cuaderno.

## Alineación y tramos que no se miden

`references/alineaciones/*.json` guarda el camino DTW entre la partitura y el audio oficial. La evaluación lo ajusta a
una recta por sección, porque la banda graba con looper y el tempo no cambia dentro de una sección. Si la sección
entera no es compatible con un tempo constante, se parte en ventanas de 4 s y solo se miden las que sí lo son. Las que
no lo son tienen pendiente lejos de 1, se desvían más de 60 ms o tienen más de un 15 % de partitura que el audio no
tiene.

Este criterio usa solo la alineación, nunca la salida del cuaderno. Se conserva este tiempo medible:

| Canción | Tiempo medible |
|---|---|
| Mata Zyklek | 83 % |
| Sarniezz | 83 % |
| Fabienk | 72 % |

Lo que queda fuera:

- **Fabienk, la introducción.** La grabación de estudio no sigue el reparto de vueltas de la transcripción: el bajo
  entra en 0:12 y la guitarra calla de 0:16 a 0:25.
- **Sarniezz, c. 58–63.** En 3:23 suena una línea de la guitarra 1 que la partitura no tiene y cuyo ritmo no quedó
  fijado.
- **Lo que las partituras ya marcaban como no medible.** El «go go» de Sarniezz y los acordes sueltos de Fabienk.

## Correcciones de las partituras

Las de Sarniezz y Fabienk se hicieron de oído. Cada una se verificó con clips: la pista de guitarra real
en un canal y la partitura sintetizada en el otro. Están anotadas en la cabecera de `references/sarniezz_partitura.py`
y de `references/fabienk_partitura.py`. Mata Zyklek usa `references/mata_zyklek_loops.py` sin cambios.

## Advertencia sobre las pistas separadas

El resultado depende de las pistas de guitarra y bajo. El mismo código dio 57.2 en Mata Zyklek con unas pistas de

Demucs y 61.6 con otras. Para comparar versiones del cuaderno hay que usar siempre las mismas pistas, y en la tesis
conviene indicar qué separación se usó.

## Notas sueltas (`drop_loose_notes`)

Por cada nota de la melodía principal, en las corridas del paso 3, el cuaderno detectaba 1.3 a 1.5 notas. Entre 43 y
64 % de las notas detectadas no estaban en la melodía principal: unas eran de otras capas del looper y la mayoría eran
pedazos cortos que deja `extract_notes`, que corta una nota nueva en cada ataque y en cada cambio de altura.

`drop_loose_notes` quita las notas de hasta 3 cuadros (menos de 80 ms) que no reaparecen a la misma altura una vuelta
antes y una vuelta después del ciclo que las contiene. Se eligió así porque en las tres canciones, entre esas notas,
solo 6 a 24 % eran aciertos; las notas cortas que sí vuelven en las dos vueltas vecinas aciertan mucho más y se quedan.
Se aplica a las dos voces (`scripts/cuaderno/limpiar_notas.py`).

| | Melodía principal | Bajo |
|---|---|---|
| Mata Zyklek | 63.7 → 66.8 | 78.7 → 82.9 |
| Sarniezz | 43.4 → 46.2 | 75.3 → 78.7 |
| Fabienk | 44.0 → 45.4 | 63.8 → 69.3 |

Se probaron otras reglas y se descartaron. Unir notas seguidas de la misma altura borra re-ataques reales del riff. La
saliencia no distingue un re-ataque de un corte. Las notas de otra capa no se distinguen por cuántas vueltas llevan
sonando. Quitarlas pide separar la capa en el audio, que es un paso aparte.

## Separar por capas del looper (probado y descartado)

Se probaron dos formas de aprovechar el looper para elegir la melodía principal, con diagnósticos sobre la partitura
alineada (`scripts/diagnostico/diagnostico_repeticion.py`, `diagnostico_capas.py`, `diagnostico_seleccion.py`) y sobre el audio
(`scripts/diagnostico/diagnostico_edad_audio.py`).

- REPET (Rafii y Pardo, 2013) a la vuelta del looper no sirve: la melodía se repite en cada vuelta igual que el riff,
  y con una mediana de 5 vueltas solo entre 1 y 18 % de sus notas quedaría en primer plano. La excepción son tramos
  como «Melodía Fabien» (75 %), donde la frase dura más que el ciclo.
- Elegir la capa más nueva funcionaría con una transcripción perfecta (elección de 83 a 97 % en Mata Zyklek, de 54 a
  89 % en Fabienk y de 70 a 77 % en Sarniezz), pero no medida en el audio. Allí la melodía es el pico más fuerte en
  74–86 % de los cuadros donde hay que elegir, y el más nuevo en 65–71 %. En un cuadro suelto solo aparece entre los
  picos en 32–43 % de los cuadros; el cuaderno recupera el 44–68 % de sus notas.
  Con un peso de edad en la voz aguda, la melodía principal bajó en Mata Zyklek (66.8 → 60.4–65.3) y en Fabienk
  (45.4 → 40.8–44.2).

Conclusión: la repetición del looper sirve para quitar notas sueltas y estabilizar la lectura, no para separar la melodía
(ver «Aporte de cada paso»). El cuello de botella es que
en muchos cuadros la melodía no aparece en la saliencia.

## Estéreo y Basic Pitch (probados y descartados)

- Estéreo (`scripts/diagnostico/diagnostico_canales.py`): con la saliencia de cada canal de la pista de guitarra (izquierda,
  derecha, lados) la melodía aparece entre los picos de un cuadro en 1-2 puntos más que en mono; juntando izquierda y
  derecha, 3-6 puntos más, en parte por mirar el doble de picos. No la destapa: sigue tapada en el 50-65 % de los
  cuadros.
- Basic Pitch (Bittner y otros, ICASSP 2022; `scripts/diagnostico/diagnostico_basic_pitch.py`, `basic_pitch_notas.py`,
  `diagnostico_fusion.py`): con el ajuste de notas cortas encuentra 36 / 47 / 48 % de la melodía (Sarniezz / Mata
  Zyklek / Fabienk), menos que el cuaderno (51 / 69 / 49 %). Junto con el cuaderno recupera 7-14 puntos más, pero esas
  notas caen sobre todo donde el cuaderno tiene otra altura (58-93 %), no en huecos (7-10 %). Ninguna regla para
  juntarlas (huecos, re-ataques, reemplazo) mejora la medida principal. Su contorno no sirve para cuartos de tono; la
  altura tiene que salir de nuestra saliencia. Basic Pitch necesita Python 3.10-3.11, así que corre en un entorno
  aparte (`.venv-bp`).

Con la limpieza de notas sueltas, la melodía principal queda en 66.8 / 46.2 / 45.4. Ni la estructura del looper, ni el
estéreo, ni una red general separan la melodía de las otras capas en esta banda.

## Reproducibilidad (paso 1 del plan de trabajo)

- Con las mismas pistas, el cuaderno da el mismo resultado. Entre 8 y 12 corridas de cada canción,
  con distintas versiones del cuaderno, dieron las mismas notas, la misma F y la misma tabla por compás.
- Demucs era el único paso al azar: con `shifts=1` desplaza el audio entre 0 y 0.5 s antes de separar. Con el mismo
  código, Mata Zyklek dio 57.2 con unas pistas y 61.6 con otras. `separate_stems` fija ahora la semilla (`semilla=0`).
- Cada corrida guarda en `resumen.json` (`pistas.sha256`) la huella de la mezcla y de las dos pistas, y `resumen.md`
  muestra sus primeros 12 caracteres. Dos corridas con las mismas huellas usaron exactamente el mismo audio.
- Ninguna celda del cuaderno lee la partitura ni nombra una canción, salvo la que la elige
  (`tests/test_reproducibilidad.py`). Se quitaron el bloque guiado por el `.gp` de la celda de la línea, que estaba
  apagado, y los presets de Fabienk y Mata Zyklek de la celda de ajustes.

## Paso 3, primera ronda: altura de la línea (probado y descartado)

Réplica de la celda de la línea fuera del cuaderno (las mismas funciones, con las pistas de semilla 0): reproduce la F
guardada con ±0.9 puntos en la voz aguda y exacta en el bajo. Cada cambio se mide en las tres canciones con partitura
y solo se adopta si sube en las tres. Cambio en puntos de F (Sarniezz / Mata Zyklek / Fabienk):

| Cambio | Resultado |
|---|---|
| Voto entre vueltas para el cuarto de tono | arregla 1 / 17 / 5 errores, rompe 6 / 4 / 0 aciertos |
| Altura fina por el pico de cada armónico | −0.1 / −0.2 / +0.1 |
| Bajar una octava cuando suenan los armónicos de la nota grave | −0.4 / +0.2 / +0.6 |
| Piso de la voz aguda en 45 (hoy 47) | −2.9 / −1.6 / −1.6 |
| Atracción al registro más ancha o local | −0.3 a −0.9 / −2.7 a −3.8 / +0.2 a +0.5 |
| Umbral de ataques de la guitarra 0.2 (hoy 0.3) | −0.4 / 0.0 / −0.2 |
| Nota del bajo cuando la guitarra lo dobla | −0.5 / −2.4 / −0.2 |
| Bajo: ataques de banda completa | +0.5 / +2.3 / −1.1 |

- Los errores de cuarto de tono se repiten igual en todas las vueltas. En el 74-83 % de ellos, el pico de la pista
  de guitarra está más cerca de la altura que leyó el cuaderno que de la partitura (mediana: 34-45 cents desde la
  partitura). Se concentran en pocas notas: apuntan a la referencia.
- En Fabienk, el 10 % de la melodía está por debajo de MIDI 47, donde la guitarra dobla al bajo; ahí la voz aguda
  toma un armónico. Bajar el piso hace caer la línea una octava en todas las canciones.
- En el bajo, el error mayor son los re-ataques perdidos (9-11 % en Mata Zyklek y Fabienk). Elegir por canción los
  ataques que dejan más notas regulares entre vueltas acierta en las tres, pero por márgenes de 7 a 24 notas: queda
  como candidato para la prueba ciega.

## Arbitraje a ciegas de los desacuerdos

Donde el cuaderno y la partitura corregida dan alturas distintas una y otra vez, el autor juzgó de oído qué toca la
guitarra, sin saber cuál era cuál. Cada clip tiene la pista de guitarra real en un canal y la partitura sintetizada en
el otro, tres veces: con la nota escrita, un cuarto de tono arriba y un cuarto de tono abajo, en orden al azar. Fueron
21 clips, 3 de ellos controles con respuesta conocida (los 3 salieron bien). La regla se fijó antes de escuchar: una
nota cambia si al menos 2 clips eligen la misma altura distinta de la partitura, con seguridad media o alta.

| Canción | Nota de la partitura | Clips | Resultado |
|---|---|---|---|
| Sarniezz | Frase 1, posición 30: Fa# | 2 | Fa#¼ en los dos (alta): cambia |
| Sarniezz | Frase 1, posición 42: Do#¼ | 3 | La partitura en los tres: se queda |
| Sarniezz | Frase 1, posición 13: Fa# | 1 | Fa#¼ con seguridad baja: sin decidir |
| Sarniezz | Frase 1, posición 25: La¼ | 2 | Uno la partitura y otro La#: sin decidir |
| Sarniezz | Frase 1, posición 28: La¼ | 1 | La# en un solo clip: sin decidir |
| Fabienk | Patrón W de la guitarra 2, posición 3: Re# | 3 | Re#¼ en los tres: cambia |
| Mata Zyklek | Fa de la melodía 1 | 3 | La partitura en los tres: se queda |
| Mata Zyklek | Re de la melodía 1 | 3 | La partitura en los tres: se queda |

En la mitad de los casos decididos tenía razón la partitura, así que un desacuerdo no basta para corregirla: el
cuaderno también se equivoca en cuartos de tono. Con los dos cambios (pistas de Demucs con semilla 0):

| | Melodía principal antes | Después |
|---|---|---|
| Mata Zyklek | 66.5 | 66.5 |
| Sarniezz | 43.9 | 44.2 |
| Fabienk | 45.4 | 46.0 |

El bajo no cambia. Los comentarios de esta ronda dieron cuatro correcciones candidatas: un acorde de Sarniezz, unas
notas de la guitarra 1 de Fabienk que no se oyen, un Re de Mata Zyklek antes de un silencio y la fase de la frase 2 de
Sarniezz en los c. 43-51. Van a una segunda ronda con la misma regla.

## Arbitraje a ciegas, segunda ronda

Fueron 21 clips con la síntesis más corta. La regla se fijó antes de escuchar: en la parte 1, una posición cambia si al
menos 2 de sus 3 clips eligen la misma altura distinta de la partitura; en la parte 2, una corrección se aplica si sus
dos clips eligen la misma versión distinta de la partitura. Siempre con seguridad media o alta. Los dos controles (Do#¼
de la posición 42 de Sarniezz y el Fa del Corte de Mata Zyklek) salieron bien.

| Canción | Qué se juzgó | Clips | Resultado |
|---|---|---|---|
| Sarniezz | Frase 1, posición 13: Fa# | 3 | Fa#¼ en 2 (alta): cambia |
| Sarniezz | Frase 1, posición 25: La¼ | 3 | La# en 2 (alta): cambia |
| Sarniezz | Frase 1, posición 28: La¼ | 3 | La# en 3 (alta): cambia |
| Sarniezz | Acorde largo de la posición 19 | 2 | La partitura en los dos: se queda |
| Sarniezz | Fase de la frase 2 de la guitarra 2 (c. 43-51) | 2 | La partitura en los dos: se queda |
| Fabienk | Notas de la guitarra 1 en «Corrido otra vez» | 2 | «Sin la guitarra 1» en los dos (alta): se quitan |
| Fabienk | Giro al unísono (Z posición 3 de la guitarra 1) | 2 | «Las dos en Re#» en los dos (media): Z se queda en Re# |
| Mata Zyklek | Re antes del silencio, c. 120 y c. 64 | 1 + 1 | Ninguna versión: no se añade |

Dos cosas que salen de esta ronda y no estaban en la regla:

- En Fabienk, «las dos en Re#» contradice los tres clips de la primera ronda, que dieron Re#¼ para el patrón W de la
  guitarra 2 en los mismos pasajes. Se deja como estaba (W en Re#¼, Z en Re#) y la posición 3 de W queda en duda. Con W
  en Re#, la melodía principal de Fabienk baja de 46.2 a 45.6.
- En el c. 64 de Mata Zyklek, el autor oye un Fa agudo donde la partitura tiene silencio. La altura medida en la pista
  de guitarra lo confirma (Fa4 sonoro durante cerca de pulso y medio), y se añadió a la guitarra 3. En el c. 232 la
  pista muestra lo mismo, pero no se ha oído aparte y no se tocó.

Con los cambios (pistas de Demucs con semilla 0):

| | Melodía principal antes | Después | Más aguda antes | Después |
|---|---|---|---|---|
| Mata Zyklek | 66.5 | 66.4 | 62.9 | 62.8 |
| Sarniezz | 44.2 | 44.9 | 35.0 | 35.3 |
| Fabienk | 46.0 | 46.2 | 39.0 | 40.2 |

El bajo no cambia (83.0, 78.6 y 69.2).

## Yor Zarad: la referencia hecha a ciegas

`references/yor_zarad_partitura.py` y `yor_zarad_notas.csv` son la primera referencia armada sin mirar ninguna salida
del cuaderno. Las alturas salen de la tablatura de los PDF de Guitar Pro y los tiempos, de los WAV que Guitar Pro
exporta por pista (la cabecera del archivo lo explica). El autor la verificó de oído con 20 clips y eligió a ciegas
entre versiones en 6 clips más; los cambios están en la cabecera.

- La melodía principal de cada sección la eligió el autor. En «C: riff con el bajo» es el bajo, y en «H: entra la
  guitarra 3» y en el Outro son dos guitarras: `MELODIA_PRINCIPAL` acepta ahora una tupla de partes (cuenta la nota más
  aguda de su unión) y también una parte de bajo.
- `NO_MEDIBLE` deja fuera los compases donde el autor oye algo distinto y no quedó fijado qué: 48-49, 94-99, 108 y
  200-201. La alineación deja fuera, además, los c. 163-168. Se mide el 98 % del resto.
- La medida se hace una sola vez, con la corrida que ya existe del cuaderno congelado (`*_repro`), y se anota aquí.

## Paso 4: la saliencia doble, una sola vez

En la celda de la línea, `stereo_salience` se llama dos veces, con `gamma 0.7` y `0.0`. Las dos llamadas repetían la
STFT del canal lateral y los dos `harmonic_part`, que no dependen de `gamma`. Ahora la segunda llamada los reusa. En mi
copia, con Mata Zyklek, las dos llamadas pasan de 78 s a 40 s, y las saliencias salen idénticas, elemento por elemento.

`cache` (un diccionario) guarda lo que no depende de `gamma`: el canal lateral ya filtrado y la saliencia del central.
Dos llamadas con la misma canción y el mismo `cache` dan lo mismo que sin él, pero la segunda es mucho más rápida.

## Aporte de cada paso (13 de diciembre)

Se repite el análisis con las mismas pistas y la versión final del cuaderno, quitando un solo paso cada vez
(`scripts/comparacion/ablacion_melodia.py`). La versión completa reproduce exactamente las cifras publicadas. Puntos de F
de la melodía principal, completo menos sin el paso, con IC del 95 % por bloques de 10 s:

| Paso | Mata Zyklek | Sarniezz | Fabienk |
|---|---|---|---|
| Consenso entre vueltas | −3.9 [−8.4, 0.5] | +1.2 [−2.9, 5.2] | −1.2 [−5.6, 3.3] |
| Atracción al registro | +5.6 [1.3, 10.8] | +1.2 [−1.4, 3.9] | −0.4 [−1.7, 1.1] |
| Quitar notas sueltas | +3.1 [1.7, 4.5] | +2.7 [1.3, 3.9] | +1.5 [0.8, 2.3] |

- Quitar notas sueltas sube también el bajo: +4.3 / +3.7 / +6.0.
- El consenso no mejora la F de forma medible; lo que da es estabilidad (la altura se repite en la vuelta siguiente en el
  91.5 / 82.4 / 89.7 % de los cuadros, frente a 75.9 / 63.2 / 66.4 %). Sin él, la fundamental de Sarniezz sube de 57.5 a
  69.2 % y las otras dos no cambian.
- Las conclusiones no dependen del consenso: sin él son los mismos los dos grados principales, la concentración queda en
  64.3 / 45.9 / 53.3 %, la mezcla de campos sigue por debajo del azar (p < 0.002) y R(ℓ) baja 0.02 / 0.06 / 0.06 con el
  mismo periodo.
- El método no se cambió: la prueba ciega de Yor Zarad ya estaba hecha con él.
