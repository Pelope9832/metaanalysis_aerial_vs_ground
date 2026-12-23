"""Potencia, diferencia minima detectable y tamano de muestra terrestre.
Uso: python3 -I src/power.py <out_dir>
"""
import sys, os, math
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import numpy as np, pandas as pd
from scipy import stats
from scipy.stats import binom
import stats_util as su

out = sys.argv[1]
N1 = 42  # aereos (fijo)
grid = [21, 30, 40, 50, 60, 80, 100, 150, 300]

print("=== 1. Diferencia mínima detectable (potencia 80 %, bilateral) con 42 aéreos fijos, proporción base 65 %")
rows = []
for n2 in grid + [10 ** 6]:
    r = {"terrestres": n2 if n2 < 10 ** 6 else "infinito"}
    for alpha in (0.10, 0.05):
        m = su.mde(0.65, N1, n2, alpha=alpha)
        r[f"MDE abajo a={alpha}"] = round(100 * m["abajo"], 1); r[f"MDE arriba a={alpha}"] = round(100 * m["arriba"], 1)
    rows.append(r)
T1 = pd.DataFrame(rows); print(T1.to_string(index=False)); T1.to_csv(os.path.join(out, "potencia_mde.csv"), index=False)

print("\n=== 2. Potencia exacta (Fisher, alfa 0,10) para diferencias concretas")
rows = []
cases = [("Apariencia 62 % v 67 % (observado E3)", 0.62, 0.67), ("Diferencia de 15 puntos (60 v 75)", 0.60, 0.75), ("Diferencia de 20 puntos (55 v 75)", 0.55, 0.75),
         ("Diferencia de 25 puntos (50 v 75)", 0.50, 0.75), ("Off-road 44 % v 76 % (observado E3)", 0.44, 0.76), ("Ruta 64 % v 43 % (observado)", 0.64, 0.43)]
for name, p1, p2 in cases:
    r = {"caso": name}
    for n2 in (21, 40, 60, 100):
        r[f"n2={n2}"] = round(su.exact_power_fisher(p1, p2, N1, n2, 0.10), 2)
    rows.append(r)
T2 = pd.DataFrame(rows); print(T2.to_string(index=False)); T2.to_csv(os.path.join(out, "potencia_casos.csv"), index=False)

print("\n=== 3. Equivalencia: probabilidad de concluir |dif| < margen (IC 80 % de Newcombe dentro de +-margen; alfa 0,10) si la diferencia real es 0")
def prob_equiv(p, n1, n2, margin, conf=0.80):
    pm1 = binom.pmf(np.arange(n1 + 1), n1, p); pm2 = binom.pmf(np.arange(n2 + 1), n2, p); tot = 0.0
    for k1 in range(n1 + 1):
        if pm1[k1] < 1e-7:
            continue
        for k2 in range(n2 + 1):
            w = pm1[k1] * pm2[k2]
            if w < 1e-9:
                continue
            lo, hi = su.newcombe(k1, n1, k2, n2, conf)
            if lo > -margin and hi < margin:
                tot += w
    return tot
rows = []
for p in (0.65, 0.20):
    for margin in (0.15, 0.20, 0.25, 0.30):
        r = {"proporción real": p, "margen": int(margin * 100)}
        for n2 in (21, 40, 60, 100, 300):
            r[f"n2={n2}"] = round(prob_equiv(p, N1, n2, margin), 2)
        rows.append(r)
T3 = pd.DataFrame(rows); print(T3.to_string(index=False)); T3.to_csv(os.path.join(out, "potencia_equivalencia.csv"), index=False)

print("\n=== 4. Semiamplitud esperada del IC 90 % de la diferencia (p=0,65 en ambos grupos)")
rows = []
for n2 in grid:
    k1 = round(0.65 * N1); k2 = round(0.65 * n2); lo, hi = su.newcombe(k1, N1, k2, n2, 0.90); lo8, hi8 = su.newcombe(k1, N1, k2, n2, 0.80)
    rows.append({"terrestres": n2, "IC90 semiamplitud": round(100 * (hi - lo) / 2, 1), "IC80 semiamplitud": round(100 * (hi8 - lo8) / 2, 1)})
T4 = pd.DataFrame(rows); print(T4.to_string(index=False)); T4.to_csv(os.path.join(out, "potencia_ic.csv"), index=False)

print("\n=== 5. Si se ampliaran también los aéreos (grupos iguales): MDE a alfa 0,10")
for n in (42, 60, 80, 100, 150, 200):
    m = su.mde(0.65, n, n, alpha=0.10); print(f"  n por grupo={n}: MDE abajo={100 * m['abajo']:.1f}, arriba={100 * m['arriba']:.1f}")
