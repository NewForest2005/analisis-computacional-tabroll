# Fuentes del material de terceros

El repositorio no distribuye el material protegido por derechos de autor que se consultó durante la investigación. Este
documento identifica cada fuente, indica su uso en el trabajo y remite al sitio donde puede obtenerse. Las referencias
completas, en formato APA, figuran en la bibliografía del escrito (`docs/escrito/escrito.pdf`).

## 1. Material no incluido en el repositorio

### 1.1. Grabaciones

| Obra | Uso | Fuente |
|---|---|---|
| Angine de Poitrine, *Vol. II* (seis canciones) | Objeto de análisis | [Bandcamp de la banda](https://anginedepoitrine.bandcamp.com) |
| Angine de Poitrine, *Full Performance (Live on KEXP)* | Contexto y fragmento de la presentación | [YouTube](https://www.youtube.com/watch?v=0Ssi-9wS1so) |
| Primus, King Gizzard & the Lizard Wizard, Frank Zappa, King Crimson y Gentle Giant | Control y repertorios de comparación | Ediciones comerciales de cada artista |

Cada archivo de audio de la banda se identifica en el apéndice H del escrito mediante su huella SHA-256, que permite
comprobar si una copia coincide con la analizada.

### 1.2. Transcripciones y partituras

| Obra | Autoría | Uso | Fuente |
|---|---|---|---|
| *Mata Zyklek* (KEXP), 60 páginas | Stephen Weigel | Referencia de la melodía y del bajo | [Página oficial del autor](https://www.stephenweigelcomposerperformer.com/tunings-used) |
| *Sarniezz*, 11 páginas | Andrew Kahler | Referencia de la melodía y del bajo | [MuseScore](https://musescore.com/user/29929754/scores/33878204) |
| *Fabienk*, 11 páginas | Andrew Kahler | Referencia de la melodía y del bajo | [MuseScore](https://musescore.com/user/29929754/scores/33878105) |
| *Fabienk* (bajo microtonal) | Dave D'Aranjo | Comprobación del tempo | [Sitio del autor](https://www.davedaranjo.com) |
| *Mata Zyklek*, *Sarniezz*, *Fabienk*, *Utzp* y *Yor Zarad* | Guitar Pro | Referencia de acordes y referencia de Yor Zarad | [Blog de Guitar Pro](https://www.guitar-pro.com/blog/p/59190-play-5-angine-de-poitrine-guitar-extracts-and-discover-their-gear-free-guitar-pro-files-included) |

Tampoco se incluyen los archivos que reproducen nota a nota esas transcripciones: las referencias corregidas de oído
(`*_partitura.py`, `mata_zyklek_loops.py`, `yor_zarad_notas.csv`), las notas extraídas de Guitar Pro (`*_gp.json`) y las
referencias completas de acordes (`completas/`). Sí se publican las correcciones y respuestas del arbitraje a ciegas
(`arbitraje/`) y las alineaciones temporales (`alineaciones/`).

### 1.3. Textos sobre Alois Hába

| Obra | Fuente |
|---|---|
| Hába, A. (1927). *Neue Harmonielehre des diatonischen, chromatischen Viertel-, Drittel-, Sechstel- und Zwölftel-Tonsystems*. Kistner & Siegel | Edición impresa; consulta en biblioteca |
| Skinner, M. L. (2006). *Toward a Quarter-Tone Syntax* [tesis doctoral, SUNY Buffalo] | [Sitio de la tesis](https://www.tierceron.com/diss/haba/haba.pdf) |
| Jin, Y. (2015). *A Study of Quarter-Tone Music for Solo Violin by Alois Hába* [tesis doctoral, University of Cincinnati] | [OhioLINK](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=ucin1427984021&disposition=inline) |
| Chorościan, E. (2018). *Alois Hába's microtonal systems and their practical use in selected string quartets* | [DOI](https://doi.org/10.4467/23537094KMMUJ.18.033.9734) |
| Spurný, L. (2021). *Six observations on the performance of Hába's microtonal music* | [ResearchGate](https://www.researchgate.net/publication/370521735_Six_Observations_on_the_Performation_of_Habas_Microtonal_Music) |

### 1.4. Corpus

| Corpus | Licencia | Fuente |
|---|---|---|
| Kostka-Payne (Temperley, 2009) | No declara licencia | [davidtemperley.com](https://davidtemperley.com/kp-stats/) |
| Radif Corpus (Kanani et al., 2025) | CC BY 4.0 | [DOI](https://doi.org/10.5281/zenodo.17706333) |
| Hindustani Classical Music Transcription Dataset (Singh et al., 2022) | CC BY 4.0 | [DOI](https://doi.org/10.5281/zenodo.7424861) |

## 2. Material incluido, con atribución

| Corpus | Licencia | Ubicación | Fuente |
|---|---|---|---|
| Rolling Stone 200, v2.1 (de Clercq y Temperley, 2011; Temperley y de Clercq, 2013) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | `corpus/raw/rock_corpus_v2-1/`, sin modificaciones | [rockcorpus.midside.com](https://rockcorpus.midside.com) |
| iRealPro Corpus of Jazz Standards, v1.0 (Shanahan y Broze, 2019) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | `corpus/raw/irealb-v1.0/`, sin modificaciones | [DOI](https://doi.org/10.5281/zenodo.3546040) |

Los archivos `corpus/estilos_por_pieza.json` y `corpus/bloques/*.json` contienen únicamente estadísticas derivadas de los
corpus anteriores, y los archivos `corpus/albumes_*.csv`, los datos armónicos de las infografías de
[Hooktheory](https://www.hooktheory.com/infographics).

## 3. Reproducción de la evaluación

La transcripción y el análisis de una canción no requieren ningún archivo de la sección 1.2. La evaluación del acierto sí
los requiere: sin ellos, los programas omiten esa medida y las pruebas correspondientes se marcan como omitidas. Las
referencias corregidas pueden solicitarse al autor con fines de verificación académica, sujetas a los derechos de las
transcripciones originales.
