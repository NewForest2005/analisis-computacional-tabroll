"""El riff de Fabienk del minuto 3: Hooktheory frente a la referencia corregida de oído y la herramienta.

Uso:
    python scripts/comparacion/hooktheory_fabienk.py outputs/<corrida de Fabienk> \
        --salida docs/escrito/figuras/limpias/hooktheory_riff_fabienk.png

La sección de TheoryTab (https://www.hooktheory.com/theorytab/view/angine-de-portrine/fabienk) está sincronizada con
el video «Fabienk (Live on KEXP)» y transcribe 14 tiempos del riff, en 12 notas. Sus notas se leyeron de la captura
presentacion/img/hooktheory_fabienk.png: una nota por casilla, 72 píxeles por tiempo desde el inicio del compás 1
(x = 193), fila por fila (E2 = MIDI 40). La captura llega hasta el tiempo 12.5 de los 14.

En la grabación oficial el riff empieza a sonar a las 2:51 (el bajo solo), sigue bajo la melodía «Sébastien» y desde
las 3:30 lo dobla la guitarra 2. Las vueltas se toman de la referencia: un Mi del bajo seguido de La+ un tiempo y medio
después. En cada vuelta, el tiempo de 14 pulsos se reparte por igual entre dos inicios seguidos.

Para cada nota de Hooktheory se busca, a ±¼ de tiempo, la nota de la referencia y la de la herramienta (voz aguda o
bajo) más cercana en clase de altura; la octava no cuenta, porque Hooktheory escribe el bajo una octava arriba.
Imprime la tabla por tramo y dibuja una vuelta de cada fuente.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tabroll.evaluation.melodia import Alignment, mapped, reference  # noqa: E402

# (tiempo, MIDI) de la sección de Hooktheory: línea grave y línea aguda.
HOOKTHEORY = [(0.0, 40), (1.0, 40), (2.5, 45), (3.0, 46), (3.5, 45), (4.0, 44), (8.0, 43), (9.0, 43), (12.0, 43),
              (0.5, 52), (1.5, 55), (2.0, 55), (4.5, 50), (5.0, 55), (5.5, 62), (6.0, 50), (6.5, 54), (7.0, 55),
              (7.5, 50), (8.5, 55), (10.0, 55), (10.5, 62), (10.75, 62), (11.0, 55), (11.5, 50)]
TRAMOS = {"2:51–3:10, bajo solo": (170.0, 184.0), "3:10–3:30, bajo bajo «Sébastien»": (184.0, 210.2),
          "3:30–4:03, guitarra 2 y bajo": (210.2, 243.0)}
NOMBRES = ["Do", "Do+", "Do♯", "Do♯+", "Re", "Re+", "Re♯", "Re♯+", "Mi", "Mi+", "Fa", "Fa+", "Fa♯", "Fa♯+", "Sol",
           "Sol+", "Sol♯", "Sol♯+", "La", "La+", "La♯", "La♯+", "Si", "Si+"]


def nombre(m: float) -> str:
    """Nombre de la clase en 24-EDO; el cuarto de tono, con subíndice 1/4 como en el tabroll (La$_{1/4}$)."""
    n = NOMBRES[int(round(2 * m)) % 24]
    return n[:-1] + "$_{1/4}$" if n.endswith("+") else n


def dist(a: float, b: float) -> float:
    """Distancia en semitonos entre clases de altura (sin octava)."""
    return abs((a - b + 6) % 12 - 6)


def cercana(notas, t, p, ventana):
    cand = [m for s, m in notas if abs(s - t) <= ventana]
    return min(cand, key=lambda m: dist(m, p)) if cand else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("corrida", type=Path)
    ap.add_argument("--salida", type=Path, default=Path("outputs/hooktheory_riff_fabienk.png"))
    a = ap.parse_args(argv)

    ref = reference("fabienk")
    al = Alignment("fabienk", ref)
    M = mapped(al, ref["guitars"] + ref["basses"], known_only=False)
    R = [(n["t"], n["p"]) for n in M]
    J = json.loads((a.corrida / "line_diagnostics.json").read_text(encoding="utf-8"))
    T = [(n["start_s"], n["midi"]) for v in ("raw_high", "raw_bass") for n in J[v]]

    inicios = []
    for n in M:
        if n["part"] in ref["basses"] and int(round(2 * n["p"])) % 24 == 8 and \
                any(int(round(2 * m["p"])) % 24 == 19 and 1.0 < m["t"] - n["t"] < 1.4 for m in M):
            if not inicios or n["t"] - inicios[-1] > 5:
                inicios.append(n["t"])

    filas = []
    for tramo, (t_a, t_b) in TRAMOS.items():
        vs = [i for i, s in enumerate(inicios) if t_a <= s < t_b]
        c = Counter()
        for i in vs:
            per = inicios[i + 1] - inicios[i] if i + 1 < len(inicios) else inicios[i] - inicios[i - 1]
            pulso = per / 14
            for b, p in HOOKTHEORY:
                t = inicios[i] + b * pulso
                r = cercana(R, t, p, 0.25 * pulso)
                if r is None:
                    c["sin referencia"] += 1
                    continue
                o = cercana(T, t, r, 0.25 * pulso)
                c["n"] += 1
                c["ht"] += dist(p, r) < 0.26
                c["ht_cuarto"] += abs(dist(p, r) - 0.5) < 0.26
                c["tool"] += o is not None and dist(o, r) < 0.26
                c["tool_cuarto"] += o is not None and abs(dist(o, r) - 0.5) < 0.26
                c["tool_nada"] += o is None
        filas.append((tramo, len(vs), c))
        n = max(c["n"], 1)
        print(f"{tramo}: {len(vs)} vueltas, {c['n']} notas | Hooktheory = referencia {c['ht']} ({100 * c['ht'] / n:.0f} %),"
              f" a ¼ de tono {c['ht_cuarto']} | herramienta = referencia {c['tool']} ({100 * c['tool'] / n:.0f} %),"
              f" a ¼ de tono {c['tool_cuarto']}, sin nota {c['tool_nada']}")

    dibujar(a.salida, inicios, R, T)
    print(f"→ {a.salida}")
    return 0


def dibujar(salida: Path, inicios, R, T) -> None:
    from estilo_figuras import GRIS, MUTED, REJILLA, TINTA, preparar
    preparar()
    import matplotlib.pyplot as plt

    azul, gris = "#2a78d6", "#7c7b77"
    v_bajo = next(s for s in inicios if 175 <= s < 180)        # 2:57, el bajo solo
    v_gtr = next(s for s in inicios if 215 <= s < 220)         # 3:37, guitarra 2 y bajo
    paneles = [("Hooktheory (video de KEXP, 12 notas)", None, None),
               ("Referencia corregida de oído (3:37)", R, v_gtr),
               ("Herramienta, guitarra 2 y bajo (3:37)", T, v_gtr),
               ("Herramienta, bajo solo (2:57)", T, v_bajo)]
    fig, axs = plt.subplots(len(paneles), 1, figsize=(9, 9.6), sharex=True, constrained_layout=True)
    for ax, (titulo, notas, t0) in zip(axs, paneles):
        if notas is None:
            puntos = [(b, p, 0.42) for b, p in HOOKTHEORY]
        else:
            i = inicios.index(t0)
            pulso = (inicios[i + 1] - t0) / 14
            puntos = [((s - t0) / pulso, m, 0.42) for s, m in notas if -0.2 <= (s - t0) / pulso < 14]
        puestos = {"arriba": [], "abajo": [], "más arriba": []}  # (centro x, altura, ancho en tiempos) de cada rótulo
        for b, p, w in sorted(puntos):
            cuarto = abs(2 * p - round(2 * p)) < 0.3 and int(round(2 * p)) % 2 == 1
            ax.add_patch(plt.Rectangle((b, p - 0.22), w, 0.44, color=azul if cuarto else gris, lw=0))
            x = b + w / 2
            ancho_txt = 0.05 + 0.14 * len(nombre(p).replace("$_{1/4}$", "··"))   # unos 0.14 tiempos por letra a 11 pt
            choca = lambda lado: any(abs(x - x2) < (ancho_txt + a2) / 2 and abs(p - p2) < 2.5 for x2, p2, a2, _ in puestos[lado])
            if any(abs(x - x2) < 0.45 and abs(p - p2) < 1 and t2 == nombre(p) for x2, p2, _, t2 in sum(puestos.values(), [])):
                continue                                        # la misma nota en otra voz, casi a la vez: un solo rótulo
            lado = next((l for l in ("arriba", "abajo", "más arriba") if not choca(l)), "arriba")   # el primer lugar libre
            y_txt = {"arriba": p + 0.4, "abajo": p - 0.45, "más arriba": p + 2.0}[lado]
            ax.text(x, y_txt, nombre(p), ha="center", va="top" if lado == "abajo" else "bottom", fontsize=11,
                    color=azul if cuarto else GRIS)
            puestos[lado].append((x, p, ancho_txt, nombre(p)))
        ax.set_ylim(25, 68)
        ax.set_yticks([28, 40, 52, 64], ["Mi1", "Mi2", "Mi3", "Mi4"])
        ax.set_xlim(-0.3, 14.2)
        ax.set_xticks(range(0, 15, 2))
        ax.grid(axis="x", color=REJILLA, lw=0.8)
        ax.set_title(titulo, loc="left", fontsize=13.5, color=TINTA)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        if notas is None:
            ax.axvspan(12.5, 14.2, color=REJILLA, alpha=0.6, lw=0)
            ax.text(13.35, 45, "fuera de\nla captura", ha="center", va="center", fontsize=10, color=MUTED)
    axs[-1].set_xlabel("Tiempos desde el inicio de la vuelta (el riff dura 14)")
    salida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(salida, dpi=200, facecolor="white")


if __name__ == "__main__":
    raise SystemExit(main())
