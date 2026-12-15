# Guion de la defensa

Lo que se dice en cada diapositiva de `presentacion/index.html`, con la numeración actual (25 diapositivas; la 6 es
«Estado del arte»). Cada diapositiva lleva un recuadro de **Términos**: cada término se explica la primera vez que
aparece. Los que ya se explicaron antes (24-EDO, MIDI, cents, pYIN, piano roll, compás, Riemann, Piston, Basic Pitch)
están en [`glosario.md`](glosario.md). Las fuentes citadas están en [`referencias_compiladas.md`](referencias_compiladas.md).

Cubre las diapositivas 6 a 8 y 14 a 23. Las cifras son las del escrito (`docs/escrito/escrito.pdf`, 14 de diciembre de
2026), y el programa se llama **TabRoll24**; «el tabroll» es solo la gráfica. La presentación todavía no se ha actualizado:
al final hay una lista de lo que sus diapositivas dicen distinto.

---

## 6 · Estado del arte

«La tabla resume seis líneas de trabajo previo. Para cada una muestra qué resuelve y qué le falta para esta música.

- **Altura desde el audio:** pYIN sigue una sola voz. Basic Pitch entrega notas MIDI enteras, así que un cuarto de tono
  le sale como nota desafinada.
- **Separación de fuentes:** Demucs y BS-RoFormer aíslan los instrumentos, pero no transcriben.
- **MIR microtonal:** Bozkurt mide el makam turco con precisión, pero en música de una sola voz, sin acordes.
- **Armonía funcional:** Riemann, Lendvai y Piston pensaron en 12 notas.
- **Corpus de estilos:** de Clercq y Temperley, y Broze y Shanahan, comparan estilos con datos en 12 notas.
- **Métrica irregular:** Holzapfel y Srinivasamurthy siguen compases no occidentales, pero sin la altura.

Ningún trabajo consultado reúne audio polifónico, 24-EDO, armonía funcional y comparación con corpus. Ese es el aporte
de este trabajo.»

> **Términos**
> - **Estado del arte:** el conjunto de trabajos previos sobre un problema; muestra qué está resuelto y qué falta.
> - **Audio polifónico:** grabación en la que suenan varias notas o instrumentos a la vez.
> - **Transcripción automática:** convertir audio en notas escritas por medio de un programa.
> - **Separación de fuentes:** extraer de una mezcla la pista de cada instrumento.
> - **MIR (Music Information Retrieval):** el área que analiza música por computador.
> - **Makam:** sistema de modos de la música turca, con intervalos menores que el semitono.
> - **Histograma de alturas:** cuánto tiempo suena cada altura, medida con resolución fina.
> - **Armonía funcional:** la teoría que clasifica cada acorde como tónica, subdominante o dominante.
> - **Corpus simbólico:** colección de piezas guardadas como notas (partitura), no como audio.
> - **Métrica no occidental:** sistemas de compás de otras tradiciones, como el usul turco o el tala indio.

**Si preguntan por qué falta la literatura de un área:** «La tabla resume las líneas de las que este trabajo toma algo. La
bibliografía completa está en la diapositiva de referencias.» Todas las citas de la tabla están en
[`referencias_compiladas.md`](referencias_compiladas.md); Riemann (1893) sigue marcado «por verificar el año».

---

## 7 · El algoritmo completo

«Este es el mapa de todo el método, del audio al veredicto de estilo, en tres etapas.

**Primera, la señal:** el audio oficial se separa con Demucs en guitarra y bajo. Luego se calcula la saliencia armónica,
que da evidencia de cada altura posible cada 25 cents.

**Segunda, el núcleo, en amarillo, que es la parte propia del trabajo.** Como la banda repite cada riff con el looper,
primero se busca el ciclo del looper. Después se promedia la altura entre vueltas, se atrae la melodía a su registro
típico, Viterbi traza el contorno y las notas caen en la rejilla de cuartos de tono. Al final se quitan las notas
sueltas, es decir, las breves que no vuelven en las vueltas vecinas.

**Tercera, estructura y estilo:** se detectan pulsos y compases, se elige un acorde por compás con su confianza, se
dibuja el tabroll y se comparan cuatro bloques de rasgos con los corpus.

Cada caja dice en qué diapositiva se explicó ese paso. Abajo está el pseudocódigo con los parámetros reales del código.»

*(Sub-diapositiva del pseudocódigo: no hace falta leerla. Si preguntan, las líneas 3 a 8 son el núcleo del looper.)*

> **Términos**
> - **Saliencia armónica:** evidencia de cada altura en cada instante, sumando la energía de sus armónicos. A diferencia de pYIN, mira todas las alturas a la vez.
> - **Autocorrelación:** comparar la señal consigo misma desplazada en el tiempo; un pico indica cada cuánto se repite.
> - **Viterbi:** algoritmo que elige la secuencia de notas más probable sin saltos innecesarios (Viterbi, 1967).
> - **Programación dinámica:** resolver un problema grande combinando las mejores soluciones de sus partes; aquí, la mejor división en compases (Ellis, 2007).
> - **Confianza κ:** qué tan seguro está el programa del acorde de un compás.
> - **Pseudocódigo:** el algoritmo escrito paso a paso en lenguaje matemático, sin un lenguaje de programación concreto.

---

## 8 · El repositorio en GitHub

«Todo el trabajo es reproducible y está en un repositorio público.

**El notebook es la versión de referencia:** todos los cambios se hacen ahí. `make extract` lo parte en un archivo por celda
y guarda la huella de cada uno. `run_song.py` corre todas las celdas sobre una canción, de punta a punta, y las salidas
quedan en `outputs/`: el tabroll, la armonía, los ciclos y un resumen.

Si alguien edita un módulo a mano, su huella deja de coincidir y la extracción se detiene en vez de borrar el cambio. El
notebook siempre manda.

Además están las referencias (arbitraje, alineaciones y corpus), la documentación, esta misma presentación y 107 pruebas
automáticas. Las partituras no se publican, por derechos de autor.»

> **Términos**
> - **Repositorio (GitHub):** la carpeta del proyecto con todo su historial de cambios, publicada en línea.
> - **Reproducible:** otra persona puede correrlo y obtener los mismos resultados.
> - **Notebook:** documento que mezcla código, texto y gráficas, y se ejecuta celda por celda (aquí, Jupyter/Colab).
> - **Celda:** cada bloque de código del notebook.
> - **Versión de referencia («fuente de verdad» en la diapositiva):** el único lugar donde se edita; todo lo demás se genera desde ahí.
> - **Módulo:** un archivo de código; aquí, una celda del notebook convertida en archivo.
> - **Script:** un programa corto que se corre desde la consola, como `run_song.py`.
> - **make:** herramienta que ejecuta tareas con un solo comando (`make extract`, `make presentacion`…).
> - **Huella:** la huella SHA-256 de cada módulo (ver diapositiva 14): si el archivo cambia, la huella cambia.
> - **Pruebas automáticas:** pequeños programas que verifican que el código sigue dando lo que debe (`pytest`).

---

## 14 · Mejorar la melodía: hipótesis que se prueban

«Para mejorar la melodía probamos varias ideas. Cada una se midió y, según el resultado, se adoptó o se descartó.

- **Adoptadas:**
  - el consenso entre vueltas del looper, que hace la lectura más estable de una vuelta a otra, aunque no sube la medida F de forma clara;
  - la atracción al registro de la melodía, con la que Mata Zyklek pasó de 57 a 64 (en la versión final aporta 5.6 puntos;
    en las otras dos canciones no se distingue de cero);
  - quitar las notas sueltas, que mejora las tres canciones (entre 1.5 y 3.1 puntos) y también el bajo (entre 3.7 y 6.0).
- **Descartadas:**
  - guiarse por la partitura, porque el programa debe servir sin ella;
  - REPET, que deja solo entre el 1 y el 18 % de la melodía;
  - Basic Pitch, que da menos melodía y no tiene cuartos de tono;
  - unir notas iguales seguidas, porque borra re-ataques reales.

Todo se mide con la medida F de notas: el ataque tiene que caer a ±75 ms y la altura en la misma casilla de 24-EDO.
Donde el notebook y la partitura no coincidían, escuchamos los clips a ciegas: en la primera ronda, la partitura tenía razón en
3 de los 5 casos decididos. Por último, dos separaciones de la misma canción daban 57 y 62; por eso el azar quedó fijo.»

> **Términos**
> - **Consenso entre vueltas:** como el loop se repite, en cada punto se combina lo que suena en las distintas vueltas y gana lo que más se repite.
> - **Registro:** la zona de alturas (grave, media o aguda) donde suele ir la melodía.
> - **Medida F:** combina cuántas de las notas detectadas son correctas (*precisión*) y cuántas de las notas reales se encontraron (*exhaustividad*), con la media armónica \(2PR/(P+R)\). Va de 0 a 100. Viene de la evaluación de buscadores (van Rijsbergen, 1979); la «F» no es una sigla. Detalle y ejemplo en el glosario.
> - **Ataque:** el instante en que empieza una nota.
> - **Arbitraje a ciegas:** escuchar los dos clips en orden al azar, sin saber cuál es de la partitura y cuál del notebook.
> - **REPET:** algoritmo que separa lo que se repite de lo que no (Rafii y Pardo, 2013).
> - **Re-ataque:** volver a tocar la misma nota.
> - **Semilla fija:** fijar el azar del programa para que cada corrida dé lo mismo (en la diapositiva: «el azar queda fijo y cada corrida da lo mismo»).
> - **Huella SHA-256:** la huella digital de un archivo: un código de 64 caracteres que cambia por completo si el archivo cambia en lo más mínimo (NIST, 2015). Sirve para saber que dos corridas usaron exactamente el mismo audio. Detalle en el glosario.

---

## 15 · Separar instrumentos: Demucs y BS-RoFormer

«BS-RoFormer separa la guitarra mucho mejor que Demucs: 9.05 dB frente a 5.22. Aun así, la melodía de Sarniezz quedó
igual con los dos, en 44.9, y el bajo hasta bajó un poco, de 78.6 a 76.5. Además, BS-RoFormer tardó una hora en separar
una sola canción.

¿Por qué no mejoró? El separador limpia la guitarra de los demás instrumentos, pero el problema está dentro de la
guitarra: el looper superpone varias capas del mismo instrumento, y ningún separador las distingue.

Que el promedio no cambie no significa que separar dé igual. Por secciones hay cambios en los dos sentidos: donde suenan
dos guitarras sube de 19 a 43, y donde la guitarra toca sola baja de 56 a 40.

Este resultado negativo no invalida el trabajo: en esta canción, un separador mejor no sube el promedio, y eso ubica el
cuello de botella. Por eso Demucs sigue por defecto y BS-RoFormer queda como opción.»

> **Términos**
> - **Separación de fuentes:** sacar de una mezcla cada instrumento por aparte.
> - **Demucs / BS-RoFormer:** dos redes neuronales que separan instrumentos (Rouard et al., 2023; Lu et al., 2024); BS-RoFormer es más reciente y más precisa.
> - **SDR (dB):** *signal-to-distortion ratio*, mide qué tan limpia sale la pista separada. Más alto es mejor.
> - **CPU:** el procesador común del computador, más lento que una tarjeta gráfica para este cálculo.
> - **Resultado negativo:** un experimento en el que la mejora esperada no apareció. También es información.
> - **Cuello de botella:** el paso que limita todo el resultado.

---

## 16 · Background matemático: comparar con estilos

«Para comparar con estilos usamos cuatro fórmulas. Las ilustramos con Primus para no adelantar los resultados de la
banda.

- **La divergencia de Jensen-Shannon** mide qué tan distintos son dos repartos de fundamentales. «My Name Is Mud» está a
  0.15 del centro del rock.
- **El percentil de tipicidad** dice qué parte del corpus está igual o más lejos de su centro que la canción. «My Name Is
  Mud» da 37, casi típica (la típica sería 50). «Jerry Was a Race Car Driver» da 2.2: es rara.
- **La repetición a distancia ℓ** encuentra el ciclo de la música. Pesa 70 % que se repita la misma nota y 30 % que se
  repita el ataque. Jerry se repite cada 8 corcheas, o sea un compás de 4/4.
- **Los dos campos de quintas:** en 24-EDO la quinta mide 14 pasos, y como mcd(14, 24) = 2, el ciclo de quintas se parte
  en dos. Un campo tiene los grados regulares y el otro los grados en cuarto de tono.»

> **Términos**
> - **Divergencia de Jensen-Shannon:** la diapositiva dice «distancia»; el nombre correcto es divergencia, porque la distancia es su raíz cuadrada.
> - **Fundamental:** la nota base de un acorde, la que le da nombre.
> - **Reparto de fundamentales:** qué porcentaje del tiempo pasa la canción sobre cada grado (I, IV, V…).
> - **Divergencia de Kullback-Leibler (D_KL):** la pieza básica de Jensen-Shannon; mide cuánto se aleja un reparto de otro.
> - **Centro del estilo:** el reparto promedio de todas las piezas de un corpus.
> - **Percentil de tipicidad:** el porcentaje de piezas del corpus que están igual o más lejos del centro que la canción. 50 es típica y 0 es más rara que todas.
> - **Corchea:** la mitad de una negra; es la unidad con la que se mide la repetición.
> - **R(ℓ):** cuánto se parece la música a sí misma ℓ corcheas después. Un pico indica un ciclo.
> - **mcd:** máximo común divisor. Que dé 2 significa que el ciclo de quintas recorre solo 12 de las 24 notas y deja las otras 12 aparte.
> - **Campo:** cada uno de esos dos grupos de 12 notas.

---

## 17 · Datos para comparar estilos e influencias

«Medimos 36 canciones con el mismo notebook: las 6 del álbum, 27 de los repertorios comparados (King Gizzard, Zappa,
King Crimson y Gentle Giant) y 3 de Primus, que es el control. La banda cita a Zappa y a Gentle Giant; a King Gizzard lo
propone Mathémusique. Además usamos seis corpus de estilos: rock
(Rolling Stone 200, 200 canciones con dos analistas), práctica común (Kostka-Payne, 46 piezas), jazz (iRealPro, 1 186),
pop (Hooktheory, 121, de las que 91 entran en el test por bloques), radif persa (229) y música indostánica (50). El makam turco y el folk irlandés están descargados,
pero no entraron en la comparación, y el maqam árabe no tiene un corpus simbólico abierto.»

> **Términos**
> - **Rolling Stone 200:** las 200 mejores canciones de rock según la revista Rolling Stone, con su armonía analizada por dos analistas (400 análisis).
> - **Práctica común (Kostka-Payne):** música clásica tonal, de Bach a Brahms, tomada de un libro de texto de armonía; solo trae armonía.
> - **iRealPro:** una aplicación con los acordes de los estándares de jazz.
> - **Radif:** el repertorio clásico de la música persa, organizado en modos.
> - **Indostánica:** música clásica del norte de la India; el corpus trae alturas en 22 *shrutis*, llevadas a los 24 grados.
> - **Makam / maqam:** sistemas de modos de la música turca y árabe, que usan intervalos menores que el semitono.
> - **Corpus simbólico:** piezas guardadas como notas (partitura) y no como audio.

---

## 18 · ¿Qué detecta la metodología usada?

«Comparamos lo que da TabRoll24 con las partituras corregidas de oído. La melodía queda en valores medios: una medida F de
49 en promedio. La fundamental del acorde, en cambio, coincide el **85 %** del tiempo en los compases confiables, como marca
la línea punteada. En Yor Zarad, la canción reservada para la prueba ciega, llega al 90 %.

¿Por qué la armonía es fiable aunque la melodía no lo sea tanto? Por cuatro razones:

1. **El bajo manda:** para decidir la fundamental, el bajo pesa 1 y la voz aguda 0.6, y el bajo es lo mejor transcrito.
2. **Se suma sobre las vueltas del loop:** un error en una vuelta queda en minoría frente a las demás.
3. **La octava no importa:** una nota una octava arriba cuenta como la misma clase de altura.
4. **Se mide por compás y no por nota:** la melodía exige acertar el ataque a ±75 ms; el acorde solo exige saber qué notas
   suenan en el compás.

Lo comprobamos en un experimento aparte: cambiamos solo el peso de la melodía. La melodía de Fabienk varió de 41 a 44 y
la de Sarniezz de 46 a 48, y su fundamental quedó idéntica en las tres ejecuciones. La armonía casi no depende de lo
que le pase a la melodía.»

**Si preguntan si ese acierto es mucho:** «El programa supera a cuatro líneas base en las cuatro canciones. La mejor de ellas,
responder siempre la fundamental más frecuente, da 60 % en promedio; TabRoll24 da 81 %. Son 21 puntos de ventaja, con un
intervalo de 8 a 33. En Sarniezz, sola, la ventaja no es concluyente.»

> **Términos**
> - **Referencia corregida de oído:** la partitura revisada escuchando la grabación; es la respuesta correcta con la que se compara.
> - **Ejecución de referencia:** una ejecución guardada que no se vuelve a tocar, para que los números citados no cambien.
> - **Acierto de la melodía:** la medida F de notas (diapositiva 14): ataque a ±75 ms y misma casilla de 24-EDO.
> - **Acierto de la fundamental:** el porcentaje del tiempo en que la fundamental del acorde coincide con la de la partitura.
> - **Compás confiable:** un compás en el que el programa tiene suficiente evidencia para decidir el acorde (su confianza κ es de al menos 0.5).
> - **Media (4 canciones):** el promedio simple de Fabienk, Mata Zyklek, Sarniezz y Yor Zarad.
> - **Prueba a ciegas:** medir una canción que no se usó para ajustar el programa; en la gráfica es Yor Zarad.
> - **Peso de la melodía:** cuánto cuenta la voz aguda frente al bajo, aquí 1 frente a 0.6.
> - **Clase de altura:** la nota sin importar la octava; todos los Do son la misma clase.

**Si preguntan por Sarniezz:** es la canción más baja en armonía (58 % del tiempo en los 76 compases evaluados; 67 % en los
55 confiables). En la versión del cuaderno del 10-nov daba 72 % (ver [`armonia.md`](armonia.md)): es la más sensible a los cambios de código.
El ♭III **no** es la causa: se acierta en el 87.5 % de sus compases. De los 25 errores, 20 vienen de dos sitios
(`evaluacion_armonia_por_compas.csv` de la corrida `_repro`):

- **♭VIIsus2** (Re sus2: Re, Mi, La), el acorde más frecuente (45 % de los compases), acierta solo el 62 %: se confunde
  con ♭III (Sol, 7 compases) o con i (Mi menor, 6), con los que comparte notas. Los sus2 son ambiguos por naturaleza
  (Re sus2 y La sus4 tienen las mismas notas).
- **I** (Mi mayor, 8 compases) acierta el 12.5 %: casi siempre sale como un acorde sobre VII (Re♯), medio tono abajo.
  Encaja con lo que documenta [`armonia.md`](armonia.md): el bajo detectado en Re♯+ es el Mi de la partitura, un bajo
  a un cuarto de tono que la fundamental redondea hacia abajo.

> «En Sarniezz la armonía baja porque su acorde más usado es un sus2, que comparte notas con sus vecinos, y porque el
> bajo de Mi suena un cuarto de tono bajo y el programa lo lee como Re♯.»

Datos: ejecuciones de referencia del 13-nov-2026 (`evaluacion_melodia.json` y `evaluacion_armonia.json`); gráfica de
`scripts/comparacion/figuras_presentacion.py`.

---

## 19 · Armonía: rock modal, en la periferia del rock

«Aquí hay dos preguntas distintas. La primera es si la canción se parece al centro de un estilo. Frente a rock y pop, que son
los más cercanos, ninguna pasa de 17.7, cuando una pieza típica daría 50.

La segunda es si en el corpus hay piezas parecidas a ella, aunque no sean las del centro. Ahí, cuatro de las seis canciones
tienen vecinos en el rock: Mata Zyklek, Utzp, Yor Zarad y Angor. Fabienk y Sarniezz no los tienen en ningún corpus: en el
mapa caen donde no hay piezas, por el peso de ♭VII y ♭III, y la partitura lo confirma.

¿Es raro quedar sin vecinos en armonía? En el rock le pasa al 1.5 % de los análisis; en la banda, a dos de seis. El azar daría
eso tres veces de cada mil.»

- **19·1, la matriz:** cada casilla es el percentil de la canción frente a un estilo. La columna «¼ %» es el tiempo con
  la fundamental en cuarto de tono; para comparar, esa fundamental se lleva al grado de abajo, porque ningún corpus tiene
  cuartos de tono.
- **19·2, el mapa:** cada punto del fondo es una pieza de un corpus. Cada eje es una componente principal del reparto de
  fundamentales.

> **Términos**
> - **Matriz de tipicidad (la diapositiva dice «de verosimilitud»):** una tabla de canciones por estilos; cada casilla dice qué tan típica es la canción en ese estilo.
> - **Centro y vecinos:** el centro es el promedio del corpus; los vecinos son las cinco piezas más parecidas a la canción. Una canción puede estar lejos del centro y tener vecinos cerca.
> - **Sin vecino:** ningún corpus de 100 piezas o más llega al percentil 5 por vecinos: más del 95 % de las piezas de cada corpus tienen vecinas más cercanas que la canción.
> - **Calibrar:** probar el método con piezas cuya respuesta ya se conoce, para saber cuánto se equivoca.
> - **Pedal:** una nota que se sostiene o se repite mientras la armonía se mueve encima.
> - **♭VII / ♭III:** acordes sobre el séptimo y el tercer grado bajados un semitono; son típicos del rock modal.
> - **Componente principal (PCA):** técnica que resume muchos números en dos ejes para poder dibujarlos, conservando las diferencias más grandes.

---

## 20 · Melodía: cuartos de tono como grados fijos

«Lo nuevo está en la melodía. Entre el 48 y el 82 % de los cuartos de tono de cada canción caen en solo dos grados, que
vuelven en casi todas las vueltas del loop; en Primus, el control, es entre el 28 y el 37 %. Son grados de la escala, no
adornos. En cinco canciones forman dos familias: ♭2+ y ♭6+ sobre frigio (Mata Zyklek, Yor Zarad y Utzp), y 7+, 6+ y ♭3+
sobre dórico (Fabienk y Sarniezz). La frigia es el par más común del radif persa y aparece en cinco de las nueve canciones
de King Gizzard; la dórica no aparece en ninguno de los dos. Angor, con 5 %, es el caso más débil: queda bajo el piso de
ruido y fuera de las dos familias.

Y hay algo más, que es el hallazgo más firme del trabajo: la guitarra y el bajo evitan sonar en campos distintos. Coinciden
así entre un 40 y un 65 % menos de lo que daría el azar, y el resultado se confirma en las cuatro partituras, donde el programa
no interviene. Las seis canciones reúnen grados fijos y campos separados; de las 27 comparadas, solo tres.»

- **20·1:** qué parte del tiempo de la melodía está en cuartos de tono, como grado sostenido o como adorno de paso. La
  franja gris es el piso de ruido.
- **20·2:** el círculo de dos campos por canción. El área de cada punto es el tiempo en ese grado y las líneas son los
  pasos melódicos más frecuentes.
- **20·3, el círculo en movimiento:** Mata Zyklek de 0:42 a 1:12, con tónica Sol. Las voces giran sobre Sol y Sol♯+
  (♭2+), el cuarto de tono del riff. Frente a la partitura corregida, el círculo da el mismo grado el 90 % del tiempo en
  la voz aguda y el 88 % en la grave. Cuando falla, lee Sol♯+ como Sol.

> **Términos**
> - **Campo:** cada mitad de doce notas de 24-EDO: la regular y la de cuarto de tono (diapositiva 16).
> - **Mezcla de campos:** el tiempo en que la guitarra y el bajo suenan a la vez en campos distintos.
> - **Grado fijo:** una nota que pertenece a la escala y vuelve siempre en el mismo lugar.
> - **Adorno / nota de paso:** una nota breve que solo conecta otras dos.
> - **Piso de ruido:** lo que el programa marca como cuarto de tono en música que no los tiene (Primus). Por debajo de ese nivel, la cantidad no prueba nada por sí sola.
> - **Frigio:** modo menor con el segundo grado bajado (♭2); suena «oriental» o «flamenco».
> - **♭2+:** el segundo grado bajado un semitono y luego subido un cuarto de tono.
> - **Voz aguda / voz grave:** la línea más alta (guitarra) y la más baja (bajo).

**Si preguntan por Sarniezz y la familia dórica:** «El ejemplo claro es Fabienk. En Sarniezz, el 7+ viene sobre todo del bajo,
y en su partitura la concentración de la melodía es del 42 %, apenas sobre el control.»

**Si preguntan si la banda separa los campos a propósito:** «No lo sabemos. Lo que suena es compatible con la regla de Hába; eso
no prueba que la apliquen de forma deliberada.»

---

## 21 · Síntesis: ritmo, forma y estilo

**3a · ciclos métricos**
«Esta gráfica mide cuánto se repite la música consigo misma cuando la comparo ℓ corcheas después. Un pico alto y
aislado es un ciclo largo y estable. Mata Zyklek tiene su pico en 20 corcheas, que son dos compases de 5. Fabienk lo
tiene en 28, dos compases de 7. Son los tiempos que menciona la banda y que planteamos en la hipótesis.»

Si hay tiempo: «Yor Zarad también repite cada 28. Las otras tres no van en 5 ni en 7, así que la frase de la banda describe la
mitad del álbum.»

**3b · clasificación por corpus**
«Cada casilla es el percentil de tipicidad de una canción frente a un corpus: 0 es atípica, 50 es típica y 100 es muy
típica. El número de abajo separa ese promedio por bloque: A es armonía, E escala, ¼ cuartos de tono y M metro. Así se
ve de dónde sale cada color. Por ejemplo, Sarniezz da 34 en rock, pero solo por el metro, porque su armonía da 0. Las
columnas rayadas son corpus de menos de 100 piezas, que no cuentan para el veredicto.»

**3c · qué corpus gana cada bloque**
«Si cuento qué corpus gana cada bloque, el rock gana 8 de 24, el radif 7 y en 9 casos no hay vecino. El rock gana sobre
todo en armonía, y el radif en cuartos de tono. Cinco de las seis canciones tienen algún bloque sin vecino; en el rock le
pasa al 5.2 % de los análisis. Buena parte de eso es el metro, porque los corpus casi no tienen compases cambiantes: con la
armonía sola quedan dos canciones, y la diferencia con el rock se mantiene.

Por canciones, el pariente más cercano es King Gizzard: lo es de cinco de las seis.»

**Si preguntan…**
- **…por qué solo dos canciones en la 3a:** «Son las que muestran los ciclos de 5 y 7. Sarniezz y Utzp van en 4, con
  picos en 16 y 32 corcheas, y Angor en 6, con pico en 24. Yor Zarad repite cada 28, como Fabienk. Las curvas de las 36
  canciones están en el apéndice G del escrito.»
- **…si el rock progresivo también queda sin vecino:** «Sí: 18 de las 27 canciones comparadas, sin diferencia significativa con
  la banda. Por eso la conclusión no se apoya en ese conteo, sino en los cuartos de tono.»
- **…por qué King Gizzard, si la banda no lo cita:** «Lo propone Mathémusique. Es un parentesco medido, no una influencia
  demostrada.»
- **…por el 83 de Mata Zyklek en clásica:** «No es un parecido real. Kostka-Payne tiene solo 46 piezas y solo
  armonía, y en un corpus chico casi todo parece típico; por eso va rayado y no cuenta. Además, la armonía de Mata
  Zyklek es un pedal: 89 % del tiempo sobre I y 6 % sobre V, un reparto tónica-dominante que tiene cualquier corpus
  tonal (en Kostka-Payne, I y V suman el 63 % del tiempo). Por eso también sale alta en rock (80) y en jazz (73).»

> **Términos**
> - **Ciclo métrico:** cada cuántas corcheas se repite el patrón; 20 corcheas son dos compases de 5.
> - **Percentil de tipicidad:** el porcentaje de piezas del corpus que están igual o más lejos de su centro que la
>   canción.
> - **Bloque de rasgos:** las medidas de una misma dimensión: armonía, escala, cuartos de tono o metro.
> - **Ganar un bloque:** que un corpus sea el más parecido a la canción en esa dimensión, con percentil de al menos 5.
> - **Sin vecino:** ningún corpus llega al percentil 5 en ese bloque.
> - **Radif:** el repertorio clásico de la música persa, organizado en modos (dastgah) con intervalos menores que el
>   semitono.
> - **«Flying Microtonal Banana»:** álbum de King Gizzard tocado con guitarras de cuartos de tono.

---

## 22 · Conclusiones

«La pregunta era si la banda encaja en un estilo existente o es una propuesta nueva. La respuesta: parte de un lenguaje
conocido, el rock modal, pero no encaja en ninguno de los estilos medidos, y lo que la distingue son sus cuartos de tono.
Tres conclusiones:

1. **La armonía es rock modal, en la periferia.** Cuatro de seis canciones tienen vecinos en el rock, pero ninguna pasa de
   17.7 sobre 50 frente al centro. Fabienk y Sarniezz no tienen vecinos en ningún corpus.
2. **Los cuartos de tono son lo propio de la banda.** Dos grados concentran entre el 48 y el 82 % de ellos, y la guitarra y
   el bajo evitan mezclar los dos campos. Las seis canciones reúnen las dos cosas; de las 27 comparadas, solo tres.
3. **Ningún corpus explica el conjunto en cinco de las seis.** Aun sin contar los cuartos de tono, solo Utzp encaja en el rock.
   Y el método no exagera: en el rock encuentra un estilo el 92 % de las veces.

La conjetura era que la banda recombinaba lenguajes existentes. Se cumple solo en Utzp. En las otras cinco, alguna dimensión ya
no tiene vecinos: no es solo una mezcla.»

**Si preguntan por las hipótesis:** H1, armonía: 4 de 6. H2, melodía: 6 de 6. H3, metro: 3 de 6. H4, combinación: 5 de 6. La
hipótesis nula (la banda es un caso más del rock) se rechaza: p = 2.2 × 10⁻⁶ con los cuatro bloques y 0.003 con la armonía sola.

**Si preguntan por el radif:** «El parecido viene del bloque de cuartos de tono, no del de escala en 12 notas, que no
discrimina. Y es un parecido de escala, no de influencia.» (Sección 8.4 del escrito.)

**Si preguntan por los límites:** «Hay un solo anotador, y las referencias se corrigieron en el mismo proceso en que se construyó el programa;
solo una canción se reservó para la prueba ciega, y algunos criterios se ajustaron cuando ya había medidas de la banda. Por eso
se repitió el test con 22 variantes de los umbrales, y la conclusión se mantiene.» (Sección 8.5.)

> **Términos**
> - **Híbrido (la diapositiva usa esta palabra):** algo que combina rasgos de varios estilos. El escrito ya no lo usa como conclusión, porque la banda no se limita a combinar.
> - **Periferia:** cerca de un estilo, pero lejos de su centro.
> - **Rock modal:** rock que usa modos (dórico, frigio, mixolidio) en lugar de la escala mayor o menor clásica.
> - **Familia de escala:** grupo de canciones que ponen sus cuartos de tono en los mismos grados.
> - **Grado fijo:** una nota de la escala que vuelve en cada vuelta del loop, no un adorno de paso.

---

## 23 · Trabajo futuro

«El siguiente paso es un tabroll que mejore solo, para cualquier canción. Es un ciclo de cuatro pasos:

1. sintetizar partituras de Guitar Pro con cuartos de tono;
2. entrenar con ellas un transcriptor en 24-EDO;
3. transcribir canciones nuevas;
4. validar con referencias de oído.

Así habría datos de entrenamiento sin transcribir a mano; la validación de oído es la que impide que los errores del modelo se
refuercen. Además:

- **Melodía:** tratar las vueltas del looper como varias tomas de la misma frase, para separar las capas.
- **Armonía:** elegir el centro tonal de forma robusta en cualquier canción; hoy falla en "Tommy the Cat".
- **Datos y producto:** un corpus de maqam árabe y uno de metal progresivo (ProgGP), un tabroll web interactivo, otros músicos microtonales como King
  Gizzard y Sevish, y el uso en la enseñanza.»

> **Términos**
> - **Sintetizar:** generar con el computador el audio de una partitura.
> - **Entrenar:** enseñar a un modelo con ejemplos cuya respuesta ya se conoce.
> - **Toma:** cada grabación de una misma frase; varias tomas permiten promediar y limpiar.
> - **Robusto:** que funcione bien también en casos difíciles o distintos.
> - **Maqam:** sistema de modos de la música árabe, con intervalos de cuarto de tono.
> - **Sevish:** compositor de música electrónica microtonal.

---

## Lo que la presentación aún dice distinto

Al actualizar `presentacion/index.html`, revisar:

| Diapositiva | Dice | Debe decir |
|---|---|---|
| 8 | «una herramienta reproducible», «fuente de verdad», «partituras y corpus» | TabRoll24, «versión de referencia», sin partituras |
| 14 | la partitura tenía razón «la mitad» de las veces | 3 de los 5 casos decididos |
| 16 | «Distancia de Jensen-Shannon» | divergencia |
| 17 (notas) | las influencias que cita la banda, con King Gizzard y King Crimson | repertorios comparados |
| 19 | «matriz de verosimilitud»; en las notas, «sin vecino» el 37.5 % | matriz de tipicidad; 4 de 6 con vecinos en el rock |
| 20 | no aparece la separación de campos | es el hallazgo más firme |
| 21 (notas) | King Gizzard, «el vecino más cercano», sin matiz | de cinco de las seis canciones |
| 22 | «Un híbrido con un elemento nuevo»; armonía que «no encaja en ningún estilo»; 37.5 % frente a 5.2 % | la respuesta de la diapositiva 22 de este guion. El 37.5 % cuenta bloques (9 de 24) y el 5.2 %, canciones: no se comparan |
