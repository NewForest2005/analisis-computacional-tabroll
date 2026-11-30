"""**`mix`**, **`lighten`** y **`palette`**: Mezclan dos colores, aclaran un color y generan una paleta de `n` colores a partir de la de Hooktheory. Además, `agrandar_ejes` agranda 1.25 veces la letra de las marcas y de los nombres de los ejes, y toda figura la aplica al guardarse.
"""

plt.rcParams["mathtext.fontset"] = "dejavuserif"

BG = "#131215"
GOLD = "#e0a03a"

# Usamos la paleta de color de Hooktheory.com: grados 1, ..., 7
HT_COLORS = ["#9d6229", "#a69837", "#68ac38", "#468fb4", "#832fb6", "#992597", "#992e1f"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


# colores
def mix(c1: str, c2: str, t: float) -> str:
    a, b = to_rgb(c1), to_rgb(c2)
    return to_hex(tuple(x + (y - x) * t for x, y in zip(a, b)))


def lighten(c: str, t: float = 0.3) -> str:
    return mix(c, "#ffffff", t)


def palette(n: int) -> list[str]:
    out = []
    for i in range(n):
        p = i * 7 / n
        k = int(p)
        out.append(mix(HT_COLORS[k % 7], HT_COLORS[(k + 1) % 7], p - k))
    return out

# Letra de los ejes: marcas y nombres de los ejes 1.25 veces más grandes al guardar cualquier figura.
ESCALA_EJES = 1.25


def agrandar_ejes(fig, factor=ESCALA_EJES):
    if getattr(fig, "_ejes_agrandados", False):
        return
    fig._ejes_agrandados = True
    for ax in fig.get_axes():
        for nombre, eje in (("x", ax.xaxis), ("y", ax.yaxis)):
            for cuales in ("major", "minor"):
                marcas = eje.get_ticklabels(which=cuales)
                if marcas:
                    ax.tick_params(axis=nombre, which=cuales, labelsize=marcas[0].get_fontsize() * factor)
            if eje.label.get_text():
                eje.label.set_fontsize(eje.label.get_fontsize() * factor)


from matplotlib.figure import Figure as _Figure

if not getattr(_Figure, "_letra_ejes_activa", False):
    _guardar_figura = _Figure.savefig

    def _guardar_con_ejes(self, *args, **kwargs):
        agrandar_ejes(self)
        return _guardar_figura(self, *args, **kwargs)

    _Figure.savefig = _guardar_con_ejes
    _Figure._letra_ejes_activa = True
