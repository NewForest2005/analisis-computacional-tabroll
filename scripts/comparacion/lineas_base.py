"""Líneas base de la armonía e intervalos de confianza del acierto, sobre las corridas congeladas del 13 de noviembre.

Uso:
    python scripts/comparacion/lineas_base.py [--salida outputs/lineas_base.json] [--reps 5000]

Para cada canción con referencia, en los mismos compases y con el mismo peso (la duración del compás) con que se mide la
herramienta (evaluacion_armonia_por_compas.csv), compara la fundamental de la referencia con:
- herramienta: la fundamental del cuaderno (columna ok_fundamental; reproduce la tabla de acierto);
- tónica: siempre el centro de la partitura según la medida en tres partes, que en las cuatro canciones es su fundamental más
  frecuente (Re, y no la tónica Mi, en Fabienk y Sarniezz); conoce la respuesta de antemano y favorece a los pedales;
- croma 12: plantillas de croma en 12 notas sobre la mezcla, a la manera de Fujishima (1999): mayor, menor y quinta sola;
  la fundamental de la plantilla con mayor correlación;
- bajo 12 y bajo 24: la clase más fuerte del croma de la pista de bajo de Demucs (la misma que usa la herramienta), en 12 y
  en 24 clases por octava.
Todos los cromas usan la rejilla corrida según el desvío global de afinación de la mezcla respecto de La 440, como la
herramienta (tuning_offset).
Los intervalos de confianza del 95 % son de bootstrap por bloques móviles (bloques de 8 compases seguidos, para respetar
la dependencia entre compases vecinos; 5000 réplicas, semilla 0). La diferencia herramienta − línea base se remuestrea con
los mismos bloques, así que su intervalo es pareado. La media de las cuatro canciones se remuestrea dentro de cada canción
(bootstrap estratificado): cada réplica promedia las réplicas de las cuatro.
La melodía y el bajo (medida F) se remuestrean por secciones de la referencia (evaluacion_melodia_por_seccion.csv): la F
de cada réplica es la media de las F de sus secciones ponderada por notas, que aproxima la F global; para la media del
álbum, las réplicas de cada canción se centran en su F global.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CONGELADAS = {
    "Mata Zyklek": "2026-11-13_082545_angine_de_poitrine_mata_zyklek_audio_off_repro",
    "Fabienk": "2026-11-13_083857_fabienk_official_audio_repro",
    "Sarniezz": "2026-11-13_081553_angine_de_poitrine_sarniezz_audio_offici_repro",
    "Yor Zarad": "2026-11-13_091146_angine_de_poitrine_yor_zarad_audio_offic_repro",
}
NOTAS = {"C": 0, "C#": 2, "D": 4, "D#": 6, "E": 8, "F": 10, "F#": 12, "G": 14, "G#": 16, "A": 18, "A#": 20, "B": 22}
SR, HOP, BLOQUE = 22050, 512, 8


def afinacion(audio: Path) -> float:
    """Desvío global de la grabación respecto de La 440, en semitonos (como tuning_offset de la herramienta)."""
    import librosa
    y, _ = librosa.load(str(audio), sr=SR, mono=True)
    return float(librosa.estimate_tuning(y=y, sr=SR, bins_per_octave=12))


def croma(audio: Path, n: int, desvio: float) -> tuple[np.ndarray, np.ndarray]:
    """Croma de n clases por octava, con la rejilla corrida según el desvío de afinación de la mezcla."""
    import librosa
    y, _ = librosa.load(str(audio), sr=SR, mono=True)
    C = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=HOP, n_chroma=n, bins_per_octave=3 * n, tuning=0.0,
                                   n_octaves=6, fmin=librosa.note_to_hz("C1") * 2 ** (desvio / 12))
    return C, librosa.frames_to_time(np.arange(C.shape[1]), sr=SR, hop_length=HOP)


def media(C, t, a, b):
    m = (t >= a) & (t < b)
    return C[:, m].mean(axis=1) if m.any() else np.zeros(C.shape[0])


def plantillas12() -> list[tuple[int, np.ndarray]]:
    out = []
    for r in range(12):
        for ints in ((0, 4, 7), (0, 3, 7), (0, 7)):
            v = np.zeros(12)
            v[[(r + i) % 12 for i in ints]] = 1
            out.append((r, (v - v.mean()) / v.std()))
    return out


def bootstrap(ok: dict[str, np.ndarray], w: np.ndarray, reps: int, rng) -> dict[str, tuple[float, float]]:
    """IC del 95 % de la media ponderada de cada serie, con bloques móviles de BLOQUE compases (mismos índices para todas)."""
    n = len(w)
    k = int(np.ceil(n / BLOQUE))
    starts = rng.integers(0, max(1, n - BLOQUE + 1), size=(reps, k))
    idx = (starts[:, :, None] + np.arange(BLOQUE)).reshape(reps, -1)[:, :n] % n
    W = w[idx]
    return {s: tuple(np.percentile(100 * (v[idx] * W).sum(1) / W.sum(1), [2.5, 97.5]).round(1)) for s, v in ok.items()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", type=Path, default=ROOT / "outputs" / "lineas_base.json")
    ap.add_argument("--reps", type=int, default=5000)
    a = ap.parse_args()
    rng = np.random.default_rng(0)
    P = plantillas12()
    res, replicas, replicas_F = {}, {}, {}
    for cancion, corrida in CONGELADAS.items():
        run = ROOT / "outputs" / corrida
        ev = json.loads((run / "evaluacion_armonia.json").read_text(encoding="utf-8"))
        tonica = NOTAS[ev["centro_partitura"]]
        filas = list(csv.DictReader((run / "evaluacion_armonia_por_compas.csv").open(encoding="utf-8")))
        mezcla = next(p for p in run.glob("*.mp3") if not p.stem.endswith(("_bass", "_guitar")))
        bajo = next(run.glob("*_bass.mp3"))
        d = afinacion(mezcla)
        Cm, tm = croma(mezcla, 12, d)
        Cb12, tb12 = croma(bajo, 12, d)
        Cb24, tb24 = croma(bajo, 24, d)
        w, ref, conf = [], [], []
        serie = {k: [] for k in ("herramienta", "tónica", "croma 12", "bajo 12", "bajo 24")}
        for f in filas:
            a0, b0 = float(f["inicio_s"]), float(f["fin_s"])
            r = int(f["ref_fundamental_pc24"])
            w.append(b0 - a0)
            conf.append(float(f["confianza"]) >= 0.5)
            serie["herramienta"].append(f["ok_fundamental"] == "True")
            serie["tónica"].append(r == tonica)
            c = media(Cm, tm, a0, b0)
            c = (c - c.mean()) / (c.std() + 1e-9)
            serie["croma 12"].append(2 * max(P, key=lambda p: float(p[1] @ c))[0] == r)
            serie["bajo 12"].append(2 * int(np.argmax(media(Cb12, tb12, a0, b0))) == r)
            serie["bajo 24"].append(int(np.argmax(media(Cb24, tb24, a0, b0))) == r)
        w = np.array(w)
        conf = np.array(conf)
        ok = {k: np.array(v, float) for k, v in serie.items()}
        acierto = {k: round(100 * float((v * w).sum() / w.sum()), 1) for k, v in ok.items()}
        acierto_conf = {k: round(100 * float((v * w)[conf].sum() / w[conf].sum()), 1) for k, v in ok.items()}
        ic = bootstrap(ok, w, a.reps, rng)
        dif = {k: ok["herramienta"] - v for k, v in ok.items() if k != "herramienta"}
        # IC pareado de la diferencia: mismos bloques
        n = len(w)
        kk = int(np.ceil(n / BLOQUE))
        starts = rng.integers(0, max(1, n - BLOQUE + 1), size=(a.reps, kk))
        idx = (starts[:, :, None] + np.arange(BLOQUE)).reshape(a.reps, -1)[:, :n] % n
        W = w[idx]
        ic_dif = {k: tuple(np.percentile(100 * (v[idx] * W).sum(1) / W.sum(1), [2.5, 97.5]).round(1)) for k, v in dif.items()}
        for k, v in ok.items():                                         # réplicas para la media del álbum
            replicas.setdefault(k, []).append(100 * (v[idx] * W).sum(1) / W.sum(1))
            cw = conf[idx] * W
            replicas.setdefault(k + " (confiables)", []).append(100 * (v[idx] * cw).sum(1) / np.maximum(cw.sum(1), 1e-9))
        ic_conf = {k: tuple(np.percentile(replicas[k + " (confiables)"][-1], [2.5, 97.5]).round(1)) for k in ok}
        # medida F por secciones
        sec = list(csv.DictReader((run / "evaluacion_melodia_por_seccion.csv").open(encoding="utf-8")))
        sec = [s for s in sec if s["notas"] and float(s["notas"]) > 0]
        nn = np.array([float(s["notas"]) for s in sec])
        F = {k: np.array([float(s[k]) if s[k] not in ("", "nan") else np.nan for s in sec]) for k in ("principal", "bajo")}
        ic_F = {}
        for k, v in F.items():
            m = ~np.isnan(v)
            j = rng.integers(0, m.sum(), size=(a.reps, m.sum()))
            vv, ww = v[m][j], nn[m][j]
            rep_F = (vv * ww).sum(1) / ww.sum(1)
            ic_F[k] = tuple(np.percentile(rep_F, [2.5, 97.5]).round(1))
            replicas_F.setdefault(k, []).append(rep_F - rep_F.mean() + json.loads((run / "evaluacion_melodia.json").read_text(encoding="utf-8"))[k])
        mel = json.loads((run / "evaluacion_melodia.json").read_text(encoding="utf-8"))
        res[cancion] = dict(corrida=corrida, desvio_semitonos=round(d, 3), compases=len(filas), compases_confiables=int(conf.sum()), centro=ev["centro_partitura"],
                            acierto=acierto, acierto_confiables=acierto_conf, ic95=ic, ic95_confiables=ic_conf, ic95_diferencia=ic_dif,
                            melodia=round(mel["principal"], 1), bajo_F=round(mel["bajo"], 1), secciones=len(sec), ic95_F=ic_F)
        print(f"{cancion}: {len(filas)} compases | " + " · ".join(f"{k} {acierto[k]} [{ic[k][0]}, {ic[k][1]}]" for k in acierto)
              + f" | confiables: " + " · ".join(f"{k} {v}" for k, v in acierto_conf.items())
              + f" | herr−tónica {ic_dif['tónica']} | melodía {res[cancion]['melodia']} {ic_F['principal']} bajo {res[cancion]['bajo_F']} {ic_F['bajo']}")
    medias = {}
    for k, v in replicas.items():
        R = np.mean(v, axis=0)
        base = k.replace(" (confiables)", "")
        clave = "acierto_confiables" if "(confiables)" in k else "acierto"
        medias[k] = dict(media=round(float(np.mean([res[c][clave][base] for c in res])), 1),
                         ic95=tuple(np.percentile(R, [2.5, 97.5]).round(1)))
    for k in [k for k in replicas if k != "herramienta" and "confiables" not in k]:
        D = np.mean(replicas["herramienta"], axis=0) - np.mean(replicas[k], axis=0)
        obs = np.mean([res[c]["acierto"]["herramienta"] - res[c]["acierto"][k] for c in res])   # la observada, no la media de las réplicas
        medias[f"herramienta − {k}"] = dict(media=round(float(obs) + 1e-9, 1), ic95=tuple(np.percentile(D, [2.5, 97.5]).round(1)))
    for k, v in replicas_F.items():                                     # F: réplicas centradas en la F global de cada canción
        medias[f"F {k}"] = dict(media=round(float(np.mean([res[c]["melodia" if k == "principal" else "bajo_F"] for c in res])), 1),
                                ic95=tuple(np.percentile(np.mean(v, axis=0), [2.5, 97.5]).round(1)))
    res["media del álbum"] = medias
    for k, v in medias.items():
        print(f"media {k}: {v['media']} {v['ic95']}")
    a.salida.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"→ {a.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
