"""Cuánto aporta cada mejora de la melodía: repite el análisis quitando un solo paso cada vez.

Uso:
    python scripts/comparacion/ablacion_melodia.py            # 4 variantes × 3 canciones
    python scripts/comparacion/ablacion_melodia.py --resumen  # solo rehace el .json con las corridas que ya existen

Variantes (todas con la versión actual del cuaderno y las mismas pistas de las corridas de referencia):
    completa       el método tal cual; debe dar las cifras publicadas
    sin_consenso   la saliencia de cada cuadro, sin promediar entre vueltas del looper
    sin_atraccion  sin la atracción al registro de la melodía
    sin_limpieza   sin quitar las notas sueltas (ni en la voz aguda ni en el bajo)

Además de la medida F (con intervalo del 95 % por remuestreo pareado de bloques de 10 s), el resumen da:
    F en cuartos de tono      la medida F contando solo las notas en cuarto de tono de la referencia y de la salida
    estabilidad               % de cuadros cuya altura se repite una vuelta después (ciclos de 2 s o más)
    concentración, R(ℓ)       las medidas con que el trabajo describe a la banda, para ver si dependen del paso quitado

El cuaderno no se modifica: el cambio se hace en la copia en memoria que ejecuta run_song.py. Yor Zarad no se corre,
porque es la canción de la prueba ciega. Escribe outputs/ablacion_melodia.json y deja las corridas en outputs/_ablacion/.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "comparacion")]
import ciclos_metricos  # noqa: E402
import microtonal  # noqa: E402
import run_song  # noqa: E402
from tabroll.evaluation import melodia as M  # noqa: E402

SALIDAS = ROOT / "outputs" / "_ablacion"
REFERENCIA = {"Mata Zyklek": "2026-11-13_082545_*", "Sarniezz": "2026-11-13_081553_*", "Fabienk": "2026-11-13_083857_*"}
MEDIDAS = ("principal", "principal_sin_octava", "mas_aguda", "bajo")
VARIANTES = {
    "completa": None,
    "sin_consenso": ("consenso_n = cycle_consensus(Sn[ishigh], cycles_n, sr, HOP_P)", "consenso_n = Sn[ishigh].copy()"),
    "sin_atraccion": ("melody_n = viterbi_pitch(consenso_n * atraccion_n[:, None],", "melody_n = viterbi_pitch(consenso_n,"),
    "sin_limpieza": ("raw_bass, raw_high = drop_loose_notes(raw_bass, cycles_n), drop_loose_notes(raw_high, cycles_n)",
                     "raw_bass, raw_high = raw_bass, raw_high"),
}


def quitar(celdas: list[tuple[int, str]], cambio: tuple[str, str] | None) -> list[tuple[int, str]]:
    """Aplica el cambio en la única celda que lo contiene; si no hay exactamente una, se detiene."""
    if cambio is None:
        return celdas
    viejo, nuevo = cambio
    veces = sum(fuente.count(viejo) for _, fuente in celdas)
    if veces != 1:
        raise SystemExit(f"El texto «{viejo}» aparece {veces} veces en el cuaderno; debía aparecer una.")
    return [(i, fuente.replace(viejo, nuevo)) for i, fuente in celdas]


def correr(cancion: str, variante: str) -> None:
    ref = next((ROOT / "outputs").glob(REFERENCIA[cancion]))
    pista = {k: next(ref.glob(f"*_{k}.mp3")) for k in ("guitar", "bass")}
    audio = next(a for a in ref.glob("*.mp3") if a not in pista.values())
    leer = run_song.load_code_cells
    run_song.load_code_cells = lambda *a, **k: quitar(leer(*a, **k), VARIANTES[variante])
    try:
        run_song.main([str(audio), "--guitar", str(pista["guitar"]), "--bass", str(pista["bass"]),
                       "--salidas", str(SALIDAS), "--nombre", variante])
    finally:
        run_song.load_code_cells = leer


def estabilidad(J: dict) -> float:
    """% de cuadros cuya altura (melody_n) coincide, a ±26 cents, con la de una vuelta después."""
    x = np.array([np.nan if v is None else v for v in J["melody_n"]], float)
    fps = J["sample_rate"] / J["hop"]
    visto, iguales, total = np.zeros(len(x), bool), 0, 0
    for c in sorted((c for g in J["cycles_n"].values() for c in g), key=lambda c: -c["period_s"]):
        paso = int(round(c["period_s"] * fps))
        if c["period_s"] < 2:
            continue
        i = np.arange(int(c["start_s"] * fps), min(int(c["end_s"] * fps), len(x)) - paso)
        i = i[~visto[i]]
        visto[i] = True
        k = np.isfinite(x[i]) & np.isfinite(x[i + paso])
        iguales += int((np.abs(x[i][k] - x[i + paso][k]) <= 0.26).sum())
        total += int(k.sum())
    return round(100 * iguales / max(total, 1), 1)


def detalle(run: Path, cancion: str) -> tuple[dict, np.ndarray]:
    """Medidas de una corrida y conteos por bloque de 10 s (aciertos, notas de la referencia, notas detectadas)."""
    J = json.loads((run / "line_diagnostics.json").read_text())
    al = M.Alignment(cancion)
    guia = M.lead_line(al, cancion)
    notas = M._notes(J["raw_high"])
    d = M.calib(M.top_line(M.mapped(al, al.ref["guitars"])), notas)
    notas = M.in_known([(a - d, b - d, p) for a, b, p in notas], al)
    bloques = np.zeros((60, 3))
    for k, _ in M.match(guia, notas, M.exact):
        bloques[int(max(guia[k]["t"], 0) // 10), 0] += 1
    for n in guia:
        bloques[int(max(n["t"], 0) // 10), 1] += 1
    for n in notas:
        bloques[int(max(n[0], 0) // 10), 2] += 1
    q_ref, q_det = [n for n in guia if round(n["p"] * 2) % 2], [n for n in notas if round(n[2] * 2) % 2]
    cs, _ = ciclos_metricos.compases(run)
    lags = np.arange(4, 33)
    R = {}
    for voz in ("aguda", "bajo"):
        _, on, pc = ciclos_metricos.rejilla(run, cs, voz)
        r = ciclos_metricos.repeticion(on, pc, lags)
        R[f"R_{voz}"] = [int(lags[int(np.nanargmax(r))]), round(float(np.nanmax(r)), 2)]
    m = microtonal.medir(run)
    return dict(F_cuartos=round(M.f_measure(M.match(q_ref, q_det, M.exact), len(q_ref), len(q_det)), 1), estabilidad=estabilidad(J),
                concentracion=m["concentracion_dos_grados"], grados=[g["grado"] for g in m["grados_en_cuarto"][:2]], **R), bloques


def intervalo(a: np.ndarray, b: np.ndarray, reps: int = 5000) -> list[float]:
    """IC del 95 % de F(a) − F(b): se remuestrean los mismos bloques de 10 s en las dos corridas."""
    usados = (a + b).sum(1) > 0
    a, b = a[: np.flatnonzero(usados).max() + 1], b[: np.flatnonzero(usados).max() + 1]
    i = np.random.default_rng(0).integers(0, len(a), size=(reps, len(a)))
    F = lambda x: 200 * x[i].sum(1)[:, 0] / x[i].sum(1)[:, 1:].sum(1)
    return np.percentile(F(a) - F(b), [2.5, 97.5]).round(1).tolist()


def resumen() -> dict:
    """Medida F de cada variante y lo que aporta el paso quitado (completa − variante), en puntos."""
    datos = {}
    for cancion, patron in REFERENCIA.items():
        ref = next((ROOT / "outputs").glob(patron))
        mezcla = json.loads((ref / "resumen.json").read_text())["pistas"]["sha256"]
        clave, medidas, conteos = M.song_key(cancion), {}, {}
        filas = {"publicada": json.loads((ref / "evaluacion_melodia.json").read_text())}
        for variante in VARIANTES:
            for run in sorted(SALIDAS.glob(f"*_{variante}")):
                info = json.loads((run / "resumen.json").read_text())
                if info["pistas"]["sha256"] == mezcla and (run / "evaluacion_melodia.json").exists():
                    filas[variante] = json.loads((run / "evaluacion_melodia.json").read_text())
                    medidas[variante], conteos[variante] = detalle(run, clave)
                    medidas[variante]["fundamental"] = json.loads((run / "evaluacion_armonia.json").read_text())["fundamental"]
        F = {v: {m: round(e[m], 2) for m in MEDIDAS} | {"notas_detectadas": e["notas_detectadas"]} for v, e in filas.items()}
        aporte = {v: {m: round(filas["completa"][m] - filas[v][m], 1) for m in MEDIDAS}
                  for v in filas if v.startswith("sin_") and "completa" in filas}
        for v in aporte:
            aporte[v]["principal_ic95"] = intervalo(conteos["completa"], conteos[v])
        datos[cancion] = dict(F=F, aporte=aporte, medidas=medidas)
    return datos


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--canciones", nargs="+", default=list(REFERENCIA), choices=list(REFERENCIA))
    ap.add_argument("--variantes", nargs="+", default=list(VARIANTES), choices=list(VARIANTES))
    ap.add_argument("--resumen", action="store_true", help="no corre nada: rehace el resumen")
    a = ap.parse_args()
    if not a.resumen:
        for cancion in a.canciones:
            for variante in a.variantes:
                print(f"== {cancion} · {variante}", flush=True)
                correr(cancion, variante)
    datos = resumen()
    (ROOT / "outputs" / "ablacion_melodia.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    for cancion, d in datos.items():
        print(cancion)
        for v, f in d["F"].items():
            print(f"  {v:14s} {f}  aporte {d['aporte'].get(v, '')}\n{'':17s}{d['medidas'].get(v, '')}")


if __name__ == "__main__":
    main()
