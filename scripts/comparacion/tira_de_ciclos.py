"""Tira de ciclos de una corrida: una fila por patrón de ciclo y un círculo por compás del patrón, al estilo de los
análisis de álbum de Hooktheory y adaptada a 24-EDO.

Uso:
    python scripts/comparacion/tira_de_ciclos.py outputs/<corrida> [--titulo "Fabienk"] [--voz grave|aguda]

Lee armonia.json (resumen → patrones y compases). Escribe tira_de_ciclos.png y tira_de_ciclos.json en la corrida.
- Cada círculo es una posición del patrón (un compás de la vuelta). Es un pastel: la parte de las vueltas en que la
  fundamental de ese compás cae en cada grado. Un círculo de un solo color quiere decir que la fundamental fue la misma
  en todas las vueltas; si hay dos colores, la vuelta cambia de acorde ahí y se ve cuánto.
- El color sale de la fundamental medida (fundamental_pc24 de cada compás, contada desde el centro) en una rueda
  continua de 24 tonos: misma claridad y saturación para todos (CIE LCh), 15° de tono por cuarto de tono, la tónica en
  rojo. Los grados en cuarto de tono quedan entre sus dos vecinos y llevan además un aro negro.
- Debajo de cada círculo, el acorde más frecuente en esa posición (cifrado del cuaderno) y, si no fue el mismo en
  todas las vueltas, el porcentaje de vueltas con esa fundamental.
- A la derecha de cada fila: cuántas vueltas da el patrón y cuánto dura la vuelta. Abajo, la clave de la rueda.
- Si la canción no tiene ciclos (no usa looper), no hay tira: el script lo dice y no escribe la imagen.
"""
from __future__ import annotations

import estilo_figuras  # noqa: F401  (al guardar, agranda la letra de los ejes: estilo_figuras.agrandar_ejes)
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

GRADOS24 = ["1", "1+", "♭2", "♭2+", "2", "2+", "♭3", "♭3+", "3", "3+", "4", "4+", "♯4", "♯4+", "5", "5+", "♭6",
            "♭6+", "6", "6+", "♭7", "♭7+", "7", "7+"]
L_RUEDA, C_RUEDA, H_TONICA = 60.0, 58.0, 30.0      # claridad, croma y tono (grados) de la tónica en CIE LCh


def lch_a_srgb(L: float, C: float, h: float) -> tuple[float, float, float] | None:
    """CIE LCh (D65) → sRGB en [0, 1]; None si cae fuera de la gama."""
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200
    inv = lambda t: t ** 3 if t ** 3 > 0.008856 else (t - 16 / 116) / 7.787
    X, Y, Z = 0.95047 * inv(fx), 1.0 * inv(fy), 1.08883 * inv(fz)
    rgb = (3.2406 * X - 1.5372 * Y - 0.4986 * Z, -0.9689 * X + 1.8758 * Y + 0.0415 * Z,
           0.0557 * X - 0.2040 * Y + 1.0570 * Z)
    gam = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    out = tuple(gam(c) for c in rgb)
    return out if all(-1e-4 <= c <= 1 + 1e-4 for c in out) else None


def color_grado(q: float) -> tuple[float, float, float]:
    """Color del grado q (en cuartos de tono desde la tónica, 0-23, puede ser fraccionario): rueda continua."""
    h = H_TONICA + 15.0 * q
    C = C_RUEDA
    while C > 0:                                                         # baja el croma solo si sale de la gama
        rgb = lch_a_srgb(L_RUEDA, C, h)
        if rgb:
            return tuple(min(1.0, max(0.0, c)) for c in rgb)
        C -= 1.0
    return (0.6, 0.6, 0.6)


def vueltas_de(segmentos: list) -> list[tuple[float, float]]:
    """(inicio, duración) de cada vuelta, igual que cycle_patterns del cuaderno: si la letra aparece con un periodo que
    es múltiplo del más corto, el tramo se parte en vueltas del más corto, y cuenta toda vuelta con 3/4 dentro del tramo."""
    p0 = min(P for _, _, P in segmentos)
    out = []
    for a, b, P in segmentos:
        sub = P / max(1, int(round(P / p0)))
        t0 = a
        while t0 + 0.75 * sub <= b:
            out.append((t0, sub))
            t0 += sub
    return out


def filas(run: Path, voz: str | None = None) -> tuple[list[dict], int]:
    H = json.loads((run / "armonia.json").read_text(encoding="utf-8"))
    tonica = H["tonica_pc24"]
    compases = [c for c in H["compases"] if c.get("fundamental_pc24") is not None]
    pat = (H.get("resumen") or {}).get("patrones") or {}
    orden = [f"Voz {voz}"] if voz else ["Voz grave", "Voz aguda"]
    out = []
    for v in orden:
        for letra, x in (pat.get(v) or {}).items():
            usual = (x.get("acorde_usual") or "").split()
            if not usual or not x.get("segmentos"):
                continue
            n = len(usual)
            por_vuelta = []
            for t0, P in vueltas_de(x["segmentos"]):                     # compases que se cruzan con la vuelta, como en el cuaderno
                cs = [c for c in compases if c["inicio_s"] < t0 + P - 0.05 and c["fin_s"] > t0 + 0.05]
                por_vuelta.append([(((max(c["inicio_s"], t0) + min(c["fin_s"], t0 + P)) / 2 - t0) / P, c) for c in cs])
            exactas = [cs for cs in por_vuelta if len(cs) == n]
            ref = [sum(cs[i][0] for cs in exactas) / len(exactas) for i in range(n)] if exactas else \
                  [i / n for i in range(n)]
            posiciones = [dict(grados=Counter(), cifrados=Counter()) for _ in range(n)]
            for cs in por_vuelta:
                for j, (rel, c) in enumerate(cs):
                    i = j if len(cs) == n else min(range(n), key=lambda m: abs(rel - ref[m]))
                    posiciones[i]["grados"][(c["fundamental_pc24"] - tonica) % 24] += 1
                    posiciones[i]["cifrados"][c.get("cifrado") or "?"] += 1
            pos = []
            for i, p in enumerate(posiciones):
                total = sum(p["grados"].values())
                if not total:
                    continue
                pos.append(dict(acorde=p["cifrados"].most_common(1)[0][0],
                                grados={GRADOS24[q]: round(100 * k / total, 1) for q, k in p["grados"].most_common()},
                                _q={q: k / total for q, k in p["grados"].items()}))
            out.append(dict(voz=v, patron=letra, acordes=usual, posiciones=pos, vueltas=x.get("vueltas"),
                            periodo_s=x.get("periodo_s"), inicio_s=min(s[0] for s in x["segmentos"])))
        if out and not voz:                                             # por defecto, la voz grave; la aguda solo si la grave no tiene ciclos
            break
    return sorted(out, key=lambda f: f["inicio_s"]), tonica


def dibujar(fs: list[dict], salida: Path, titulo: str, centro: str | None, modo: str | None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle, Wedge

    tinta, gris, fondo = "#0b0b0b", "#52514e", "#fcfcfb"
    # Letra grande y figura angosta: en el escrito la tira se imprime a unos 13-16 cm de ancho y su letra debe quedar
    # cerca de la del texto (unos 8 pt impresos).
    n = max(len(f["posiciones"]) for f in fs)
    paso, x_ini, fila = 1.2, 2.3, 1.8
    ancho = max(7.2, x_ini + paso * (n - 1) + 0.6 + 2.7)
    alto_clave = 1.75
    alto = 1.35 + fila * len(fs) + alto_clave
    fig = plt.figure(figsize=(ancho, alto), facecolor=fondo)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, ancho)
    ax.set_ylim(0, alto)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0.35, alto - 0.45, f"{titulo}: ciclos armónicos repetidos", fontsize=17, fontweight="bold", color=tinta, va="center")
    ax.text(0.35, alto - 0.9, f"Centro {centro or '—'} · modo {modo or '—'} · color = grado de la fundamental",
            fontsize=12, color=gris, va="center")
    usados = set()
    x_der = x_ini + paso * (n - 1) + 0.6
    for k, f in enumerate(fs):
        y = alto - 2.0 - fila * k
        ax.text(0.35, y + 0.18, f["patron"], fontsize=18, fontweight="bold", color=tinta, va="center")
        ax.text(0.35, y - 0.3, f["voz"].replace("Voz ", ""), fontsize=13, color=gris, va="center")
        for i, p in enumerate(f["posiciones"]):
            x, yc, r = x_ini + paso * i, y + 0.22, 0.4
            ang = 90.0
            partes = sorted(p["_q"].items(), key=lambda kv: -kv[1])
            for q, frac in partes:
                usados.add(q)
                if frac > 0.999:
                    ax.add_patch(Circle((x, yc), r, fc=color_grado(q), ec="none"))
                else:
                    ax.add_patch(Wedge((x, yc), r, ang - 360 * frac, ang, fc=color_grado(q), ec=fondo, lw=1.2))
                ang -= 360 * frac
            q0, frac0 = partes[0]
            if q0 % 2:                                                    # fundamental en cuarto de tono: aro negro
                ax.add_patch(Circle((x, yc), r, fc="none", ec=tinta, lw=2.4))
            ax.text(x, y - 0.42, p["acorde"], fontsize=14, color=tinta, ha="center", va="center", family="serif")
            if frac0 < 0.999:
                ax.text(x, y - 0.8, f"{100 * frac0:.0f} %", fontsize=12, color=gris, ha="center", va="center")
        ax.text(x_der, y + 0.22, f"×{f['vueltas']}" if f["vueltas"] else "", fontsize=17, fontweight="bold", color=tinta, va="center")
        ax.text(x_der, y - 0.25, f"{f['periodo_s']:.2f} s por vuelta" if f["periodo_s"] else "", fontsize=13, color=gris, va="center")
    # clave: la rueda de 24 grados desplegada; los grados regulares se rotulan en el primer renglón y los cuartos de tono
    # que aparecen, en el segundo, para que no se monten
    x0, x1, yk = 0.45, ancho - 0.45, 0.95
    w = (x1 - x0) / 24
    for q in range(24):
        ax.add_patch(Rectangle((x0 + q * w, yk), w, 0.32, fc=color_grado(q), ec=fondo, lw=0.6))
        usado = q in usados
        if q % 2 == 0:
            ax.text(x0 + (q + 0.5) * w, yk - 0.24, GRADOS24[q], fontsize=12.5, ha="center", va="center",
                    color=tinta if usado else gris, fontweight="bold" if usado else "normal")
        elif usado:
            ax.text(x0 + (q + 0.5) * w, yk - 0.6, GRADOS24[q], fontsize=12.5, ha="center", va="center", color=tinta,
                    fontweight="bold")
        if usado:
            ax.add_patch(Rectangle((x0 + q * w, yk), w, 0.32, fc="none", ec=tinta, lw=1.8))
    ax.text(x0, yk + 0.58, "Grado de la fundamental (recuadro: aparece en la tira)", fontsize=12.5, color=gris, va="center")
    fig.savefig(salida, dpi=200, facecolor=fondo)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("corridas", nargs="+", type=Path)
    ap.add_argument("--titulo")
    ap.add_argument("--voz", choices=("grave", "aguda"), help="por defecto la grave; la aguda si la grave no tiene ciclos")
    a = ap.parse_args()
    for run in a.corridas:
        fs, _ = filas(run, a.voz)
        if not fs:
            print(f"{run.name}: sin ciclos, no hay tira")
            continue
        res = json.loads((run / "armonia.json").read_text(encoding="utf-8")).get("resumen") or {}
        titulo = a.titulo or re.sub(r"^\d{4}-\d\d-\d\d_\d+_", "", run.name).replace("_", " ")[:40]
        guardable = [{k: v for k, v in f.items() if k != "posiciones"} | {"posiciones": [{k: v for k, v in p.items() if k != "_q"}
                                                                                         for p in f["posiciones"]]} for f in fs]
        (run / "tira_de_ciclos.json").write_text(json.dumps(guardable, ensure_ascii=False, indent=2), encoding="utf-8")
        dibujar(fs, run / "tira_de_ciclos.png", titulo, res.get("centro"), (res.get("modo") or {}).get("nombre"))
        print(run.name + ": " + " | ".join(
            f"{f['patron']} ×{f['vueltas']}: " + " ".join(f"{p['acorde']}[{','.join(f'{g} {v:g}%' for g, v in p['grados'].items())}]"
                                                          for p in f["posiciones"]) for f in fs))


if __name__ == "__main__":
    main()
