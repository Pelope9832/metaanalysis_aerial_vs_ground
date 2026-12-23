"""Escenarios de codificacion, comparacion aereo/terrestre, asociaciones, multiverso e influencia por articulo.
Uso: python3 -I src/scenarios.py <out_dir>
"""
import sys, os, itertools, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import numpy as np, pandas as pd
from scipy import stats
import stats_util as su
import doubts

out = sys.argv[1]
raw = pd.read_csv(os.path.join(out, "tabla_canonica.csv"))
M = ["M1", "M2", "M3", "M4"]
MN = {"M1": "Apariencia", "M2": "Geometría", "M3": "Propioceptivo", "M4": "Incertidumbre"}


from scenarios_lib import apply, outcome_vec, counts
import scenarios_lib as sl


def base():
    return sl.base(raw)


def changes(levels, kinds=("M1", "M2", "M3", "M4", "aer", "terr")):
    return [(n, v, to) for n, v, to, lv, _ in doubts.D if lv in levels and v in kinds]


def excluded(levels):
    return [n for n, v, to, lv, _ in doubts.D if v == "excl" and lv in levels]


def low_alt(levels):
    return [n for n, v, to, lv, _ in doubts.D if v == "baja" and lv in levels]


def collapse_clusters(df):
    """Una fila por linea de investigacion: OR de metodos y de path; perspectiva y terreno del primer articulo."""
    df = df.copy(); drop = []
    for name, ns in doubts.CLUSTERS.items():
        sub = df[df.n.isin(ns)]
        if len(sub) < 2:
            continue
        first = sub.index[0]
        for c in M + ["path"]:
            df.loc[first, c] = int(sub[c].max())
        df.loc[first, "etiqueta"] = name
        drop += list(sub.index[1:])
    return df.drop(index=drop)


B0 = base()
A_ch = changes(("A",))
AB_ch = changes(("A", "B"))
SC = {}
SC["E0 Notebook actual"] = B0
SC["E1 Fig. 5 (Hoja 3)"] = apply(B0, [(3, "aer", 0), (32, "aer", 0)])
SC["E2 Tabla 7"] = apply(B0, [(29, "aer", 0), (32, "aer", 0), (32, "M2", 0)])
SC["E3 Correcciones A"] = apply(B0, A_ch)
SC["E4 A + altura"] = apply(SC["E3 Correcciones A"], [(n, "aer", 0) for n in low_alt(("A", "B"))])
SC["E5 A + B"] = apply(B0, AB_ch)
SC["E6 A + B + altura"] = apply(SC["E5 A + B"], [(n, "aer", 0) for n in low_alt(("A", "B"))])
e3 = SC["E3 Correcciones A"]
SC["E7 A, sin exclusiones dudosas"] = e3[~e3.n.isin(excluded(("A", "B")))]
SC["E8 A, una fila por línea"] = collapse_clusters(e3)
SC["E9 A + B, sin exclusiones, una fila por línea"] = collapse_clusters(SC["E5 A + B"][~SC["E5 A + B"].n.isin(excluded(("A", "B")))])

OUTC = ["M1", "M2", "M3", "M4", "k2", "M1yM2", "soloM1", "soloM2", "path", "off", "out", "uns"]
OUTN = {"M1": "Apariencia", "M2": "Geometría", "M3": "Propioceptivo", "M4": "Incertidumbre", "k2": "2 o más métodos",
        "M1yM2": "Apariencia y geometría", "soloM1": "Apariencia sin geometría", "soloM2": "Geometría sin apariencia",
        "path": "Incluye planificación de ruta", "off": "Entorno off-road", "out": "Entorno outdoor", "uns": "Entorno unstructured"}


def persp_table(df, full=True):
    rows = []
    for o in OUTC:
        k1, n1, k2, n2 = counts(df, o)
        if n1 == 0 or n2 == 0:
            continue
        r = su.compare(k1, n1, k2, n2, bayes=full, boschloo=full)
        r["resultado"] = o
        rows.append(r)
    return pd.DataFrame(rows)


PAIRS = [(a, b) for a, b in itertools.combinations(M, 2)] + [(m, t) for m in M for t in ("off", "uns", "out")]


def assoc_table(df, none_mode="cero"):
    """none_mode: 'cero' = sin dato cuenta como 0 en las tres dummies (como el notebook); 'excluir' = fuera."""
    rows = []
    for sub_name, sub in (("todos", df), ("aéreos", df[df.aer == 1]), ("terrestres", df[df.aer == 0])):
        fam = []
        for a, b in PAIRS:
            s = sub
            if b in ("off", "uns", "out") and none_mode == "excluir":
                s = sub[sub.terr != "none"]
            x = s[a].values
            y = s[b].values if b in M else (s.terr == b).astype(int).values
            r = su.assoc(x, y); r.update({"subconjunto": sub_name, "par": f"{a}-{b}"}); fam.append(r)
        ps = [r["fisher_p"] for r in fam]
        for r, q, h in zip(fam, su.bh(ps), su.holm(ps)):
            r["fisher_bh"] = q; r["fisher_holm"] = h
        rows += fam
    return pd.DataFrame(rows)


# ---------- 1. Escenarios nombrados ----------
allp, alla = [], []
for name, df in SC.items():
    t = persp_table(df); t.insert(0, "escenario", name); allp.append(t)
    a = assoc_table(df, "cero"); a.insert(0, "escenario", name); a.insert(1, "sin_dato", "cero"); alla.append(a)
    a = assoc_table(df, "excluir"); a.insert(0, "escenario", name); a.insert(1, "sin_dato", "excluir"); alla.append(a)
P = pd.concat(allp, ignore_index=True)
for c in ("ic80", "ic90", "ic95", "cri90"):
    P[c + "_inf"] = P[c].map(lambda x: x[0]); P[c + "_sup"] = P[c].map(lambda x: x[1]); P = P.drop(columns=c)
P.to_csv(os.path.join(out, "escenarios_perspectiva.csv"), index=False)
A = pd.concat(alla, ignore_index=True)
A["phi_ic90_inf"] = A.phi_ic90.map(lambda x: x[0] if isinstance(x, tuple) else np.nan)
A["phi_ic90_sup"] = A.phi_ic90.map(lambda x: x[1] if isinstance(x, tuple) else np.nan)
A = A.drop(columns="phi_ic90")
A.to_csv(os.path.join(out, "escenarios_asociacion.csv"), index=False)

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 400)
print("=== Tamaño de grupos por escenario")
for name, df in SC.items():
    print(f"  {name}: n={len(df)}, aéreos={int(df.aer.sum())}, terrestres={int((df.aer == 0).sum())}, terreno={df.terr.value_counts().to_dict()}")
print("\n=== Comparación aéreo/terrestre por escenario (dif en puntos; p de Fisher)")
piv = P.assign(txt=P.apply(lambda r: f"{r.k1}/{r.n1} v {r.k2}/{r.n2} d={100 * r.dif:+.0f} p={r.fisher_p:.3f}", axis=1)).pivot(index="resultado", columns="escenario", values="txt").loc[OUTC]
for col in piv.columns:
    print("\n--", col); print(piv[col].to_string())

# ---------- 2. Terreno sin dato e indoor ----------
print("\n=== Tratamiento de '-' (Guastella 2019, 2017b) e indoor (Kiran) sobre E0 y E3: asociaciones metodo-entorno, todos")
rows = []
for bname in ("E0 Notebook actual", "E3 Correcciones A"):
    b = SC[bname]
    variants = {
        "sin dato = 0 (notebook)": (b, "cero"),
        "excluidos (n=60)": (b, "excluir"),
        "'-' -> unstructured; indoor excluido": (apply(b, [(7, "terr", "uns"), (9, "terr", "uns")]), "excluir"),
        "'-' -> outdoor; indoor excluido": (apply(b, [(7, "terr", "out"), (9, "terr", "out")]), "excluir"),
        "'-' -> off-road; indoor excluido": (apply(b, [(7, "terr", "off"), (9, "terr", "off")]), "excluir"),
        "'-' -> unstructured; indoor -> outdoor": (apply(b, [(7, "terr", "uns"), (9, "terr", "uns"), (51, "terr", "out")]), "excluir"),
        "'-' -> outdoor; indoor -> outdoor": (apply(b, [(7, "terr", "out"), (9, "terr", "out"), (51, "terr", "out")]), "excluir"),
    }
    for vname, (d, mode) in variants.items():
        t = assoc_table(d, mode); t = t[t.subconjunto.isin(["todos", "aéreos"])]
        for _, r in t.iterrows():
            rows.append({"base": bname, "variante": vname, "subconjunto": r.subconjunto, "par": r.par, "n": r.n, "phi": r.phi, "fisher_p": r.fisher_p, "fisher_bh": r.fisher_bh})
T = pd.DataFrame(rows); T.to_csv(os.path.join(out, "escenarios_sin_dato.csv"), index=False)
key = ["M1-M2", "M2-off", "M2-out", "M1-uns", "M1-out", "M1-off", "M2-uns"]
for sub in ("todos", "aéreos"):
    tt = T[(T.subconjunto == sub) & T.par.isin(key)]
    print("\n--", sub)
    print(tt.assign(txt=tt.apply(lambda r: f"{r.phi:+.2f} (p={r.fisher_p:.3f})", axis=1)).pivot(index=["base", "variante"], columns="par", values="txt")[key].to_string())

# ---------- 3. Fusiones de entorno ----------
print("\n=== Fusiones de entorno (E0 y E3, sin dato excluido): geometría y apariencia frente al entorno fusionado; y perspectiva")
rows = []
for bname in ("E0 Notebook actual", "E3 Correcciones A"):
    d = SC[bname]; d = d[d.terr != "none"]
    for fname, grp in (("off-road + unstructured frente a outdoor", ["off", "uns"]), ("unstructured + outdoor frente a off-road", ["uns", "out"]), ("unstructured solo frente al resto", ["uns"])):
        y = d.terr.isin(grp).astype(int).values
        for m in ("M1", "M2"):
            for sub_name, mask in (("todos", np.ones(len(d), bool)), ("aéreos", d.aer.values == 1), ("terrestres", d.aer.values == 0)):
                r = su.assoc(d[m].values[mask], y[mask])
                rows.append({"base": bname, "fusion": fname, "var": m, "subconjunto": sub_name, **{k: r[k] for k in ("n", "phi", "fisher_p", "emin")}})
        a, g = d.aer.values == 1, d.aer.values == 0
        c = su.compare(int(y[a].sum()), int(a.sum()), int(y[g].sum()), int(g.sum()), bayes=False, boschloo=False)
        rows.append({"base": bname, "fusion": fname, "var": "perspectiva", "subconjunto": "aéreo v terrestre", "n": len(d), "phi": c["phi"], "fisher_p": c["fisher_p"], "emin": np.nan, "dif": c["dif"], "p1": c["p1"], "p2": c["p2"]})
F = pd.DataFrame(rows); F.to_csv(os.path.join(out, "escenarios_fusion.csv"), index=False)
print(F.round(3).to_string(index=False))

# ---------- 4. Multiverso sobre la definición de aéreo ----------
U = [3, 25, 29, 30, 32, 35, 49, 4, 15, 33, 52, 51]
print("\n=== Multiverso: 2^12 combinaciones de perspectiva para", U)
rows = []
for bname in ("E0 Notebook actual", "E3 Correcciones A", "E5 A + B"):
    b = SC[bname].copy().reset_index(drop=True)
    idx = [int(b.index[b.n == n][0]) for n in U]
    vecs = {o: outcome_vec(b, o) for o in OUTC}
    aer0 = b.aer.values.copy()
    res = {o: [] for o in OUTC}; sizes = []
    for combo in itertools.product((0, 1), repeat=len(U)):
        aer = aer0.copy(); aer[idx] = combo
        sizes.append(int(aer.sum()))
        for o in OUTC:
            v, ok = vecs[o]
            a = (aer == 1) & ok; g = (aer == 0) & ok
            k1, n1, k2, n2 = int(v[a].sum()), int(a.sum()), int(v[g].sum()), int(g.sum())
            p = stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]
            res[o].append((k1 / n1 - k2 / n2, p))
    for o in OUTC:
        arr = np.array(res[o])
        rows.append({"base": bname, "resultado": o, "dif_min": arr[:, 0].min(), "dif_mediana": np.median(arr[:, 0]), "dif_max": arr[:, 0].max(),
                     "p_min": arr[:, 1].min(), "p_mediana": np.median(arr[:, 1]), "frac_p_lt_010": float((arr[:, 1] < 0.10).mean()), "frac_p_lt_005": float((arr[:, 1] < 0.05).mean()),
                     "frac_dif_pos": float((arr[:, 0] > 0).mean()), "aereos_min": min(sizes), "aereos_max": max(sizes)})
MV = pd.DataFrame(rows); MV.to_csv(os.path.join(out, "multiverso_perspectiva.csv"), index=False)
print(MV.round(3).to_string(index=False))

# ---------- 5. Influencia: cambiar una celda de un artículo ----------
def key_tests(df):
    r = {}
    for o in OUTC:
        k1, n1, k2, n2 = counts(df, o)
        r["persp:" + o] = stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1] if n1 and n2 else np.nan
    for sub_name, sub in (("todos", df), ("aéreos", df[df.aer == 1])):
        for a, b in PAIRS:
            x = sub[a].values; y = sub[b].values if b in M else (sub.terr == b).astype(int).values
            r[f"asoc[{sub_name}]:{a}-{b}"] = su.assoc(x, y)["fisher_p"]
    return r


rows = []
for bname in ("E0 Notebook actual", "E3 Correcciones A"):
    b = SC[bname]; k0 = key_tests(b)
    for _, art in b.iterrows():
        alts = [(v, 1 - int(art[v])) for v in M + ["aer"]] + [("terr", t) for t in ("off", "uns", "out") if t != art.terr]
        for var, to in alts:
            k1 = key_tests(apply(b, [(art.n, var, to)]))
            for test, p0 in k0.items():
                p1 = k1[test]
                if np.isnan(p0) or np.isnan(p1):
                    continue
                if (p0 < 0.10) != (p1 < 0.10):
                    rows.append({"base": bname, "n": int(art.n), "etiqueta": art.etiqueta, "celda": var, "de": art[var], "a": to, "test": test, "p_antes": p0, "p_despues": p1,
                                 "efecto": "pasa a significativo" if p1 < 0.10 else "deja de ser significativo"})
INF = pd.DataFrame(rows); INF.to_csv(os.path.join(out, "influencia_una_celda.csv"), index=False)
print("\n=== Influencia: cambios de UNA celda que cruzan p=0,10 (Fisher)")
for bname in ("E0 Notebook actual", "E3 Correcciones A"):
    s = INF[INF.base == bname]
    print(f"\n-- {bname}: {len(s)} cruces; artículos implicados: {s.n.nunique()}")
    print("   tests significativos de partida:", {k: round(v, 3) for k, v in key_tests(SC[bname]).items() if v < 0.10})
    print(s.groupby("test").size().sort_values(ascending=False).to_string())
    pp = s[s.test.str.startswith("persp:")]
    print("   cruces en tests de perspectiva:"); print(pp[["n", "etiqueta", "celda", "de", "a", "test", "p_antes", "p_despues"]].round(3).to_string(index=False))

# ---------- 6. Punto de inflexión: cuántas celdas hay que cambiar para llegar a p<0,10 ----------
print("\n=== Punto de inflexión por resultado (mínimo de artículos a recodificar, en un solo grupo, para p<0,10)")
rows = []
for bname in ("E0 Notebook actual", "E3 Correcciones A"):
    b = SC[bname]
    for o in OUTC:
        k1, n1, k2, n2 = counts(b, o)
        best = {}
        for label, f in (("terrestres 0->1", lambda j: (k1, k2 + j)), ("terrestres 1->0", lambda j: (k1, k2 - j)), ("aéreos 0->1", lambda j: (k1 + j, k2)), ("aéreos 1->0", lambda j: (k1 - j, k2))):
            for j in range(1, 40):
                a1, a2 = f(j)
                if not (0 <= a1 <= n1 and 0 <= a2 <= n2):
                    break
                if stats.fisher_exact([[a1, n1 - a1], [a2, n2 - a2]])[1] < 0.10:
                    best[label] = j; break
        rows.append({"base": bname, "resultado": o, "aereo": f"{k1}/{n1}", "terrestre": f"{k2}/{n2}", **best})
TP = pd.DataFrame(rows); TP.to_csv(os.path.join(out, "punto_inflexion.csv"), index=False)
print(TP.to_string(index=False))

json.dump({"A_changes": A_ch, "AB_changes": AB_ch, "excl_A": excluded(("A",)), "excl_AB": excluded(("A", "B")), "baja": low_alt(("A", "B"))}, open(os.path.join(out, "cambios_aplicados.json"), "w"), ensure_ascii=False, indent=1, default=str)
for name, df in SC.items():
    df.to_csv(os.path.join(out, "esc_" + name.split()[0] + ".csv"), index=False)
