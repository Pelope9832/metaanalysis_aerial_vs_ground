"""Analisis detallado sobre E0 (notebook) y E3 (correcciones A): comparacion por perspectiva, entorno, anio, topic,
estratificado, interaccion, perfil de combinacion, dependencia de cada correccion y comprobacion de cifras del manuscrito.
Uso: python3 -I src/detail.py <out_dir>
"""
import sys, os, itertools, math
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import numpy as np, pandas as pd
from scipy import stats
import stats_util as su
import doubts

out = sys.argv[1]
M = ["M1", "M2", "M3", "M4"]
E = {k: pd.read_csv(os.path.join(out, f"esc_{k}.csv")) for k in ["E0", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9"]}
P = pd.read_csv(os.path.join(out, "escenarios_perspectiva.csv"))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 400)
pct = lambda x: f"{100 * x:.0f}"

print("=== 1. Tabla completa aéreo v terrestre (E0 y E3)")
for sc in ("E0 Notebook actual", "E3 Correcciones A"):
    t = P[P.escenario == sc]
    print("\n--", sc)
    for _, r in t.iterrows():
        print(f"{r.resultado:8s} {r.k1:>2}/{r.n1} ({pct(r.p1)}%) v {r.k2:>2}/{r.n2} ({pct(r.p2)}%) dif={100 * r.dif:+5.1f} "
              f"IC90=[{100 * r.ic90_inf:+.0f},{100 * r.ic90_sup:+.0f}] IC95=[{100 * r.ic95_inf:+.0f},{100 * r.ic95_sup:+.0f}] IC80=[{100 * r.ic80_inf:+.0f},{100 * r.ic80_sup:+.0f}] "
              f"Fisher={r.fisher_p:.3f} Boschloo={r.boschloo_p:.3f} phi={r.phi:+.2f} margen_eq(a=.10)={100 * r.margen_eq_a10:.0f} margen_eq(a=.05)={100 * r.margen_eq_a05:.0f} "
              f"BF01={r.bf01:.2f} P(|d|<15)={r.P_abs_lt_15:.2f} P(|d|<20)={r.P_abs_lt_20:.2f} P(|d|<25)={r.P_abs_lt_25:.2f} P(|d|<30)={r.P_abs_lt_30:.2f} P(d>0)={r.P_gt_0:.3f}")

print("\n=== 2. Rango entre los 10 escenarios (E0-E9) por resultado")
g = P.groupby("resultado")
rng = pd.DataFrame({"dif_min": g.dif.min() * 100, "dif_max": g.dif.max() * 100, "p_min": g.fisher_p.min(), "p_max": g.fisher_p.max(),
                    "n_p_lt_010": g.fisher_p.apply(lambda s: int((s < 0.10).sum())), "margen_eq_a10_max": g.margen_eq_a10.max() * 100,
                    "bf01_min": g.bf01.min(), "bf01_max": g.bf01.max(), "P_d_gt0_min": g.P_gt_0.min(), "P_d_gt0_max": g.P_gt_0.max(),
                    "P_abs_lt_25_min": g.P_abs_lt_25.min()})
print(rng.round(3).to_string())
rng.to_csv(os.path.join(out, "rango_escenarios.csv"))

print("\n=== 3. Corrección por comparaciones múltiples en la familia de perspectiva (métodos + ruta + entorno)")
fam = ["M1", "M2", "M3", "M4", "k2", "path", "off", "out", "uns"]
for sc in ("E0 Notebook actual", "E3 Correcciones A", "E7 A, sin exclusiones dudosas", "E8 A, una fila por línea"):
    t = P[(P.escenario == sc) & P.resultado.isin(fam)].set_index("resultado").loc[fam]
    print("--", sc, {k: (round(p, 3), round(q, 3)) for k, p, q in zip(fam, t.fisher_p, su.bh(t.fisher_p.values))})

print("\n=== 4. Año, dominio y tipo de combinación por perspectiva")
for k in ("E0", "E3"):
    d = E[k]; a, gdf = d[d.aer == 1], d[d.aer == 0]
    u = stats.mannwhitneyu(a.anio, gdf.anio, alternative="two-sided")
    print(f"-- {k}: año mediana aéreo={a.anio.median():.0f} (IQR {a.anio.quantile(.25):.0f}-{a.anio.quantile(.75):.0f}), terrestre={gdf.anio.median():.0f} (IQR {gdf.anio.quantile(.25):.0f}-{gdf.anio.quantile(.75):.0f}); Mann-Whitney p={u.pvalue:.3f}")
    r20 = su.compare(int((a.anio >= 2022).sum()), len(a), int((gdf.anio >= 2022).sum()), len(gdf), bayes=False, boschloo=False)
    print(f"   publicados desde 2022: aéreo {r20['k1']}/{r20['n1']} v terrestre {r20['k2']}/{r20['n2']}, Fisher p={r20['fisher_p']:.3f}")
    ct = pd.crosstab(d.topic, d.aer); print(ct.to_string())
    chi2, p, dof, exp = stats.chi2_contingency(ct.values)
    # p exacta por permutacion
    rs = np.random.default_rng(7); obs = chi2; cnt = 0; B = 20000; lab = d.aer.values.copy(); top = d.topic.values
    for _ in range(B):
        rs.shuffle(lab); c2 = stats.chi2_contingency(pd.crosstab(top, lab).values)[0]; cnt += c2 >= obs - 1e-12
    print(f"   topic x perspectiva: chi2={chi2:.2f}, p asint.={p:.4f}, p permutación={(cnt + 1) / (B + 1):.4f}, esperado mín={exp.min():.1f}")
    for tp in ("SAR", "military", "autonomous", "other"):
        r = su.compare(int((a.topic == tp).sum()), len(a), int((gdf.topic == tp).sum()), len(gdf), bayes=False, boschloo=False)
        print(f"   {tp}: aéreo {r['k1']}/{r['n1']} ({pct(r['p1'])}%) v terrestre {r['k2']}/{r['n2']} ({pct(r['p2'])}%), Fisher p={r['fisher_p']:.4f}")
    prof = np.where((d.M1 == 1) & (d.M2 == 1), "ambos", np.where(d.M1 == 1, "solo apariencia", np.where(d.M2 == 1, "solo geometría", "ninguno")))
    ct = pd.crosstab(prof, d.aer); print(ct.to_string())
    obs = stats.chi2_contingency(ct.values)[0]; cnt = 0; lab = d.aer.values.copy()
    for _ in range(B):
        rs.shuffle(lab); cnt += stats.chi2_contingency(pd.crosstab(prof, lab).values)[0] >= obs - 1e-12
    print(f"   perfil apariencia/geometría x perspectiva: p permutación={(cnt + 1) / (B + 1):.3f}")
    nm = d[M].sum(axis=1); u = stats.mannwhitneyu(nm[d.aer == 1], nm[d.aer == 0])
    print(f"   nº de métodos: media aéreo={nm[d.aer == 1].mean():.2f}, terrestre={nm[d.aer == 0].mean():.2f}, Mann-Whitney p={u.pvalue:.3f}")

print("\n=== 5. Asociaciones método-método y método-entorno (Fisher, BH por familia de 18) en E0 y E3")
A = pd.read_csv(os.path.join(out, "escenarios_asociacion.csv"))
for sc in ("E0 Notebook actual", "E3 Correcciones A"):
    for mode in ("cero", "excluir"):
        t = A[(A.escenario == sc) & (A.sin_dato == mode)]
        print(f"\n-- {sc} | sin dato: {mode}")
        piv = t.assign(txt=t.apply(lambda r: f"{r.phi:+.2f} p={r.fisher_p:.3f} q={r.fisher_bh:.3f}" + ("*" if r.emin < 5 else ""), axis=1)).pivot(index="par", columns="subconjunto", values="txt")
        print(piv[["todos", "aéreos", "terrestres"]].to_string())

print("\n=== 6. Robustez de las asociaciones clave en los 10 escenarios (todos / aéreos), sin dato = cero")
keyp = ["M1-M2", "M2-off", "M2-out", "M1-uns", "M1-out", "M1-off"]
t = A[(A.sin_dato == "cero") & A.par.isin(keyp) & A.subconjunto.isin(["todos", "aéreos", "terrestres"])]
piv = t.assign(txt=t.apply(lambda r: f"{r.phi:+.2f}({r.fisher_p:.3f})", axis=1)).pivot(index=["subconjunto", "par"], columns="escenario", values="txt")
piv.columns = [c.split()[0] for c in piv.columns]
print(piv.to_string())

print("\n=== 7. ¿Cambia la asociación apariencia-geometría entre perspectivas? (homogeneidad de OR y permutación de phi)")
import statsmodels.api as sm
for k in ("E0", "E3", "E5"):
    d = E[k]
    tabs = [pd.crosstab(s.M1, s.M2).reindex(index=[0, 1], columns=[0, 1], fill_value=0).values for _, s in d.groupby("aer")]
    phis = [su.phi(t[1, 1], t[1, 0], t[0, 1], t[0, 0]) for t in tabs]
    st = sm.stats.StratifiedTable([t + 0.0 for t in tabs])
    try:
        bd = st.test_equal_odds(adjust=True).pvalue
    except Exception:
        bd = float("nan")
    rs = np.random.default_rng(11); obs = abs(phis[0] - phis[1]); cnt = 0; B = 20000; lab = d.aer.values.copy()
    for _ in range(B):
        rs.shuffle(lab)
        ph = []
        for v in (0, 1):
            s = d[lab == v]; ph.append(su.assoc(s.M1.values, s.M2.values)["phi"])
        cnt += abs(ph[0] - ph[1]) >= obs - 1e-12
    print(f"-- {k}: phi(M1,M2) terrestre={phis[0]:+.2f}, aéreo={phis[1]:+.2f}; Breslow-Day p={bd:.3f}; permutación p={(cnt + 1) / (B + 1):.3f}; OR común MH={st.oddsratio_pooled:.2f}")

print("\n=== 8. Perspectiva y método controlando el entorno (Cochran-Mantel-Haenszel por entorno) y entorno controlando perspectiva")
for k in ("E0", "E3"):
    d = E[k]; d = d[d.terr != "none"]
    for m in ("M1", "M2"):
        tabs = []
        for _, s in d.groupby("terr"):
            t = pd.crosstab(s.aer, s[m]).reindex(index=[0, 1], columns=[0, 1], fill_value=0).values + 0.0
            if t.sum(axis=1).min() > 0 and t.sum(axis=0).min() > 0:
                tabs.append(t)
        st = sm.stats.StratifiedTable(tabs)
        print(f"-- {k}: perspectiva x {m} | entorno: OR MH={st.oddsratio_pooled:.2f}, CMH p={st.test_null_odds(correction=False).pvalue:.3f}, estratos={len(tabs)}")
    for m in ("M1", "M2"):
        for tv in ("off", "out"):
            tabs = []
            for _, s in d.groupby("aer"):
                t = pd.crosstab((s.terr == tv).astype(int), s[m]).reindex(index=[0, 1], columns=[0, 1], fill_value=0).values + 0.0
                tabs.append(t)
            st = sm.stats.StratifiedTable(tabs)
            try:
                bd = st.test_equal_odds(adjust=True).pvalue
            except Exception:
                bd = float("nan")
            print(f"   {k}: {m} x {tv} | perspectiva: OR MH={st.oddsratio_pooled:.2f}, CMH p={st.test_null_odds(correction=False).pvalue:.3f}, homogeneidad p={bd:.3f}")

print("\n=== 9. Método por entorno dentro de cada perspectiva (porcentajes)")
for k in ("E0", "E3"):
    d = E[k]; d = d[d.terr != "none"]
    for av, nm in ((1, "aéreo"), (0, "terrestre"), (None, "todos")):
        s = d if av is None else d[d.aer == av]
        tab = s.groupby("terr")[M].agg(["sum", "count"])
        print(f"-- {k} {nm}: " + "; ".join(f"{t}: n={int(tab.loc[t, ('M1', 'count')])} " + " ".join(f"{m}={int(tab.loc[t, (m, 'sum')])}" for m in M) for t in tab.index))

print("\n=== 10. Dependencia de cada corrección A en el resultado de entorno por perspectiva y en M2-off/M2-out")
import scenarios_lib as sl
B0 = sl.base(pd.read_csv(os.path.join(out, "tabla_canonica.csv")))
Aarts = sorted({n for n, v, to, lv, _ in doubts.D if lv == "A" and v in M + ["aer", "terr"]})
def tests(df):
    r = {}
    for o in ("off", "out", "path", "M1", "M2"):
        k1, n1, k2, n2 = sl.counts(df, o); r["persp:" + o] = (k1, n1, k2, n2, stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1])
    for a, b in (("M1", "M2"), ("M2", "off"), ("M2", "out")):
        y = df[b].values if b in M else (df.terr == b).astype(int).values
        q = su.assoc(df[a].values, y); r[f"asoc:{a}-{b}"] = (round(q["phi"], 2), q["fisher_p"])
    return r
allA = [(n, v, to) for n, v, to, lv, _ in doubts.D if lv == "A" and v in M + ["aer", "terr"]]
print("E0:", {k: (v[:-1], round(v[-1], 3)) for k, v in tests(B0).items()})
print("E3:", {k: (v[:-1], round(v[-1], 3)) for k, v in tests(sl.apply(B0, allA)).items()})
lab = dict(zip(B0.n, B0.etiqueta))
rows = []
for n in Aarts:
    only = sl.apply(B0, [c for c in allA if c[0] == n]); without = sl.apply(B0, [c for c in allA if c[0] != n])
    to, tw = tests(only), tests(without)
    rows.append({"n": n, "articulo": lab[n], "cambios": "; ".join(f"{v}->{t}" for nn, v, t in allA if nn == n),
                 "solo_esta: p off": to["persp:off"][-1], "sin_esta: p off": tw["persp:off"][-1], "sin_esta: p out": tw["persp:out"][-1],
                 "sin_esta: M2-off": f"{tw['asoc:M2-off'][0]:+.2f} ({tw['asoc:M2-off'][1]:.3f})", "sin_esta: M2-out": f"{tw['asoc:M2-out'][0]:+.2f} ({tw['asoc:M2-out'][1]:.3f})",
                 "sin_esta: M1-M2": f"{tw['asoc:M1-M2'][0]:+.2f} ({tw['asoc:M1-M2'][1]:.4f})"})
D10 = pd.DataFrame(rows); D10.to_csv(os.path.join(out, "dependencia_correcciones.csv"), index=False); print(D10.round(3).to_string(index=False))
# subconjuntos: solo terreno, solo perspectiva, solo metodos
for nm, kinds in (("solo correcciones de entorno", ["terr"]), ("solo correcciones de perspectiva", ["aer"]), ("solo correcciones de método", M), ("entorno + perspectiva", ["terr", "aer"])):
    d = sl.apply(B0, [c for c in allA if c[1] in kinds]); t = tests(d)
    print(f"-- {nm}:", {k: (v[:-1], round(v[-1], 3)) for k, v in t.items()})

print("\n=== 11. Comprobación de cifras del manuscrito (datos del notebook)")
d = E["E0"]
a = d[d.aer == 1]; gdf = d[d.aer == 0]
print("Fig. 5: aéreos", len(a), "de", len(d), f"= {100 * len(a) / len(d):.2f} %; manuscrito 66,66 %")
print("Fig. 6 (% por perspectiva): aéreo", {m: f"{100 * a[m].mean():.1f}" for m in M}, "terrestre", {m: f"{100 * gdf[m].mean():.1f}" for m in M})
print("Fig. 7 (entornos):", d.terr.value_counts().to_dict())
print("Fig. 11 (aéreos, % de cada método por entorno):")
for m in M:
    s = a[a[m] == 1]; print("   ", m, "n=", len(s), {t: f"{100 * (s.terr == t).mean():.0f}%" for t in ("off", "uns", "out", "none")})
print("   geometría dentro de cada entorno (aéreos):", {t: f"{int(a[a.terr == t].M2.sum())}/{int((a.terr == t).sum())}" for t in ("off", "uns", "out")})
print("   apariencia dentro de cada entorno (aéreos):", {t: f"{int(a[a.terr == t].M1.sum())}/{int((a.terr == t).sum())}" for t in ("off", "uns", "out")})
print("Tabla 9 (chi2 sin corrección, como el notebook):")
def chi(df, x, y):
    yv = df[y].values if y in M else (df.terr == y).astype(int).values
    r = su.assoc(df[x].values, yv); return f"phi={r['phi']:+.3f} chi2 p={r['chi2_p']:.4f} Fisher p={r['fisher_p']:.4f} Emin={r['emin']:.1f}"
for nm, df, x, y, ms in (("Geometry & Appearance (general)", d, "M1", "M2", "0.007"), ("Geometry & Off-road (general)", d, "M2", "off", "0.09"), ("Geometry & Appearance (aerial)", a, "M1", "M2", "0.054"),
                         ("Appearance & Unstruct (general)", d, "M1", "uns", "0.047"), ("Geometry & Outdoor (general)", d, "M2", "out", "0.012"), ("Geometry & Outdoor (aerial)", a, "M2", "out", "0.007"),
                         ("Appearance & Outdoor (aerial)", a, "M1", "out", "-"), ("Geometry & Unstruct (general)", d, "M2", "uns", "-"), ("Appearance & Off-road (general)", d, "M1", "off", "-"), ("Geometry & Appearance (ground)", gdf, "M1", "M2", "-")):
    print(f"   {nm}: manuscrito {ms} | {chi(df, x, y)}")
yrs = d.groupby("anio").size(); print("Años (según referencias):", yrs.to_dict())
print("Entorno acumulado por año desde 2016 (según año de la referencia):")
print(pd.crosstab(d[d.anio >= 2016].anio, d[d.anio >= 2016].terr).cumsum().to_string())
print("Con el año de la Tabla 7:")
r0 = pd.read_csv(os.path.join(out, "tabla_canonica.csv")); d2 = d.assign(anio7=r0.anio_t7.values)
print(pd.crosstab(d2[d2.anio7 >= 2016].anio7, d2[d2.anio7 >= 2016].terr).cumsum().to_string())
