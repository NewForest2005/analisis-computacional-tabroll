"""Sensibilidad del test por bloques a sus umbrales: corre verosimilitud_por_bloques.py con variantes de un parámetro a la vez
(y la rejilla completa de k y umbral) y resume, para cada variante, cuántos bloques de la banda quedan sin vecino, el
veredicto de cada canción y la calibración con piezas reales de rock.

Uso:
    python scripts/comparacion/sensibilidad_bloques.py outputs/graficas_completas_<fecha>/bloques.json \
        [--salida outputs/sensibilidad_bloques] [--procesos 4]

Toma las corridas (banda, control y repertorios) del bloques.json de referencia, así que mide exactamente lo mismo que la
figura del escrito. Escribe <salida>/variantes/<nombre>.json y <salida>/resumen.json.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = dict(k=5, umbral=5.0, **{"min-piezas": 100, "eps": None, "min-segundos-cuartos": 10.0, "efecto-campos": 30.0,
                               "alfa-campos": 0.01})
UNO_A_UNO = {"min-piezas": [50, 200], "eps": [0.08, 0.15], "min-segundos-cuartos": [5.0, 20.0],
             "efecto-campos": [20.0, 40.0], "alfa-campos": [0.05, 0.001]}
REJILLA = [(k, u) for k in (3, 5, 7, 10) for u in (2.5, 5.0, 10.0)]


def variantes() -> dict[str, dict]:
    out = {f"k{k}_u{u:g}".replace(".", "p"): BASE | {"k": k, "umbral": u} for k, u in REJILLA}
    for p, vals in UNO_A_UNO.items():
        for v in vals:
            out[f"{p}_{v:g}".replace(".", "p")] = BASE | {p: v}
    return out


def resumir(B: dict, u: float) -> dict:
    banda = [c for c in B["canciones"] if c["grupo"] == "banda"]
    bloques = [(c["cancion"], b, x) for c in banda for b, x in c["mejor_por_bloque"].items() if x]
    sin = [(c, b) for c, b, x in bloques if x["percentil"] is None or x["percentil"] < u]
    rock = (B.get("calibracion") or {}).get("rock", {})
    return dict(bloques=len(bloques), sin_vecino=len(sin), pct_sin_vecino=round(100 * len(sin) / len(bloques), 1),
                rock_sin_vecino=rock.get("sin_vecino"), rock_existente=rock.get("existente"), rock_piezas=rock.get("piezas"),
                veredictos={c["cancion"]: c["tipo"] for c in banda},
                microtonales=sum(bool(c.get("microtonal")) for c in banda))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("referencia", type=Path)
    ap.add_argument("--salida", type=Path, default=ROOT / "outputs" / "sensibilidad_bloques")
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args()
    R = json.loads(a.referencia.read_text(encoding="utf-8"))
    g: dict[str, list[str]] = {}
    for c in R["canciones"]:
        g.setdefault(c["grupo"], []).append(str(ROOT / "outputs" / c["corrida"]))
    (a.salida / "variantes").mkdir(parents=True, exist_ok=True)

    def correr(item):
        nombre, p = item
        dest = a.salida / "variantes" / nombre
        if not (dest.with_suffix(".json")).exists():
            cmd = [sys.executable, str(ROOT / "scripts/comparacion/verosimilitud_por_bloques.py"), *g["banda"],
                   "--control", *g["control"], "--comparar", *g["comparar"], "--salida", str(dest)]
            for k, v in p.items():
                if v is not None:
                    cmd += [f"--{k}", str(v)]
            subprocess.run(cmd, check=True, capture_output=True, text=True, cwd=ROOT)
        B = json.loads(dest.with_suffix(".json").read_text(encoding="utf-8"))
        return nombre, p | resumir(B, p["umbral"])

    with ThreadPoolExecutor(a.procesos) as ex:
        res = dict(ex.map(correr, variantes().items()))
    (a.salida / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    for n, r in res.items():
        print(f"{n:28} sin vecino {r['sin_vecino']}/{r['bloques']} ({r['pct_sin_vecino']} %) | rock sin vecino {r['rock_sin_vecino']} % "
              f"| existente en la banda: {sum(v == 'existente' for v in r['veredictos'].values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
