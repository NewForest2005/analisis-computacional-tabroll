# Evolución de la tesis

**Pregunta:** ¿la música de Angine de Poitrine encaja en un estilo existente o es una propuesta nueva? Se responde analizando por computador los círculos armónicos y los ciclos melódicos de sus canciones.

Canciones analizadas: las seis del *Vol. II* (Fabienk, Mata Zyklek, Sarniezz, Utzp, Yor Zarad y Angor). Control: Primus (Tommy the Cat, My Name Is Mud y Jerry Was a Race Car Driver). Repertorios comparados: King Gizzard, Zappa, King Crimson y Gentle Giant (27 canciones).

El programa que resultó de este proceso se llama **TabRoll24**. Esta nota cuenta el recorrido; las cifras finales y su discusión están en el escrito ([`escrito/escrito.pdf`](escrito/escrito.pdf)).

Lo que sigue va en orden. Cada paso dice qué se hizo, qué salió y qué se descartó.

---

## 1. El programa: un cuaderno que transcribe en 24-EDO

- La banda toca en cuartos de tono (24 notas por octava). Ninguna herramienta estándar transcribe así, de modo que se armó un cuaderno propio.
- El cuaderno separa la guitarra y el bajo con Demucs, sigue la altura con saliencia y Viterbi, saca las notas, los compases y los ciclos del looper, y analiza la armonía por compás.
- Produce el tabroll (al estilo de Hooktheory), el círculo armónico y los ciclos melódicos.
- El cuaderno empezó en Colab y pasó a GitHub porque se acababa la RAM. Cada celda tiene su copia en `src/tabroll/cells/`.

## 2. Cómo saber si el programa acierta

- **Primera idea: comparar contra la partitura oficial de Guitar Pro.** Se descartó como criterio, porque la partitura también se equivoca y la de Fabienk es de la versión en vivo. Quedó solo como comparación.
- **Criterio adoptado: partituras corregidas de oído por el autor**, con clips de la grabación contra la partitura sintetizada. Así se hicieron Sarniezz y Fabienk (9-nov); Mata Zyklek se tomó de la transcripción de la sesión de KEXP.
- **Medida:** F de notas, con ataque a ±75 ms y altura a ±25 cents, es decir, la misma casilla de 24-EDO. Se mide para la melodía principal (elegida por el autor en cada sección) y para el bajo.
- **Arbitraje a ciegas** donde el cuaderno y la partitura no coinciden: el autor elige entre versiones en orden al azar, con controles y con la regla fijada antes de escuchar.
  - Ronda 1 (13-nov): la partitura tenía razón en 3 de los 5 casos decididos. Un desacuerdo no basta para corregir.
  - Ronda 2 (14-nov): se corrigieron tres notas de Sarniezz y se quitaron de la referencia de Fabienk notas de la guitarra 1 que no suenan.
- **Reproducibilidad (13-nov):** Demucs con semilla fija y huellas de los archivos. Con dos separaciones distintas, la misma canción daba 57 y 62: las diferencias de ese tamaño se atribuyen a la separación y no se toman como hallazgos.
- **Se quitó todo lo que usaba la partitura para guiar el análisis** (el selector de pista por el .gp y los ajustes por canción). El programa tiene que servir con canciones sin partitura.
- **Líneas base:** la fundamental se comparó con cuatro reglas simples. TabRoll24 las supera en las cuatro canciones; en la media, por 20.9 puntos sobre la mejor (80.6 frente a 59.7 %). En Sarniezz, sola, la ventaja no es concluyente.

## 3. La línea melódica: qué se probó

Resultado final (F de la melodía principal): Fabienk 46.2, Mata Zyklek 66.4, Sarniezz 44.9. Bajo, en el mismo orden: 69.2, 83.0 y 78.6.

| Idea | Qué pasó | Estado |
|---|---|---|
| Consenso entre vueltas del looper | Lectura más estable (82–92 % de los cuadros se repiten, frente a 63–76 %); en F no hay mejora medible: −1.2 / −3.9 / +1.2 (Fabienk / Mata Zyklek / Sarniezz) | Adoptada |
| Atracción al registro de la melodía | Sube Mata Zyklek de 57 a 64; en la versión final aporta −0.4 / +5.6 / +1.2 | Adoptada |
| Quitar notas sueltas | +1.5 / +3.1 / +2.7 | Adoptada |
| Guiar con la partitura (.gp) | El programa debe servir sin partitura; además, no mejoraba de forma estable | Descartada |
| Unir notas iguales seguidas | Borra re-ataques reales | Descartada |
| REPET (separar lo que se repite en el loop) | Solo deja el 1–18 % de la melodía en primer plano | Descartada |
| Elegir la capa más nueva del looper | Funciona sobre la partitura, falla sobre el audio | Descartada |
| Estéreo por canal | La melodía sigue tapada en la mitad de los cuadros | Descartada |
| Basic Pitch (Spotify) | Encuentra menos melodía y no da cuartos de tono | Descartada |
| Votar la altura entre vueltas, refinar por armónicos, prueba de octava, otros umbrales | Ninguna mejora las tres canciones a la vez | Descartadas |
| Bajar el piso de la voz aguda | Empeora las tres canciones | Descartada; queda por probar un piso que baje solo en los riffs graves |

## 4. La prueba a ciegas

- **Yor Zarad** se reservó sin abrir ninguna salida del cuaderno. La referencia se armó con las tablaturas de los PDF y los audios por pista de Guitar Pro, y la verificó el autor de oído (26 clips, 6 de ellos a ciegas).
- **Medida única:** melodía principal 36.8, sin contar la octava 47.7, bajo 68.6. El centro de la canción coincide con el de la partitura.
- **Armonía, medida sobre la misma ejecución:** fundamental 87.8 % (90.2 % en los compases confiables). Con la melodía más baja del álbum, la armonía sale entre las mejores.
- **Fallo encontrado:** el riff grave sale una octava arriba, porque la voz aguda nunca baja de Si2. El autor confirmó a ciegas que la referencia tenía razón.
- **Utzp** era la segunda prueba a ciegas. Su referencia no pasó la verificación de oído (ritmo de las guitarras de acordes) y se aparcó. Después se usó como una canción más.

## 5. La armonía

- Acorde por compás en 24-EDO: fundamental, calidad (incluidas las terceras neutras), grado, función (Riemann) y eje (Lendvai), con una medida de confianza.
- **Centro:** se descartó elegirlo automáticamente por el bajo, porque en Sarniezz y Fabienk el bajo descansa en ♭VII. Se usa el centro que coincide con el oído.
- **Referencia completa (14-nov):** se sumaron todas las guitarras de Guitar Pro a la referencia corregida. La medida casi no cambió (+0 a +1.3 puntos), así que la de antes era representativa.
- **Fundamental correcta:** Fabienk 81.6 %, Mata Zyklek 95.4 %, Sarniezz 57.5 % y Yor Zarad 87.8 %; la media en los compases confiables es del 84.7 %. Sarniezz es el punto débil: por su riff cromático en cuartos de tono, por su acorde ♭VIIsus2, que comparte notas con los vecinos, y porque su bajo de Mi suena un cuarto de tono bajo.
- **Arreglo con Primus:** la confianza castigaba los compases fuera de ciclo, así que una canción sin looper salía con el 20 % confiable. Se arregló (sin ciclos, no se castiga) y pasó al 50–72 %.
- **Límite que sigue abierto:** fuera de la banda falla la elección del centro (Tommy the Cat sale en Sol en vez de Mi).

## 6. Comparación con estilos

Se probó en este orden:

1. **Pop: 9 álbumes analizados por Hooktheory.** La banda queda lejos: 0.40–0.59 por álbumes, cuando los álbumes entre sí no pasan de 0.07. La comparación final se hizo canción a canción: la divergencia mediana va de 0.44 (Mata Zyklek) a 0.72 (Sarniezz), y entre piezas de pop es de 0.21.
2. **Tarjetas al estilo de Hooktheory.** Las cinco métricas de Hooktheory son percentiles contra su base de 40 000 canciones y no se pueden recalcular, así que se usan valores crudos y las de Hooktheory solo como contexto. Hooktheory tiene una sola canción de la banda (el riff de Fabienk).
3. **Pruebas de estilo con reglas y cifras publicadas** (rock, práctica común, jazz, pentatónica, tonos enteros, dodecafonismo, minimalismo, microtonal). Sirvieron para descartar: jazz, práctica común, tonos enteros y dodecafonismo no encajan en ninguna canción. Problema: los umbrales eran propios y sin calibrar.
4. **Matriz de tipicidad con corpus** (al principio, «de verosimilitud»), que reemplazó a los umbrales: rock (Rolling Stone 200), práctica común (Kostka-Payne), jazz (iRealPro, 1 186 estándares) y pop. Cada canción se ubica dentro de la distribución real de cada estilo.
   - Frente al centro de cada estilo, ninguna canción de la banda es típica: todas quedan bajo el percentil 18, y tres de ellas bajo el 8.
   - Las canciones de pedal (Mata Zyklek, Utzp y Angor) quedan en el borde del rock. Fabienk y Sarniezz caen donde no hay piezas de ningún corpus (mucho ♭VII y ♭III).
5. **Radares** con una punta por estilo, separados en armonía, melodía y ritmo. La primera versión tenía cada punta en su propia escala; se corrigió con el percentil de tipicidad. No están en el escrito, salvo como versión descartada.
6. **Test por bloques**, el método final: separa armonía, escala, cuartos de tono y metro, y mira si la canción tiene *vecinos* en cada corpus, no solo si se parece al centro. Se calibró con 388 análisis de rock y con el error medido en Primus.
   - Cuatro de las seis canciones tienen vecinos en la armonía del rock; Fabienk y Sarniezz, en ningún corpus.
   - Cinco de seis tienen algún bloque sin vecino, frente al 5.2 % del rock. Con la armonía sola son dos, frente al 1.5 %.
   - Detalle y límites en [`verosimilitud_por_bloques.md`](verosimilitud_por_bloques.md).

## 7. Los cuartos de tono

- **Primera lectura, equivocada:** la punta microtonal salía baja. Se medía solo la cantidad, y las fundamentales de los acordes casi nunca caen en cuarto de tono.
- **Piso de ruido:** en Primus, que no usa cuartos de tono, el cuaderno marca el 9–13 % de la melodía en cuartos de tono (bends, slides).
- **La división adorno/grado por duración no sirvió:** Primus también da «grados».
- **Lo que sí separa a la banda es la concentración:** dos grados fijos reúnen entre el 48 y el 82 % de los cuartos de tono, y son grados que vuelven en casi todas las vueltas del ciclo. En Primus están repartidos (28–37 %).
- **Dos familias de escala en cinco canciones:**
  - ♭2+ y ♭6+ sobre un frigio (Mata Zyklek, Utzp, Yor Zarad). Es el par más común del radif persa y de King Gizzard.
  - 7+, 6+ y ♭3+ sobre un dórico (Fabienk, Sarniezz). No aparece en ninguno de esos dos repertorios, pero el único ejemplo claro es Fabienk.
  - Angor queda fuera de las dos y es el caso más débil (5 % de cuartos de tono, bajo el piso de ruido).
- **Los campos, el hallazgo más firme:** la guitarra y el bajo evitan sonar en campos distintos de 24-EDO, entre un 40 y un 65 % menos que el azar. Las cuatro partituras lo confirman, sin el programa de por medio.
- **Lo que distingue a la banda es reunir los rasgos:** las seis canciones cumplen a la vez concentración, duración y separación de campos; de las 27 comparadas, solo tres.

## 8. Primus: de posible influencia a control

- **Comparación por tarjetas, partituras y cuaderno:**
  - Tommy the Cat comparte con Fabienk y Sarniezz el centro (Mi, según la partitura), el modo dórico y las fundamentales 1, ♭3 y ♭7.
  - My Name Is Mud es un pedal, como Mata Zyklek.
- **Diferencias:** Primus no tiene ciclos de looper ni cuartos de tono concentrados, y cambia más de acorde.
- **Aviso:** ninguna fuente pública consultada cita a Primus como influencia de la banda. La banda cita rock turco, Zappa, Gentle Giant, John Scofield y el techno (entrevista en *Noize* y podcast *Aucard de Tours*). King Gizzard no lo cita la banda: lo pone como precedente Mathémusique; David Bennett compara un tema con el maqam hijaz. Primus se presenta como comparación propia y como control: no usa cuartos de tono, así que mide el error del programa.

## 9. Lo descartado o aparcado

- **Comparar con escuelas clásicas concretas** (vienesa, alemana, francesa), impresionismo y Gershwin: no hay corpus descargables. Solo hay rasgos cualitativos.
- **La referencia de Utzp:** falta leer la figuración rítmica del pentagrama.
- **La genealogía completa de influencias:** no se hizo. El escrito contrasta una por una las influencias declaradas y las propuestas por analistas (sección 8.4).
- **La síncopa del radar rítmico:** con la regla actual da lo mismo que el azar.

## 10. Respuesta

La primera respuesta, provisional, fue «un híbrido con un elemento nuevo». La final es más precisa: la música de la banda parte de un lenguaje conocido, el rock modal, pero **no encaja en ninguno de los estilos medidos**, y lo que la distingue, también de los repertorios más cercanos, es el uso de los cuartos de tono.

- **Melodía:** los cuartos de tono son grados fijos de la escala, y la guitarra y el bajo evitan mezclar los dos campos. Las seis canciones reúnen ambos rasgos, frente a 3 de las 27 comparadas.
- **Armonía:** rock modal, sin dominante con sensible, en la periferia del rock. Cuatro canciones tienen vecinos en él; Fabienk y Sarniezz se desplazan hacia ♭VII y ♭III, una zona que ningún corpus ocupa.
- **Metro y forma:** ciclos de looper muy estables; tres canciones repiten cada dos compases de 5 o de 7, como dice la banda.
- **Conjunto:** sin contar los cuartos de tono, ningún corpus explica a la vez la armonía, la escala y el metro en cinco de las seis. La excepción es Utzp, que sin ellos sería rock.

La conjetura inicial (una recombinación de lenguajes existentes) se confirma solo en parte: describe a Utzp, pero en las otras cinco alguna dimensión no tiene vecinos.

**Límites:** la melodía tiene una medida F de entre 37 y 66; la fundamental de Sarniezz, un 58 % de acierto; hay un solo anotador y una sola prueba ciega; son pocas canciones; los corpus de armonía no tienen cuartos de tono; y quedar sin vecino también es frecuente en el rock progresivo.

## 11. Fuentes audiovisuales y correcciones de transcripción

Las declaraciones de la banda se documentan con el podcast de *Aucard de Tours* y cuatro videos de análisis o
entrevista. La transcripción francesa del podcast usada en la investigación es una transcripción de trabajo del
tramo 1:33–2:58, no una transcripción oficial; la palabra «ensemble» queda pendiente de confirmación auditiva.
El pasaje describe el dúo de guitarra y bajo microtonales, la construcción por loops, la repetición con build-up,
la relación estructural con el techno, la tradición rock instrumental y el uso de 5 y 7 tiempos.

Se corrigieron recurrentemente los nombres «Angine de Poitrine», «Khn», «Sarniezz», «Utzp», «Mata Zyklek»,
«Fabienk» y «Yor Zarad», además de los términos «quarts de ton», «en sept temps», «King Gizzard», «Sevish»,
«maqam Hijaz», «frigio», «microtonal», «Alois Hába» y «xenarmónico». «Enorie», «Ababa hôtel» y «Cherpa/Sherper»
no se identificaron y quedan fuera de las afirmaciones de la tesis.

Fuentes: Khn de Poitrine, *Aucard de Tours* (26-feb-2026, 1:33–2:58); Mathemusique/Paul Lascabettes
(16-may-2026); Levi McClain (7-sep-2026); y Thomas Little/Classical Nerd (17-ene-2019). David Bennett, «How
Angine de Poitrine use Microtonality» (21-mar-2026); y la entrevista de la banda en *Noize Magazine*.
Los enlaces completos están en `references/referencias_completas.md`.
