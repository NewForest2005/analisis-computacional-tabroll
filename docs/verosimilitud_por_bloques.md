# El test por bloques: resultado y límites

El test compara cada canción con los corpus en cuatro bloques: armonía, escala en 12 notas, cuartos de tono y metro. Un bloque
queda «sin vecino» si ningún corpus de 100 piezas o más alcanza el percentil 5. El método se explica en la sección 5.8 del
escrito ([`escrito/escrito.pdf`](escrito/escrito.pdf)); los resultados, en la 7.8, y los límites, en las secciones 8.3 a 8.5.
Las cifras de esta nota son las de ese documento.

| Canción | Veredicto |
|---|---|
| Fabienk | sin vecino: armonía, cuartos de tono y metro |
| Mata Zyklek | sin vecino: metro |
| Sarniezz | sin vecino: armonía, escala y cuartos de tono |
| Utzp | síntesis de lenguajes existentes |
| Yor Zarad | sin vecino: metro |
| Angor | sin vecino: metro |

Cinco de las seis canciones tienen algún bloque sin vecino, frente al 5.2 % de los 388 análisis de rock
(p = 2.2 × 10⁻⁶). Si se cuenta solo la armonía quedan dos, Fabienk y Sarniezz, frente al 1.5 % del rock (p = 0.003).

## Límites

**1. El parecido con el radif persa es de escala, no de influencia.**

El test mide si la distribución de los cuartos de tono de una canción tiene vecinos cercanos entre las piezas del Radif Corpus
(Kanani et al., 2025). Cuatro de las seis canciones los tienen: Mata Zyklek (percentil 13.5), Utzp (32.3), Yor Zarad (10.9) y
Angor (35.4). Fabienk (0.4) y Sarniezz (3.9) quedan por debajo del umbral de 5.

Esto quiere decir que la banda usa grados fijos en cuarto de tono y que, fuera de la familia dórica, los reparte de forma
parecida a esa tradición. No prueba que la banda conozca el radif ni que lo haya tomado como modelo. El mismo reparto podría
venir de otra tradición sin corpus simbólico disponible (por ejemplo, el maqam árabe) o de una elección propia. Para hablar de
influencia harían falta fuentes externas.

**2. El bloque de escala en 12 notas no distingue a la banda del control.**

En ese bloque, los cuartos de tono se reparten entre los dos semitonos vecinos y la melodía se compara con corpus de 12 notas.
Las canciones de Primus, que no usan cuartos de tono, salen tan típicas como las de la banda («Tommy the Cat», 9.6, y «My Name
Is Mud», 6.1, en el radif, frente a valores de 0.9 a 9.6 en la banda). La causa más probable es que las melodías de los corpus
(la voz en el RS 200 y una notación de tradición oral en el radif) no son del mismo tipo que la voz aguda que extrae
TabRoll24, que en estas grabaciones es sobre todo guitarra y bajo. Ninguna conclusión se apoya en este bloque por sí solo, e
incluirlo o retirarlo no cambia ninguna.

**3. El compás cambiante queda «sin vecino», no demostrado como nuevo.**

Según la lectura del programa, Fabienk, Mata Zyklek, Yor Zarad y Angor combinan compases distintos dentro de la misma canción
(Fabienk: 53 % del tiempo en 7, 18 % en 4 y 9 % en 3). En Mata Zyklek, lo más probable es que esa mezcla sea un error de lectura
de un compás de 5.

En los dos corpus con compás, casi ninguna pieza hace eso: 14 de los 400 análisis del RS 200, que corresponden a siete
canciones, y 6 de las 1 186 piezas del iRealPro. Son antecedentes demasiado escasos para que una canción de la banda encuentre
cinco vecinos. SymbTr (makam turco), con usules de 7, 9 y 10 tiempos pero uno solo por pieza, se revisó y no entró en la
comparación final.

El resultado dice, entonces, que faltan antecedentes en los corpus revisados, no en toda la música. Los estilos más cercanos en
la literatura son el rock progresivo y el math rock; el corpus que permitiría comprobarlo, ProgGP (Loth et al., 2023), no
estuvo disponible.

**4. Las familias de cuartos de tono frente a los corpus.**

Se contaron los dos grados en cuarto de tono más usados de cada pieza, desde la tónica:

| | Piezas con cuartos de tono (≥ 2 %) | Par más usado = ♭2+ y ♭6+ (familia frigia) | Par más usado dentro de 7+, 6+, ♭3+ (familia dórica) |
|---|---:|---:|---:|
| Radif Corpus | 190 de 229 | 43 (el par más común del corpus) | 0 |
| Indostánico | 0 de 50 | — | — |
| King Gizzard (medido con TabRoll24) | 9 de 9 | 5 | 0 |
| Angine de Poitrine | 6 de 6 | 3: Mata Zyklek, Utzp, Yor Zarad | 2: Fabienk (7+, 6+), Sarniezz (7+, ♭3+) |

La familia frigia no es exclusiva de la banda: es la más común del radif y la de King Gizzard. La dórica no aparece en ninguno
de esos dos repertorios, los únicos de la comparación con cuartos de tono reales, pero su único ejemplo claro es Fabienk: en
Sarniezz, el 7+ viene sobre todo del bajo. Angor no pertenece a ninguna de las dos familias.

El corpus indostánico no aporta cuartos de tono: sus 22 *shrutis* caen todos en los 12 grados regulares al pasarlos a 24. La
tónica del radif se toma como la última nota de cada pieza, así que el reparto por grados es aproximado.

**5. Quedar sin vecino no distingue a la banda del rock progresivo.**

De las 27 canciones comparadas (King Gizzard, Zappa, King Crimson y Gentle Giant), 18 tienen también algún bloque sin vecino, sin
diferencia significativa con la banda (p = 0.39). Lo que sí la separa es reunir tres condiciones a la vez: cuartos de tono
concentrados en dos grados, presentes al menos 10 s, y guitarra y bajo que evitan sonar en campos distintos. Las cumplen las seis
canciones del álbum y 3 de las 27 comparadas (p = 7.6 × 10⁻⁵).

**6. Parte de los criterios se fijó después de ver datos de la banda.**

El mínimo de 10 s y la prueba de campos se añadieron para descartar falsos positivos, cuando ya se conocían medidas de la banda.
Lo compensa en parte el análisis de sensibilidad: en 22 variantes de los umbrales, entre cuatro y seis de las seis canciones
quedan con algún bloque sin vecino.

Si vuelves a correr el test con otras ejecuciones del cuaderno, revisa estas cifras antes de citarlas.
