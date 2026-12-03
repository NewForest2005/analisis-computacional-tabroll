"""Estilo común de las figuras comparativas: colores, composición sin solapes y revisión automática.

Uso dentro de un script de scripts/comparacion/:
    from estilo_figuras import figura, guardar
    fig, cuerpo = figura(12, 6, "Título", subtitulo="Qué muestra", nota="Cómo leerla")
    ax = cuerpo.subplots()
    ...
    guardar(fig, "outputs/ejemplo.png")        # avisa si algún texto se monta o se sale

Al importarse, el módulo activa activar_letra_ejes(): toda figura agranda la letra de sus ejes al guardarse.

La figura tiene tres franjas: encabezado (título y subtítulo), cuerpo (los gráficos) y pie (nota). El alto del
encabezado y del pie se calcula en pulgadas a partir del texto, así que no crece con el alto de la figura. Los textos
largos se parten solos según el ancho. El cuerpo usa el modo «constrained» de matplotlib, que mide etiquetas, títulos,
barras de color y leyendas («outside …») antes de ubicarlos.


"""
from __future__ import annotations

import os
import textwrap

TINTA, GRIS, MUTED, FONDO, REJILLA = "#0b0b0b", "#52514e", "#8a8984", "#fcfcfb", "#e4e3de"
PALETA_ARTISTA = {"Angine de Poitrine": "#2a78d6", "Primus": "#eb6834", "King Gizzard": "#1baf7a",
                  "Frank Zappa": "#eda100", "King Crimson": "#8b5fbf", "Gentle Giant": "#d1495b"}
# Símbolo y color de cada artista en gráficos de dispersión, donde el fondo ya usa los colores de los corpus
# (azul, rojo, verde y ocre): (marcador, color, tamaño en la leyenda).
SIMBOLO_ARTISTA = {"Angine de Poitrine": ("*", TINTA, 11), "Primus": ("D", "#6250d6", 7),
                   "King Gizzard": ("^", "#d81b60", 8), "Frank Zappa": ("s", "#00acc1", 7),
                   "King Crimson": ("P", "#546e7a", 8), "Gentle Giant": ("X", "#f9a825", 8)}
_ZAPPA = ("g_spot_tornado", "inca_roads", "peaches_en_regalia", "the_black_page", "zomby_woof")


def artista(corrida: str) -> str:
    """Artista de una corrida por el nombre de su carpeta; lo que no es de un repertorio de referencia es la banda."""
    low = corrida.lower()
    for clave, nombre in (("primus", "Primus"), ("king_gizzard", "King Gizzard"), ("king_crimson", "King Crimson"),
                          ("gentle_giant", "Gentle Giant")):
        if clave in low:
            return nombre
    return "Frank Zappa" if any(k in low for k in _ZAPPA) else "Angine de Poitrine"

TITULO_PT, TEXTO_PT = 16, 9.5
_MARGEN_IN = 0.22          # aire arriba del título y debajo de la nota
_INTERLINEA = 1.35
_ANCHO_LETRA = 0.56        # ancho medio de una letra de DejaVu Sans, en «em»


ESCALA_EJES = 1.25         # letra de marcas, rótulos de ejes y barras de color, respecto de la que pide cada gráfica
# Letra de toda la figura (marcas, rótulos, títulos, leyendas y textos sobre los datos). Las figuras del escrito se
# ven a 16 cm de ancho, mucho menos que su tamaño en pulgadas: con ESCALA_LETRA=1.6 (variable de entorno) toda la
# letra crece 1.6 veces y el reparto «constrained» le hace sitio. Sin la variable, 1.
ESCALA_LETRA = float(os.environ.get("ESCALA_LETRA", "1") or 1)


def agrandar_ejes(fig, factor: float | None = None) -> None:
    """Agranda la letra de los ejes de todas las gráficas de `fig`: las marcas (números y rótulos de las divisiones) y
    los nombres de los ejes, también los de las barras de color. No toca títulos, leyendas ni textos sobre los datos.
    Se aplica una sola vez por figura, justo antes de guardarla (lo llama Figure.savefig, ver activar_letra_ejes)."""
    if getattr(fig, "_ejes_agrandados", False):
        return
    fig._ejes_agrandados = True
    titulos_visibles(fig)
    factor = ESCALA_EJES if factor is None else factor
    if ESCALA_LETRA != 1:
        _agrandar_textos(fig, ESCALA_LETRA)
        factor *= ESCALA_LETRA
    if factor == 1:
        return
    pendientes, ejes = [fig], []
    while pendientes:                                   # la figura y sus subfiguras, a cualquier profundidad
        f = pendientes.pop()
        ejes += [a for a in getattr(f, "_localaxes", []) if a not in ejes]
        pendientes += list(getattr(f, "subfigs", []))
    for a in fig.get_axes():
        if a not in ejes:
            ejes.append(a)
    for ax in ejes:
        for nombre, eje in (("x", ax.xaxis), ("y", ax.yaxis)):
            for cuales in ("major", "minor"):
                marcas = eje.get_ticklabels(which=cuales)
                if marcas:
                    ax.tick_params(axis=nombre, which=cuales, labelsize=marcas[0].get_fontsize() * factor)
            rotulo = eje.label
            if rotulo.get_text():
                rotulo.set_fontsize(rotulo.get_fontsize() * factor)


# Títulos de las canciones como se escriben en el texto. Los scripts arman los nombres desde la carpeta de cada corrida
# («Mata zyklek», «King gizzard doom city», «Tommy the cat 2013 mix») y los usan como claves; aquí solo se corrige lo
# que se dibuja, al guardar la figura (ver titulos_visibles).
_CANCIONES = {
    None: ["Mata Zyklek", "Fabienk", "Utzp", "Yor Zarad", "Angor", "Sarniezz"],
    "Primus": ["Tommy the Cat", "My Name Is Mud", "Jerry Was a Race Car Driver"],
    "King Gizzard": ["Flying Microtonal Banana", "Melting", "Nuclear Fusion", "Open Water", "Rattlesnake",
                     "Billabong Valley", "Anoxia", "Doom City", "Sleep Drifter"],
    "Frank Zappa": ["G-Spot Tornado", "Inca Roads", "Peaches en Regalia", "The Black Page 1", "The Black Page 2",
                    "Zomby Woof"],
    "King Crimson": ["Discipline", "Fracture", "Frame by Frame", "Larks' Tongues in Aspic", "Level Five", "Red"],
    "Gentle Giant": ["The Advent of Panurge", "Experience", "Free Hand", "Just the Same", "Playing the Game",
                     "The Runaway"],
}
_VARIANTES = {"G-Spot Tornado": r"g[ -]spot tornado", "Larks' Tongues in Aspic": r"larks'? tongues in aspic(?: part)?",
              "The Advent of Panurge": r"(?:the )?advent of panurge(?: official)?"}
_SUFIJO = r"(?: \d{4} (?:mix|remaster(?:ed)?))?"


def _reglas_titulos():
    import re
    reglas = []
    for banda, canciones in _CANCIONES.items():
        for c in canciones:
            cuerpo = _VARIANTES.get(c, re.escape(c.lower()).replace(r"\ ", " "))
            if banda:
                # con el prefijo de la banda («King gizzard doom city» → «King Gizzard: Doom City»)
                reglas.append((re.compile(rf"(?i)\b{re.escape(banda.split()[-1] if banda == 'Frank Zappa' else banda.lower())} {cuerpo}{_SUFIJO}\b"),
                               f"{banda}: {c}"))
            if " " in c or banda is None or c != c.capitalize():
                reglas.append((re.compile(rf"(?i)\b{cuerpo}{_SUFIJO}\b"), c))
            else:                                       # una sola palabra («Red»): solo con mayúscula inicial
                reglas.append((re.compile(rf"\b{re.escape(c)}{_SUFIJO}\b"), c))
    return reglas


_REGLAS = None


def titulo_cancion(texto: str) -> str:
    """Corrige mayúsculas y sufijos de los nombres de canciones dentro de `texto`."""
    global _REGLAS
    if _REGLAS is None:
        _REGLAS = _reglas_titulos()
    for patron, bueno in _REGLAS:
        texto = patron.sub(bueno, texto)
    return texto


def titulos_visibles(fig) -> None:
    """Aplica titulo_cancion a todos los textos de la figura, también a las marcas de los ejes con nombres fijos."""
    from matplotlib.text import Text
    from matplotlib.ticker import FixedFormatter, FuncFormatter
    for t in fig.findobj(Text):
        s = t.get_text()
        if s and any(ch.isalpha() for ch in s):
            nuevo = titulo_cancion(s)
            if nuevo != s:
                t.set_text(nuevo)
    for ax in fig.get_axes():
        for eje in (ax.xaxis, ax.yaxis):
            f = eje.get_major_formatter()
            if isinstance(f, FixedFormatter):
                f.seq = [titulo_cancion(str(s)) for s in f.seq]
            elif (isinstance(f, FuncFormatter) or type(f).__name__ == "StrCategoryFormatter") and not getattr(f, "_titulos", False):
                # nombres fijos (set_yticks con etiquetas da un FuncFormatter) o categorías de texto
                nuevo = FuncFormatter(lambda x, pos=None, o=f: titulo_cancion(str(o(x, pos))))
                nuevo._titulos = True
                eje.set_major_formatter(nuevo)


def _agrandar_textos(fig, escala: float) -> None:
    """Multiplica por `escala` la letra de todos los textos de la figura que no son marcas ni rótulos de ejes (esos
    los agranda agrandar_ejes) ni textos ya escalados al crearse (encabezado y pie de figura())."""
    from matplotlib.text import Text

    de_ejes = set()
    for ax in fig.get_axes():
        for eje in (ax.xaxis, ax.yaxis):
            de_ejes.add(id(eje.label))
            for t in eje.get_major_ticks() + eje.get_minor_ticks():
                de_ejes.update({id(t.label1), id(t.label2)})
    for t in fig.findobj(Text):
        if id(t) in de_ejes or getattr(t, "_escalado", False):
            continue
        t.set_fontsize(t.get_fontsize() * escala)
        t._escalado = True


def _se_sale(fig) -> bool:
    """¿Algún texto de la figura queda fuera del lienzo? (pasa al agrandar la letra en figuras con márgenes fijos)."""
    try:
        caja = fig.get_tightbbox(fig.canvas.get_renderer())
    except Exception:                                    # noqa: BLE001
        return False
    ancho, alto = fig.get_size_inches()
    return caja.x0 < -0.01 or caja.y0 < -0.01 or caja.x1 > ancho + 0.01 or caja.y1 > alto + 0.01


def activar_letra_ejes() -> None:
    """Hace que toda figura de matplotlib agrande la letra de sus ejes (agrandar_ejes) al guardarse, y que
    tight_layout la agrande antes de repartir el espacio. Si al agrandar algún texto se sale del lienzo (figuras con
    márgenes fijos), la imagen se guarda con el borde ajustado al contenido (bbox_inches="tight")."""
    from matplotlib.figure import Figure
    if getattr(Figure, "_letra_ejes_activa", False):
        return
    guardar_original = Figure.savefig

    def savefig(self, *args, **kwargs):
        agrandar_ejes(self)
        if "bbox_inches" not in kwargs and _se_sale(self):
            kwargs.update(bbox_inches="tight", pad_inches=0.12)
        return guardar_original(self, *args, **kwargs)

    repartir_original = Figure.tight_layout

    def tight_layout(self, *args, **kwargs):
        agrandar_ejes(self)
        return repartir_original(self, *args, **kwargs)

    Figure.savefig = savefig
    Figure.tight_layout = tight_layout
    Figure._letra_ejes_activa = True


def preparar() -> None:
    """Backend sin ventana y la tipografía de todas las figuras."""
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["font.family"] = "DejaVu Sans"


def partir(texto: str, ancho_in: float, puntos: float) -> str:
    """Parte cada párrafo de `texto` para que quepa en `ancho_in` pulgadas a `puntos` de tamaño."""
    if not texto:
        return ""
    letras = max(20, int(ancho_in * 72 / (puntos * _ANCHO_LETRA)))
    return "\n".join(textwrap.fill(p, letras) if p.strip() else "" for p in texto.split("\n"))


def _alto(texto: str, puntos: float) -> float:
    return 0.0 if not texto else (texto.count("\n") + 1) * puntos * _INTERLINEA / 72


def figura(ancho: float, alto_cuerpo: float, titulo: str, subtitulo: str = "", nota: str = "",
           titulo_pt: float = TITULO_PT, texto_pt: float = TEXTO_PT):
    """Figura de `ancho` pulgadas con encabezado y pie de alto fijo; devuelve (figura, subfigura del cuerpo)."""
    import matplotlib.pyplot as plt

    titulo_pt, texto_pt = titulo_pt * ESCALA_LETRA, texto_pt * ESCALA_LETRA
    util = ancho - 2 * _MARGEN_IN
    titulo = partir(titulo, util, titulo_pt)
    subtitulo = partir(subtitulo, util, texto_pt)
    nota = partir(nota, util, texto_pt)
    h_cab = _MARGEN_IN + _alto(titulo, titulo_pt) + (0.12 + _alto(subtitulo, texto_pt) if subtitulo else 0) + 0.18
    h_pie = (0.15 + _alto(nota, texto_pt) + _MARGEN_IN) if nota else _MARGEN_IN
    fig = plt.figure(figsize=(ancho, h_cab + alto_cuerpo + h_pie), facecolor=FONDO, layout="constrained")
    fig.get_layout_engine().set(w_pad=0.08, h_pad=0.06, hspace=0.0, wspace=0.0)
    cab, cuerpo, pie = fig.subfigures(3, 1, height_ratios=[h_cab, alto_cuerpo, h_pie])
    for s in (cab, cuerpo, pie):
        s.set_facecolor(FONDO)
    y = 1 - _MARGEN_IN / h_cab
    textos = [cab.text(0.5, y, titulo, ha="center", va="top", fontsize=titulo_pt, fontweight="bold", color=TINTA,
                       linespacing=1.15)]
    if subtitulo:
        y -= (_alto(titulo, titulo_pt) + 0.12) / h_cab
        textos.append(cab.text(0.5, y, subtitulo, ha="center", va="top", fontsize=texto_pt, color=GRIS, linespacing=1.25))
    if nota:
        textos.append(pie.text(_MARGEN_IN / ancho, 1 - 0.15 / h_pie, nota, ha="left", va="top", fontsize=texto_pt,
                               color=GRIS, linespacing=1.25))
    for t in textos:
        t._escalado = True                               # ya con ESCALA_LETRA
    return fig, cuerpo


def estilo_ejes(ax, grid_x: bool = False, grid_y: bool = False) -> None:
    ax.set_facecolor(FONDO)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(REJILLA)
    ax.tick_params(colors=GRIS, labelsize=8.5, length=0)
    if grid_x:
        ax.grid(axis="x", color=REJILLA, lw=0.8)
    if grid_y:
        ax.grid(axis="y", color=REJILLA, lw=0.8)
    ax.set_axisbelow(True)


def sin_repetidas(handles: list) -> list:
    """Quita entradas de leyenda con la misma etiqueta (sin distinguir mayúsculas)."""
    vistas, salida = set(), []
    for h in handles:
        clave = h.get_label().strip().lower()
        if clave not in vistas:
            vistas.add(clave)
            salida.append(h)
    return salida


# ---------------------------------------------------------------- revisión automática

def _textos_dibujados(fig):
    """Textos visibles que matplotlib dibuja de verdad (las marcas fuera del eje no cuentan)."""
    from matplotlib.text import Text

    de_marcas, dibujadas = set(), []
    for ax in fig.get_axes():
        for eje in (ax.xaxis, ax.yaxis):
            for t in eje.get_major_ticks() + eje.get_minor_ticks():
                de_marcas.update({id(t.label1), id(t.label2)})
            if not ax.axison:                  # ejes ocultos (axis("off")): sus marcas no se dibujan
                continue
            for t in eje._update_ticks():
                dibujadas += [lab for lab in (t.label1, t.label2) if lab.get_visible()]
    otros = [t for t in fig.findobj(Text) if id(t) not in de_marcas]
    return [t for t in otros + dibujadas if t.get_visible() and t.get_text().strip() and (t.get_alpha() is None or t.get_alpha() > 0)]


def _dentro_de_leyenda(fig) -> set[int]:
    return {id(t) for leg in fig.findobj(lambda a: a.__class__.__name__ == "Legend") for t in leg.findobj()}


def revisar(fig, tolerancia: float = 1.0) -> list[str]:
    """Problemas de distribución: textos que se montan, que se salen de la figura o leyendas sobre un gráfico."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    borde = fig.bbox
    textos = _textos_dibujados(fig)
    en_leyenda = _dentro_de_leyenda(fig)
    cajas = [(t, t.get_window_extent(r)) for t in textos]
    corto = lambda t: repr(t.get_text().replace("\n", " ")[:40])
    problemas = []
    for t, b in cajas:
        if b.x0 < borde.x0 - tolerancia or b.y0 < borde.y0 - tolerancia or b.x1 > borde.x1 + tolerancia or b.y1 > borde.y1 + tolerancia:
            problemas.append(f"se sale de la figura: {corto(t)}")
    for i, (t1, b1) in enumerate(cajas):
        for t2, b2 in cajas[i + 1:]:
            if (min(b1.x1, b2.x1) - max(b1.x0, b2.x0) > tolerancia and min(b1.y1, b2.y1) - max(b1.y0, b2.y0) > tolerancia):
                problemas.append(f"textos montados: {corto(t1)} y {corto(t2)}")
    graficos = [ax for ax in fig.get_axes() if ax.get_label() != "<colorbar>" and ax.axison]
    for leg in fig.findobj(lambda a: a.__class__.__name__ == "Legend"):
        bl = leg.get_window_extent(r)
        for ax in graficos:
            ba = ax.get_window_extent(r)
            if min(bl.x1, ba.x1) - max(bl.x0, ba.x0) > tolerancia and min(bl.y1, ba.y1) - max(bl.y0, ba.y0) > tolerancia:
                problemas.append(f"leyenda sobre un gráfico: {ax.get_title() or ax.get_ylabel() or 'eje'!r}")
    for t, b in cajas:                     # textos sueltos de la figura (subtítulos, notas) sobre un gráfico
        if t.axes is not None or id(t) in en_leyenda:
            continue
        for ax in graficos:
            ba = ax.get_window_extent(r)
            if min(b.x1, ba.x1) - max(b.x0, ba.x0) > tolerancia and min(b.y1, ba.y1) - max(b.y0, ba.y0) > tolerancia:
                problemas.append(f"texto sobre un gráfico: {corto(t)}")
    problemas += huecos(fig, r, [b for _, b in cajas])
    return problemas


def huecos(fig, r, cajas_texto, maximo_in: float = 0.6) -> list[str]:
    """Franjas horizontales vacías de más de `maximo_in` pulgadas entre los elementos de la figura."""
    cajas = list(cajas_texto) + [ax.get_window_extent(r) for ax in fig.get_axes() if ax.axison]
    cajas += [leg.get_window_extent(r) for leg in fig.findobj(lambda a: a.__class__.__name__ == "Legend")]
    tramos = sorted((b.y0, b.y1) for b in cajas if b.height > 0)
    if not tramos:
        return []
    salida, alto = [], fig.bbox.height
    tope = tramos[0][1]
    for y0, y1 in tramos[1:]:
        if y0 > tope and (y0 - tope) / fig.dpi > maximo_in:
            salida.append(f"franja vacía de {(y0 - tope) / fig.dpi:.1f} in a {100 * (alto - y0) / alto:.0f} % desde arriba")
        tope = max(tope, y1)
    return salida


def guardar(fig, ruta: str, dpi: int = 200) -> list[str]:
    """Revisa la distribución, guarda la imagen y cierra la figura; devuelve los problemas encontrados."""
    import matplotlib.pyplot as plt

    agrandar_ejes(fig)                                  # antes de revisar, para medir con la letra final
    problemas = revisar(fig)
    fig.savefig(ruta, dpi=dpi, facecolor=FONDO)
    plt.close(fig)
    print(f"→ {ruta}")
    for p in problemas:
        print(f"   aviso de distribución: {p}")
    return problemas


activar_letra_ejes()
