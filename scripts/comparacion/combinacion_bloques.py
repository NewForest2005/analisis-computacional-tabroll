"""La hipótesis de la combinación (H4) con un criterio que puede fallar, y dos comprobaciones sobre los corpus.

«Estilo existente» exige un corpus con todos los bloques medidos en la canción. Ninguno tiene armonía, escala, metro y cuartos de
tono a la vez, de modo que una canción que pase el filtro de cuartos de tono no puede recibir ese veredicto. Aquí se juzga la
combinación solo con los bloques que el rock sí tiene, y el mismo veredicto se aplica a las piezas reales de rock.

1. Veredicto con armonía, escala y metro (y sin escala, y sin metro).
2. Piezas de rock y de jazz que combinan familias de compás.
3. Distancia de Jensen-Shannon entre fundamentales, canción a canción: la banda frente al pop y el pop frente al pop.

Uso:
    python scripts/comparacion/combinacion_bloques.py outputs/graficas_completas_<fecha>/bloques.json --corridas <corridas> \
        [--salida outputs/combinacion_bloques.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verosimilitud_por_bloques import BLOQUES_DIR, Corpus, js_pares, rasgos_cancion, veredicto  # noqa: E402

CONJUNTOS = {"armonía, escala y metro": ("armonia", "escala", "metro"), "armonía y metro": ("armonia", "metro"),
             "armonía y escala": ("armonia", "escala")}


def juzgar(rasgos: dict, C: dict, bl: tuple, u: float, minimo: int, propia: tuple[str, int] | None = None) -> dict:
    """Veredicto con los bloques `bl`; `propia` = (corpus, índice) si la canción es una pieza de ese corpus."""
    por, conj = {}, {}
    for n, c in C.items():
        dist = {b: d for b, d in c.medir(rasgos).items() if b in bl}
        if propia and n == propia[0]:                                   # contra las demás: sin ella ni la otra versión
            dist = {b: np.where(np.isfinite(c.D[b][propia[1]]), dist[b], np.nan) for b in dist}
        dist = {b: d for b, d in dist.items() if np.isfinite(d).any()}
        por[n], conj[n] = c.percentiles(dist), c.conjunto(dist)
    return veredicto(por, conj, C, u, minimo) | dict(conjunto={n: None if v is None else round(v, 1) for n, (v, _) in conj.items()},
                                                     rock={b: round(p, 1) for b, p in por["rock"].items()})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("referencia", type=Path)
    ap.add_argument("--corridas", nargs="+", type=Path, required=True)
    ap.add_argument("--min-piezas", type=int, default=100)
    ap.add_argument("--salida", type=Path, default=Path("outputs/combinacion_bloques.json"))
    a = ap.parse_args()
    B = json.loads(a.referencia.read_text(encoding="utf-8"))
    u, em = B["umbral"], np.array(B["error_metro"])
    C = {}
    for f in sorted(BLOQUES_DIR.glob("*.json")):
        c = Corpus(f, B["eps"], B["k"], 2500, em)
        if c.bloques():
            C[c.nombre] = c
    donde = {r.name: r for r in a.corridas}
    canciones = [(x["cancion"], x["grupo"], rasgos_cancion(donde[x["corrida"]])) for x in B["canciones"] if x["corrida"] in donde]
    res = {"combinacion": {}, "compases": {}, "pop": {}}
    rock = C["rock"]
    con3 = [i for i in range(rock.n) if all(b in rock.pieza(i)[0] for b in ("armonia", "escala", "metro"))]
    for n, bl in CONJUNTOS.items():
        por_cancion = {x: dict(grupo=g) | {k: v for k, v in juzgar(r, C, bl, u, a.min_piezas).items() if k in ("tipo", "veredicto", "conjunto", "rock")}
                       for x, g, r in canciones}
        tipos = [juzgar(rock.rasgos(i), C, bl, u, a.min_piezas, ("rock", i))["tipo"] for i in con3]
        existente = sum(t == "existente" for t in tipos)
        res["combinacion"][n] = dict(canciones=por_cancion, rock_piezas=len(con3), rock_existente=round(100 * existente / len(con3), 1))
        print(f"\n{n}: rock existente {existente}/{len(con3)}")
        for g in ("banda", "control", "comparar"):
            G = {x: v for x, v in por_cancion.items() if v["grupo"] == g}
            print(f"  {g}: {sum(v['tipo'] == 'existente' for v in G.values())} de {len(G)} «estilo existente»")
            if g != "comparar":
                for x, v in G.items():
                    print(f"    {x:28} {v['veredicto']:60} conjunto {v['conjunto']} rock {v['rock']}")
    for n in ("rock", "jazz"):
        P = json.loads((BLOQUES_DIR / f"{n}.json").read_text(encoding="utf-8"))["piezas"]
        mix = {str(p["id"]): [round(100 * x, 1) for x in p["metro"]] for p in P if p.get("metro") and sum(x > 0 for x in p["metro"]) > 1}
        res["compases"][n] = dict(piezas=sum(bool(p.get("metro")) for p in P), combinan=len(mix), cuales=mix)
        print(f"\n{n}: {len(mix)} de {res['compases'][n]['piezas']} combinan familias de compás: {', '.join(mix)}")
    pop = [np.array(v) for v in C["pop"].V["fund"] if v is not None] if "pop" in C else []
    if pop:
        D = js_pares(np.array(pop), np.array(pop))
        np.fill_diagonal(D, np.nan)
        propio = np.nanmedian(D, axis=1)
        res["pop"] = dict(pop_mediana=round(float(np.median(propio)), 2), pop_p5_p95=[round(float(x), 2) for x in np.percentile(propio, [5, 95])],
                          canciones={x: round(float(np.median(js_pares(np.array([r["fundamentales"]]), np.array(pop)))), 2)
                                     for x, g, r in canciones if g == "banda"})
        print("\npop:", res["pop"])
    a.salida.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
