"""Radar de estilos de una canción, en dos gráficas dentro de una imagen: la estructura armónica y la estructura melódica.
Cada punta es un estilo o un rasgo, y la distancia al centro es el parecido (0-100).

Uso:
    python scripts/comparacion/radar_de_estilos.py outputs/<corrida> [--titulo "Sarniezz"]

Usa las medidas de scripts/comparacion/pruebas_de_estilo.py. Escribe radar_de_estilos.png y radar_de_estilos.json en la carpeta de la
corrida. Es una primera gráfica de referencia: cada punta usa una fórmula sencilla y distinta, así que las puntas no están
en la misma escala. Más adelante se cambia por una matriz de verosimilitud contra corpus.

ARMONÍA (fundamentales de los compases confiables):
- Rock, Práctica común, Jazz, Pop: con --verosimilitud, el doble del percentil de verosimilitud de la canción en el corpus del
  estilo (scripts/comparacion/verosimilitud_estilos.py; percentil 50 = pieza típica → 100). Sin él: 100 × (1 − distancia de
  Jensen-Shannon entre las fundamentales de la canción y las cifras publicadas del estilo).
- Pentatónica: % del tiempo en fundamentales de la pentatónica sobre el centro.
- Minimalismo (ciclos): % del tiempo dentro de ciclos repetidos de la voz grave.
- Microtonal (24-EDO): el doble del % del tiempo con la fundamental en cuarto de tono (50 % → 100).
- Jazz: cuota de cuarta ascendente entre los cambios, reescalada entre el rock (24,8 % → 0) y los estándares de jazz
  (55,8 % → 100); vale la mitad si a la tónica no se llega desde el quinto grado. Con menos de 8 cambios, 0.

MELODÍA (la voz aguda):
- Modal: % del tiempo en notas del modo de la canción (con sus grados en cuarto de tono, si los tiene).
- Pentatónica: % del tiempo en notas de la pentatónica sobre el centro.
- Minimalismo (ciclos): % del tiempo dentro de ciclos repetidos de la voz aguda.
- Microtonal (24-EDO): con --microtonal, la media de dos partes: cuánto (% del tiempo en cuartos de tono entre el piso de
  ruido, 11 % → 0, y 25 % → 1) y qué tan concentrados están en dos grados fijos (30 % → 0, 80 % → 1). Sin él, solo el %
  reescalado entre 11 % → 0 y 50 % → 100.
- Pasos de ¼ de tono (cromatismo) y de ¾ de tono (segunda neutra, la firma del maqam): % de los pasos entre notas seguidas.
- Dodecafonismo: entropía de las 12 clases, reescalada entre una escala de 7 notas usada por igual (2,81 bits → 0) y las 12
  por igual (3,58 bits → 100).
- Tonos enteros: % dentro de una escala de tonos enteros, reescalado (50 % es el azar → 0).
"""
from __future__ import annotations

import estilo_figuras  # noqa: F401  (al guardar, agranda la letra de los ejes: estilo_figuras.agrandar_ejes)
import argparse
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_de_estilo as PE  # noqa: E402


def recorta(x: float) -> float:
    return round(max(0.0, min(100.0, x)), 1)


def parecidos(r: dict, ver: dict | None = None, mic: dict | None = None) -> tuple[dict, dict]:
    """(armonía, melodía): el parecido de 0 a 100 de cada punta. Con `ver` (una fila de verosimilitud_estilos.json) las
    puntas de rock, práctica común, jazz y pop pasan a ser la verosimilitud contra su corpus; con `mic` (una fila de
    microtonal.json), la punta microtonal de la melodía usa la cantidad y la concentración de los cuartos de tono."""
    armonia = {"Rock": recorta(100 * (1 - r["distancia_rock"])),
               "Pentatónica": recorta(max(r["pentatonica_menor"], r["pentatonica_mayor"])),
               "Minimalismo\n(ciclos)": recorta(r["tiempo_en_ciclos"]),
               "Microtonal\n(24-EDO)": recorta(2 * r["fundamentales_cuarto_de_tono"]),
               "Jazz": recorta(100 * (r["cuarta_ascendente"] - 24.8) / (55.8 - 24.8) * (0.5 + 0.5 * min(1.0, r["antes_de_la_tonica"].get("V", 0.0) / 30)))
               if r["cambios"] >= 8 else 0.0,
               "Práctica común": recorta(100 * (1 - r["distancia_practica_comun"]))}
    if "distancia_pop" in r:
        armonia["Pop"] = recorta(100 * (1 - r["distancia_pop"]))
    melodia = {"Modal\n(el modo de la canción)": recorta(r["melodia_en_el_modo"]),
               "Pentatónica": recorta(r["melodia_pentatonica"]),
               "Minimalismo\n(ciclos)": recorta(r["melodia_en_ciclos"]),
               "Microtonal\n(24-EDO)": recorta(100 * (r["cuartos_de_tono_melodia"] - 11) / (50 - 11)),
               "Pasos de ¼ de tono\n(cromatismo)": recorta(r["paso_de_cuarto_de_tono"]),
               "Pasos de ¾ de tono\n(maqam)": recorta(r["paso_de_tres_cuartos"]),
               "Dodecafonismo": recorta(100 * (r["entropia_melodia_bits"] - math.log2(7)) / (math.log2(12) - math.log2(7))),
               "Tonos enteros": recorta(100 * (r["tonos_enteros"] - 50) / 50)}
    if ver:
        for punta, e in (("Rock", "rock"), ("Práctica común", "clasica"), ("Jazz", "jazz"), ("Pop", "pop")):
            if f"percentil_{e}" in ver:
                armonia[punta] = recorta(2 * ver[f"percentil_{e}"])   # percentil 50 = pieza típica del estilo → 100
    if mic and mic.get("notas"):
        cantidad = max(0.0, min(1.0, (mic["cuartos_de_tono"] - 11) / (25 - 11)))
        concentracion = max(0.0, min(1.0, (mic["concentracion_dos_grados"] - 30) / (80 - 30)))
        melodia["Microtonal\n(24-EDO)"] = recorta(50 * (cantidad + concentracion))
    return armonia, melodia


def panel(ax, p: dict, titulo: str, color: str) -> None:
    import numpy as np

    tinta, gris, rejilla, fondo = "#0b0b0b", "#52514e", "#d9d8d2", "#fcfcfb"
    nombres, vals = list(p), list(p.values())
    ang = np.linspace(0, 2 * np.pi, len(vals), endpoint=False)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_facecolor(fondo)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100], ["25", "50", "75", "100"], fontsize=7.5, color=gris)
    ax.set_rlabel_position(180 / len(vals))
    ax.set_xticks(ang, [""] * len(vals))
    ax.grid(color=rejilla, lw=0.9)
    ax.spines["polar"].set_color(rejilla)
    cierre = np.append(ang, ang[0])
    ax.fill(cierre, vals + vals[:1], color=color, alpha=0.22)
    ax.plot(cierre, vals + vals[:1], color=color, lw=2)
    ax.scatter(ang, vals, s=42, color=color, zorder=3, edgecolors=fondo, linewidths=1.5)
    for a, n, v in zip(ang, nombres, vals):
        ha = "center" if abs(math.sin(a)) < 0.2 else "left" if math.sin(a) > 0 else "right"
        va = "bottom" if math.cos(a) > 0.5 else "top" if math.cos(a) < -0.5 else "center"
        ax.text(a, 108, n, ha=ha, va=va, fontsize=10, color=tinta, fontweight="bold", linespacing=1.1)
        ax.text(a, v + 10 if v < 80 else v - 13, f"{v:g}", ha="center", va="center", fontsize=9.5, color=color, fontweight="bold",
                bbox=dict(fc=fondo, ec="none", pad=1.2))
    ax.set_title(titulo, fontsize=13, fontweight="bold", color=tinta, pad=58)


def dibujar(armonia: dict, melodia: dict, salida: Path, titulo: str, sub: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tinta, gris, fondo = "#0b0b0b", "#52514e", "#fcfcfb"
    fig = plt.figure(figsize=(17, 9.2), facecolor=fondo)
    panel(fig.add_axes([0.11, 0.14, 0.31, 0.57], polar=True), armonia, "Estructura armónica", "#2a78d6")
    panel(fig.add_axes([0.60, 0.14, 0.31, 0.57], polar=True), melodia, "Estructura melódica", "#eb6834")
    fig.text(0.04, 0.95, f"{titulo}: parecido estilístico de la armonía y la melodía", fontsize=17, fontweight="bold", color=tinta)
    fig.text(0.04, 0.915, sub, fontsize=10.5, color=gris)
    fig.text(0.04, 0.025, "Escala radial: 0–100 (más lejos = mayor parecido). Cada punta es un estilo o rasgo; las fórmulas no son comparables entre puntas. "
             "Panel azul = armonía; panel naranja = melodía.", fontsize=8, color=gris)
    fig.savefig(salida, dpi=200, facecolor=fondo)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("corridas", nargs="+", type=Path)
    ap.add_argument("--titulo")
    ap.add_argument("--verosimilitud", type=Path, help="verosimilitud.json de scripts/comparacion/verosimilitud_estilos.py")
    ap.add_argument("--microtonal", type=Path, help="microtonal.json de scripts/comparacion/microtonal.py")
    a = ap.parse_args()
    V = {f["corrida"]: f for f in json.loads(a.verosimilitud.read_text(encoding="utf-8"))["canciones"]} if a.verosimilitud else {}
    MI = {f["corrida"]: f for f in json.loads(a.microtonal.read_text(encoding="utf-8"))} if a.microtonal else {}
    for run in a.corridas:
        r = PE.medir(run)
        armonia, melodia = parecidos(r, V.get(run.name), MI.get(run.name))
        limpio = lambda d: {k.replace("\n", " "): v for k, v in d.items()}
        p = dict(armonia=limpio(armonia), melodia=limpio(melodia))
        titulo = a.titulo or PE.nombre(run.name)
        sub = f"Angine de Poitrine · centro {r['centro']} · modo {r['modo']} · ¿a qué estilos se parece?" if "primus" not in run.name.lower() \
            else f"centro {r['centro']} · modo {r['modo']} · ¿a qué estilos se parece?"
        (run / "radar_de_estilos.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
        dibujar(armonia, melodia, run / "radar_de_estilos.png", titulo, sub)
        print(run.name + ": " + json.dumps(p, ensure_ascii=False))


if __name__ == "__main__":
    main()
