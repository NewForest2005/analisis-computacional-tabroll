"""Calibración del test por bloques, bloque por bloque: cuántas piezas reales de rock quedan sin vecino en cada bloque y en
cada combinación de bloques, y la probabilidad binomial de los casos de la banda con esa misma tasa.

La tasa global (5.2 %) reúne armonía, escala y metro. Como «sin vecino en metro» solo indica que los corpus no tienen compás
cambiante, y la escala en 12 notas no distingue a la banda del control, aquí se repite la cuenta sin ellos.

Uso:
    python scripts/comparacion/calibracion_por_bloque.py outputs/graficas_completas_<fecha>/bloques.json \
        [--salida outputs/calibracion_por_bloque.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verosimilitud_por_bloques import BLOQUES, BLOQUES_DIR, Corpus  # noqa: E402

CONJUNTOS = {"los cuatro bloques": ("armonia", "escala", "microtono", "metro"),
             "sin metro": ("armonia", "escala", "microtono"),
             "sin escala": ("armonia", "microtono", "metro"),
             "sin metro ni escala": ("armonia", "microtono"),
             "solo armonía": ("armonia",), "solo escala": ("escala",), "solo metro": ("metro",)}


def cola_binomial(k: int, n: int, p: float) -> float:
    """P(X >= k) con X ~ Bin(n, p)."""
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def cola_hipergeometrica(k: int, n: int, K: int, N: int) -> float:
    """Fisher de una cola: P(>= k casos en las n de la banda) si los K casos se repartieran al azar entre las N canciones."""
    return sum(comb(K, i) * comb(N - K, n - i) for i in range(k, min(n, K) + 1)) / comb(N, n)


def piezas_rock(B: dict, minimo: int) -> list[dict]:
    """Mejor percentil por bloque de cada pieza de rock con los tres bloques, igual que en la calibración del test."""
    eps, em = B["eps"], np.array(B["error_metro"])
    C = {}
    for f in sorted(BLOQUES_DIR.glob("*.json")):
        c = Corpus(f, eps, B["k"], 2500, em)
        if c.bloques():
            C[c.nombre] = c
    rock, out = C["rock"], []
    for i in range(rock.n):
        ps, _ = rock.pieza(i)
        if len(ps) < 3:
            continue
        r = rock.rasgos(i)
        por = {"rock": ps} | {m: d.percentiles(d.medir(r)) for m, d in C.items() if m != "rock"}
        out.append({b: max(v) for b in BLOQUES
                    if (v := [p[b] for m, p in por.items() if b in p and C[m].n >= minimo])})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("referencia", type=Path)
    ap.add_argument("--min-piezas", type=int, default=100)
    ap.add_argument("--salida", type=Path, default=Path("outputs/calibracion_por_bloque.json"))
    a = ap.parse_args()
    B = json.loads(a.referencia.read_text(encoding="utf-8"))
    u = B["umbral"]
    rock = piezas_rock(B, a.min_piezas)
    grupos = {g: [{b: x["percentil"] for b, x in c["mejor_por_bloque"].items() if x} | {"_": c["cancion"]}
                  for c in B["canciones"] if c["grupo"] == g] for g in ("banda", "control", "comparar")}
    res = {}
    for n, bl in CONJUNTOS.items():
        def sin(p: dict) -> bool:
            return any(round(p[b], 1) < u for b in bl if b in p)
        kr = sum(map(sin, rock))
        k = {g: sum(map(sin, v)) for g, v in grupos.items()}
        nb, otras = len(grupos["banda"]), len(grupos["comparar"])
        tasa = round(100 * kr / len(rock), 1) / 100                      # redondeada, como en la tabla de sensibilidad
        res[n] = dict(bloques=bl, rock=kr, rock_piezas=len(rock), rock_pct=round(100 * tasa, 1),
                      banda=k["banda"], banda_canciones=[p["_"] for p in grupos["banda"] if sin(p)],
                      p_binomial=cola_binomial(k["banda"], nb, tasa), control=k["control"], comparados=k["comparar"],
                      n_comparados=otras, p_fisher_comparados=cola_hipergeometrica(k["banda"], nb, k["banda"] + k["comparar"], nb + otras))
        r = res[n]
        print(f"{n:22} rock {kr}/{len(rock)} ({r['rock_pct']} %) | banda {k['banda']}/{nb} p = {r['p_binomial']:.2g} "
              f"| control {k['control']}/{len(grupos['control'])} | comparados {k['comparar']}/{otras}, Fisher p = {r['p_fisher_comparados']:.2g}")
    a.salida.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
