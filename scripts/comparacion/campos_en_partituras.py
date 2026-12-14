"""La prueba de campos y los grados en cuarto de tono, medidos en las partituras corregidas de oído y no en la transcripción.

La prueba de campos (campos_haba.py) usa las dos voces que extrae la herramienta. Si el bajo se filtra en la pista de guitarra, o
si la guitarra dobla al bajo, la separación podría venir de la medición. Aquí se repite con las cuatro partituras de referencia,
alineadas con la grabación, en las que cada nota está escrita en su instrumento:

1. Mezcla vertical de la melodía principal frente al bajo, contra el mismo modelo nulo (bajo desplazado en bloque).
2. Lo mismo sin los cuadros en que las dos voces tienen la misma clase de altura (guitarra doblando al bajo).
3. Concentración de los cuartos de tono en la melodía escrita y en todas las guitarras.
4. De cada grado en cuarto de tono que oye la herramienta: cuánto tiempo está en la partitura en la guitarra, en el bajo o en ninguno.

Uso:
    python scripts/comparacion/campos_en_partituras.py <corridas de la banda> [--salida outputs/campos_en_partituras.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from tabroll.evaluation import melodia as M  # noqa: E402

DT = 0.02
NOMBRES = [x + s for x in ("1", "b2", "2", "b3", "3", "4", "#4", "5", "b6", "6", "b7", "7") for s in ("", "+")]


def rejilla(notas: list[dict], n: int) -> np.ndarray:
    """Clase de altura (0 a 23) de la nota escrita en cada cuadro de 20 ms, o -1."""
    g = np.full(n, -1)
    for x in sorted(notas, key=lambda x: x["t"]):
        g[int(x["t"] / DT):int(x["te"] / DT)] = round(2 * x["p"]) % 24
    return g


def mezcla(h: np.ndarray, b: np.ndarray, sin_doblajes: bool) -> float:
    ok = (h >= 0) & (b >= 0)
    if sin_doblajes:
        ok &= h != b
    return 100 * float(np.mean(h[ok] % 2 != b[ok] % 2))


def prueba(h: np.ndarray, b: np.ndarray, perm: int, rng: np.random.Generator, sin_doblajes: bool = False) -> dict:
    lo = int(2 / DT)
    obs = mezcla(h, b, sin_doblajes)
    nulos = np.array([mezcla(h, np.roll(b, int(d)), sin_doblajes) for d in rng.integers(lo, len(h) - lo, perm)])
    return dict(observada=round(obs, 1), azar=round(float(nulos.mean()), 1), p=float((nulos <= obs).mean()),
                evitada=round(100 * (1 - obs / nulos.mean()), 1))


def reparto(pares: list[tuple[float, float]], tonica: int) -> dict:
    """% del tiempo en cuarto de tono, concentración en dos grados y grados más usados."""
    c = Counter()
    for p, d in pares:
        c[(round(2 * p) - tonica) % 24] += d
    total, q = sum(c.values()), {k: v for k, v in c.items() if k % 2}
    top = sorted(q.items(), key=lambda kv: -kv[1])
    return dict(cuartos=round(100 * sum(q.values()) / total, 1),
                concentracion=round(100 * sum(v for _, v in top[:2]) / sum(q.values()), 1),
                grados={NOMBRES[k]: round(100 * v / total, 1) for k, v in top[:6]})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("corridas", nargs="+", type=Path)
    ap.add_argument("--permutaciones", type=int, default=500)
    ap.add_argument("--salida", type=Path, default=Path("outputs/campos_en_partituras.json"))
    a = ap.parse_args()
    rng, res = np.random.default_rng(0), {}
    for run in a.corridas:
        song = M.song_key(run.name.replace("_", " "))
        if not M.tiene_referencia(song):
            continue
        ref = M.reference(song)
        al = M.Alignment(song, ref)
        L, G, B = M.lead_line(al, song), M.mapped(al, ref["guitars"]), M.mapped(al, ref["basses"])
        n = int(max(x["te"] for x in L + B) / DT) + 1
        h, b = rejilla(L, n), rejilla(B, n)
        ok = (h >= 0) & (b >= 0)
        ton = json.loads((run / "armonia.json").read_text(encoding="utf-8"))["tonica_pc24"]
        J = json.loads((run / "line_diagnostics.json").read_text(encoding="utf-8"))
        dur = [(x["p"], x["te"] - x["t"]) for x in L]

        def suena(t0: float, t1: float, X: list[dict], p: float) -> bool:
            return any(x["t"] < t1 and x["te"] > t0 and M.pclass(x["p"], p) for x in X)

        origen = defaultdict(lambda: dict(guitarra=0.0, ambas=0.0, bajo=0.0, ninguna=0.0))
        for r in J["raw_high"]:
            t0, t1, p = r["start_s"], r["end_s"], r["midi"]
            g = (round(2 * p) - ton) % 24
            if g % 2 and any(x["t"] < t1 and x["te"] > t0 for x in L):
                eg, eb = suena(t0, t1, G, p), suena(t0, t1, B, p)
                origen[NOMBRES[g]]["ambas" if eg and eb else "guitarra" if eg else "bajo" if eb else "ninguna"] += t1 - t0
        res[song] = dict(
            campos=prueba(h, b, a.permutaciones, rng), campos_sin_doblajes=prueba(h, b, a.permutaciones, rng, True),
            misma_clase=round(100 * float(np.mean(h[ok] == b[ok])), 1), melodia=reparto(dur, ton),
            guitarras=reparto([(x["p"], x["te"] - x["t"]) for x in G], ton),
            origen_s={g: {k: round(v, 1) for k, v in o.items()}
                      for g, o in sorted(origen.items(), key=lambda kv: -sum(kv[1].values()))[:5]})
        r = res[song]
        print(f"\n{song}: melodía y bajo en la misma clase de altura el {r['misma_clase']} % del tiempo común")
        for k in ("campos", "campos_sin_doblajes"):
            print(f"  {k:20} {r[k]['observada']:5} % frente a {r[k]['azar']:5} % por azar, p = {r[k]['p']:.3f}, evita {r[k]['evitada']} %")
        for k in ("melodia", "guitarras"):
            print(f"  {k:20} 1/4 {r[k]['cuartos']} %, concentración {r[k]['concentracion']} %, {r[k]['grados']}")
        for g, o in r["origen_s"].items():
            print(f"  {g:4} oído en la voz aguda (s): {o}")
    a.salida.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
