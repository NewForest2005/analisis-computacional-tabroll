"""Letra más grande en los ejes de las figuras del cuaderno (no en títulos ni leyendas).

Uso:
    python scripts/cuaderno/letra_ejes.py
    make extract
    make test

Tres cambios, iguales en espíritu a scripts/comparacion/estilo_figuras.agrandar_ejes:
- La celda de ayudas de color (`mix`, `lighten`, `palette`) define `agrandar_ejes` y hace que toda figura la aplique al
  guardarse: las marcas y los nombres de los ejes, también los de las barras de color, quedan 1.25 veces más grandes.
- `plot_cycle_map`: los nombres de las voces y de las capas, que hacen de eje vertical, pasan de 10 a 12.5 puntos.
- `draw_harmony_circle`: los nombres de los 24 grados alrededor del círculo pasan de 10 y 8 a 12.5 y 10 puntos, y un
  argumento `clave=True` permite dibujarlo sin la clave de colores (el escrito la pone en la leyenda).
El tabroll no cambia: la letra de sus filas ya ocupa el alto de la fila (0.68 del alto) y más grande se montaría.
Se puede correr más de una vez: lo que ya está aplicado no se toca.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "notebooks" / "Tabroll_Angine_de_Poitrine.ipynb"

AYUDA = '''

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
'''
DOC_AYUDA = (" Además, `agrandar_ejes` agranda 1.25 veces la letra de las marcas y de los nombres de los ejes, y toda "
             "figura la aplica al guardarse.")

EDITS = {
    "def plot_cycle_map(": (
        ("ax.text(-0.01 * duration, row, voice, color='white', ha='right', va='center', fontsize=10)",
         "ax.text(-0.01 * duration, row, voice, color='white', ha='right', va='center', fontsize=12.5)"),
        ("ax.text(-0.01 * duration, row, 'Capas', color='white', ha='right', va='center', fontsize=10)",
         "ax.text(-0.01 * duration, row, 'Capas', color='white', ha='right', va='center', fontsize=12.5)"),
    ),
    "def draw_harmony_circle(": (
        ("fontsize=10 if k % 2 == 0 else 8, color=INK if k % 2 == 0 else MUTED)",
         "fontsize=12.5 if k % 2 == 0 else 10, color=INK if k % 2 == 0 else MUTED)"),
        ("def draw_harmony_circle(circle, path, title=None):",
         "def draw_harmony_circle(circle, path, title=None, clave=True):"),
        ("    ax.legend(handles=[Patch(color=ROOT, label='Fundamentales'), Patch(color=BASS, label='Bajo'),\n"
         "                       Line2D([], [], color=TRANS, lw=2, label='Cambios de fundamental')],\n"
         "              loc='upper right', bbox_to_anchor=(1.02, 1.0), frameon=False, fontsize=8.5, labelcolor=INK)\n",
         "    if clave:\n"
         "        ax.legend(handles=[Patch(color=ROOT, label='Fundamentales'), Patch(color=BASS, label='Bajo'),\n"
         "                           Line2D([], [], color=TRANS, lw=2, label='Cambios de fundamental')],\n"
         "                  loc='upper right', bbox_to_anchor=(1.02, 1.0), frameon=False, fontsize=8.5, labelcolor=INK)\n"),
    ),
}


def main() -> int:
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    cells = nb["cells"]
    src = lambda c: "".join(c["source"])
    put = lambda c, text: c.__setitem__("source", text.splitlines(keepends=True))
    code = lambda pred: [i for i, c in enumerate(cells) if c["cell_type"] == "code" and pred(src(c))]
    done = []

    ayuda = code(lambda s: 'plt.rcParams["mathtext.fontset"] = "dejavuserif"' in s and "def mix(" in s)
    if len(ayuda) != 1:
        print("No encontré la celda de ayudas de color; no cambié nada.")
        return 1
    i = ayuda[0]
    if "def agrandar_ejes(" not in src(cells[i]):
        put(cells[i], src(cells[i]).rstrip("\n") + AYUDA)
        md = cells[i - 1]
        if md["cell_type"] == "markdown" and DOC_AYUDA.strip() not in src(md):
            put(md, src(md).rstrip("\n") + DOC_AYUDA)
        done.append("agrandar_ejes al guardar")

    for inicio, cambios in EDITS.items():
        idx = code(lambda s, inicio=inicio: inicio in s)
        if len(idx) != 1:
            print(f"No encontré una sola celda con «{inicio}»; no cambié nada.")
            return 1
        s = src(cells[idx[0]])
        for viejo, nuevo in cambios:
            if nuevo in s:
                continue
            if viejo not in s:
                print(f"La celda «{inicio}» no tiene el texto que esperaba; no la cambié.")
                return 1
            s = s.replace(viejo, nuevo)
        if s != src(cells[idx[0]]):
            put(cells[idx[0]], s)
            done.append(inicio.strip("( "))

    if not done:
        print("El cuaderno ya tenía la letra de los ejes agrandada.")
        return 0
    NOTEBOOK.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("Aplicado: " + "; ".join(done) + ".\nAhora corre: make extract && make test")
    return 0


if __name__ == "__main__":
    sys.exit(main())
