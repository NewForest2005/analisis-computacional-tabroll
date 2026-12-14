"""Copia a docs/escrito/figuras/ las figuras del escrito desde las corridas de outputs/, recortadas al dibujo.

Uso:
    python scripts/escrito/preparar_figuras.py --clave outputs/graficas_clave_<fecha> \
        --completas outputs/graficas_completas_<fecha> --haba outputs/graficas_haba_<fecha> \
        [--cuaderno outputs/_notacion]
    python scripts/escrito/limpiar_figuras.py        # quita títulos y notas → docs/escrito/figuras/limpias/

- --clave: `make graficas-diapositivas` (matriz y mapa de verosimilitud, cuartos de tono, ciclos, bloques, álbum).
- --completas: `make graficas` (pruebas con reglas, tarjetas, radar rítmico, repertorios, equivalencias entre EDO);
  las tarjetas, en dos figuras de tres medidas: comparar_tarjetas.py … --medidas 1,2,3 y --medidas 4,5,6.
- --haba: figuras del desplazamiento de campos y de bucle contra compás, con las mismas corridas que la tabla del
  escrito (la de Sarniezz del 13 de noviembre: el modelo nulo de campos_haba depende del orden de las corridas).
- --cuaderno: carpeta base de corridas del cuaderno (por defecto outputs/) para el tabroll, el mapa de ciclos, el
  círculo armónico y los patrones de ciclo; las tarjetas y tiras de ciclos salen de las corridas finales.
Las figuras de la primera versión (radares de estilo del 15 de noviembre) no se tocan: el código actual dibuja la
versión corregida. Después de copiar, limpiar_figuras.py quita títulos, subtítulos y notas, que van en las leyendas.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

D = Path("docs/escrito/figuras")
FINALES = {"sarniezz": "2026-11-21_131354_angine_de_poitrine_sarniezz_audio_offici_demucs",
           "mata_zyklek": "2026-11-13_114526_angine_de_poitrine_mata_zyklek_audio_off_cache",
           "fabienk": "2026-11-13_114938_fabienk_official_audio_cache",
           "utzp": "2026-11-13_115440_angine_de_poitrine_utzp_audio_officiel_cache",
           "yor_zarad": "2026-11-13_091146_angine_de_poitrine_yor_zarad_audio_offic_repro",
           "angor": "2026-11-16_140013_angor"}
CLAVE_CUADERNO = {"sarniezz": "sarniezz", "mata_zyklek": "mata_zyklek", "fabienk": "fabienk", "utzp": "utzp",
                  "yor_zarad": "yor_zarad", "angor": "angor"}
PAGINAS = {"angor": 15, "fabienk": 19, "mata_zyklek": 13, "sarniezz": 13, "utzp": 20, "yor_zarad": 15}


def tinta(a):
    bg = a[2, 2].astype(int)
    return np.abs(a.astype(int) - bg).sum(2) > 30


def recortar(src: Path, dst: Path, pad: int = 30) -> None:
    im = Image.open(src).convert("RGB")
    a = np.asarray(im)
    m = tinta(a)
    ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    caja = (max(xs[0] - pad, 0), max(ys[0] - pad, 0), min(xs[-1] + pad, a.shape[1]), min(ys[-1] + pad, a.shape[0]))
    im.crop(caja).save(dst)
    print(f"{dst.name:38} ← {src}")


def partir(nombre: str, n: int = 2) -> None:
    """Parte una figura alta en n trozos. Cada corte va en el centro de un hueco en blanco entre filas de gráficas: de
    los huecos cercanos al corte parejo (±1/6 del alto), uno de los más largos, para no separar un título de su gráfica."""
    im = Image.open(D / f"{nombre}.png")
    a = np.asarray(im)
    llena = tinta(a).any(1)
    H = a.shape[0]
    huecos, s = [], None
    for y, v in enumerate(llena):
        if not v and s is None:
            s = y
        elif v and s is not None:
            huecos.append((s, y))
            s = None
    cortes = [0]
    for k in range(1, n):
        objetivo = H * k // n
        cerca = [(b0, b1) for b0, b1 in huecos if abs((b0 + b1) // 2 - objetivo) <= H // 6]
        largo = max(b1 - b0 for b0, b1 in cerca)
        b0, b1 = min((h for h in cerca if h[1] - h[0] >= 0.8 * largo), key=lambda h: abs((h[0] + h[1]) // 2 - objetivo))
        cortes.append((b0 + b1) // 2)
    cortes.append(H)
    for i in range(n):
        im.crop((0, cortes[i], a.shape[1], cortes[i + 1])).save(D / f"{nombre}_{i + 1}.png")


def harmony(run: Path) -> Path:
    return next((run / "harmony_outputs").iterdir())


def corrida_cuaderno(base: Path, clave: str) -> Path:
    """La corrida más reciente de la canción en `base` (sin las de BS-RoFormer)."""
    corridas = sorted(p for p in base.iterdir() if p.is_dir() and clave in p.name.lower() and "roformer" not in p.name
                      and (p / "harmony_outputs").exists())
    if not corridas:
        raise SystemExit(f"No hay corridas de {clave} en {base}")
    return corridas[-1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clave", type=Path, required=True)
    ap.add_argument("--completas", type=Path, required=True)
    ap.add_argument("--haba", type=Path, required=True)
    ap.add_argument("--cuaderno", type=Path, default=Path("outputs"))
    a = ap.parse_args()
    G, C, H, O = a.clave, a.completas, a.haba, Path("outputs")
    pares = {
        "g_verosimilitud_matriz.png": G / "verosimilitud_matriz.png",
        "g_verosimilitud_mapa.png": G / "verosimilitud_mapa.png",
        "g_matriz_rock_pop.png": G / "diapositivas" / "1a_armonia_matriz_rock_pop.png",
        # --escrito: las figuras de 36 filas salen en dos mitades completas (encabezados, eje y clave en cada una)
        "g_distancias_estilos_a.png": C / "pruebas_de_estilo_distancias_1.png",
        "g_distancias_estilos_b.png": C / "pruebas_de_estilo_distancias_2.png",
        "g_veredictos_estilos_1.png": C / "pruebas_de_estilo_veredictos_1.png",
        "g_veredictos_estilos_2.png": C / "pruebas_de_estilo_veredictos_2.png",
        "g_microtonal_uso_a.png": G / "microtonal_uso_1.png",
        "g_microtonal_uso_b.png": G / "microtonal_uso_2.png",
        "g_microtonal_escalas.png": G / "microtonal_escalas.png",
        "g_circulo_haba.png": G / "figuras_album_c_circulo_haba.png",
        "g_campos_tiempo.png": H / "figuras_album_d_campos_tiempo.png",
        "g_campos_resumen.png": H / "figuras_album_e_campos_resumen.png",
        "bucle_compas.png": H / "figuras_album_f_bucle_compas.png",
        "g_equivalencias_edo.png": C / "equivalencias_edo.png",
        "g_ciclos_metricos.png": G / "ciclos_metricos.png",
        "g_radar_ritmico.png": C / "radar_ritmico_comparado.png",
        "g_bloques.png": G / "bloques_bloques.png",
        "g_bloques_sintesis.png": G / "bloques_sintesis.png",
        "g_clasificacion.png": G / "figuras_album_a_clasificacion.png",
        "g_clasificacion_detalle.png": G / "diapositivas" / "3b_sintesis_clasificacion_mapa.png",
        "g_perfil.png": G / "figuras_album_b_perfil.png",
        "g_tarjetas_1.png": C / "comparacion_tarjetas_1.png",      # comparar_tarjetas.py --medidas 1,2,3
        "g_tarjetas_2.png": C / "comparacion_tarjetas_2.png",      # --medidas 4,5,6
        "g_comparar_kg.png": C / "comparar_king_gizzard.png",
        "g_comparar_zappa.png": C / "comparar_zappa.png",
        "g_comparar_kc.png": C / "comparar_king_crimson.png",
        "g_comparar_gg.png": C / "comparar_gentle_giant.png",
    }
    for s, run in FINALES.items():
        for k in ("tarjeta", "tira_de_ciclos"):
            pares[f"{s}_{k}.png"] = O / run / f"{k}.png"
        h = harmony(corrida_cuaderno(a.cuaderno, CLAVE_CUADERNO[s]))
        pares[f"{s}_tabroll24.png"] = h / f"tabroll24_p{PAGINAS[s]:02d}.png"
        pares[f"{s}_mapa_ciclos.png"] = h / "mapa_ciclos.png"
        if s == "sarniezz":                                  # figura de la armonía en el tabroll (sección 5.6.7)
            pares["g_tabroll_armonia_sarniezz.png"] = h / "tabroll24_p08.png"
        if s == "mata_zyklek":
            pares["g_ciclo_aguda_mata.png"] = h / "ciclo_aguda_A.png"
            pares["g_ciclo_grave_mata.png"] = h / "ciclo_grave_A.png"
    faltan = [str(s) for s in pares.values() if not s.exists()]
    if faltan:
        raise SystemExit("Faltan:\n  " + "\n  ".join(faltan))
    D.mkdir(parents=True, exist_ok=True)
    for d, s in pares.items():
        recortar(s, D / d)
    # Los círculos se redibujan desde circulo.json sin la clave de colores, que el escrito pone en la leyenda.
    import json
    import sys
    sys.path.insert(0, "src")
    from tabroll.cells.draw_harmony_circle import draw_harmony_circle
    for s in FINALES:
        run = corrida_cuaderno(a.cuaderno, CLAVE_CUADERNO[s])
        circulo = json.loads((run / "circulo.json").read_text(encoding="utf-8"))
        draw_harmony_circle(circulo, D / f"{s}_circulo_armonico.png", clave=False)
        print(f"{s}_circulo_armonico.png{'':13} ← {run / 'circulo.json'} (sin clave)")
    partir("g_microtonal_escalas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
