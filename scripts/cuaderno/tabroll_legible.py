"""Tabroll más legible: filas más altas y letra más grande en las marcas y los textos.

Uso:
    python scripts/cuaderno/tabroll_legible.py
    make extract
    make test

- Filas de 24-EDO de 15 píxeles en vez de 11 (ROW_H con FINE_ROWS). La letra de los nombres de las notas y de los
  grados es 0.68 del alto de la fila, así que pasa de 7.5 a 10.2 puntos sin montarse.
- `render`: la cabecera «N beats» pasa de 13 a 16 puntos y a decir «N pulsos»; los rótulos de octava (E3, E4…), de 10.5 a 13; el nombre del
  acorde bajo la franja, de 6.5–15 a 8–18 puntos, y la función bajo el cifrado, de 5.5–8 a 7–11 (los dos siguen
  limitados por el ancho del compás).
Cambia la geometría de las páginas: scripts/presentacion_imagenes.py la mide en cada imagen (líneas de octava).
Se puede correr más de una vez: lo que ya está aplicado no se toca.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "notebooks" / "Tabroll_Angine_de_Poitrine.ipynb"

EDITS = {
    "ROW_H = 11 if FINE_ROWS else 18": (
        ("ROW_H = 11 if FINE_ROWS else 18", "ROW_H = 15 if FINE_ROWS else 18"),
    ),
    "def render(song: Song": (
        ('ax.text(xa + 16, 52, f"{m.beats:g} beats", color="white", fontsize=13, fontweight="bold", va="center", zorder=7)',
         'ax.text(xa + 16, 52, f"{m.beats:g} pulsos", color="white", fontsize=16, fontweight="bold", va="center", zorder=7)'),
        ('color="#a7a7ab", fontsize=10.5, fontweight="bold", va="center", zorder=1.5)',
         'color="#a7a7ab", fontsize=13, fontweight="bold", va="center", zorder=1.5)'),
        ("nfs = max(6.5, min(15.0, 1.0 * w / max(_plain_len(name), 1)))",
         "nfs = max(8.0, min(18.0, 1.15 * w / max(_plain_len(name), 1)))"),
        ("fontsize=max(5.5, min(8.0, 1.6 * w / max(len(ch.annot), 1))), fontweight=\"bold\", ha=\"center\",",
         "fontsize=max(7.0, min(11.0, 2.0 * w / max(len(ch.annot), 1))), fontweight=\"bold\", ha=\"center\","),
    ),
}


def main() -> int:
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    cells = nb["cells"]
    src = lambda c: "".join(c["source"])
    put = lambda c, text: c.__setitem__("source", text.splitlines(keepends=True))
    done = []
    for clave, cambios in EDITS.items():
        idx = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and clave in src(c)]
        if not idx:
            idx = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and cambios[0][1] in src(c)]
        if len(idx) != 1:
            print(f"No encontré una sola celda con «{clave}»; no cambié nada.")
            return 1
        s = src(cells[idx[0]])
        for viejo, nuevo in cambios:
            if nuevo in s:
                continue
            if viejo not in s:
                print(f"La celda de «{clave}» no tiene el texto que esperaba; no la cambié.")
                return 1
            s = s.replace(viejo, nuevo)
        if s != src(cells[idx[0]]):
            put(cells[idx[0]], s)
            done.append(clave[:30])
    if not done:
        print("El tabroll ya tenía las filas y la letra agrandadas.")
        return 0
    NOTEBOOK.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("Aplicado: " + "; ".join(done) + ".\nAhora corre: make extract && make test")
    return 0


if __name__ == "__main__":
    sys.exit(main())
