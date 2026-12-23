"""Une Tabla 7 (PDF), Excel (crudo y binario), Hoja 3 (Fig. 5) y notebook en una tabla canonica.
Uso: python3 -I src/build.py <xlsx> <ipynb> <out_dir>
"""
import sys, json, datetime, importlib.util, os
import pandas as pd
import openpyxl

xlsx, ipynb, out = sys.argv[1], sys.argv[2], sys.argv[3]
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("t7", os.path.join(here, "t7.py"))
t7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(t7)

def art_id(v):
    # IDs como 5.1 que Excel convirtio en fechas (2025-01-05 -> 5.1)
    if isinstance(v, datetime.datetime):
        return f"{v.day}.{v.month}"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)

wb = openpyxl.load_workbook(xlsx, data_only=True)
ws = wb["Copia de Hoja 4 III"]
rows = [r for r in ws.iter_rows(values_only=True) if isinstance(r[0], (int, float)) and r[1] is not None]
assert len(rows) == 63
clean = lambda s: None if s is None else " ".join(str(s).split())
xl = pd.DataFrame([{
    "n": int(r[0]), "art_id": art_id(r[1]), "anio_xl": int(r[2]), "topic_xl": clean(r[3]),
    "STS_xl": clean(r[4]), "DEM_xl": clean(r[5]), "prop_xl": clean(r[6]), "GP_xl": clean(r[7]),
    "TTA_xl": clean(r[8]), "path_xl": clean(r[9]), "aerial_xl": clean(r[10]), "UGV_xl": clean(r[11]), "terreno_xl": clean(r[12]),
    "b_M1": int(r[14]), "b_M2": int(r[15]), "b_M3": int(r[16]), "b_M4": int(r[17]),
    "b_off": int(r[18]), "b_uns": int(r[19]), "b_out": int(r[20]), "b_aer": int(r[21]), "altura_xl": clean(r[22]),
} for r in rows])

h3 = [(art_id(r[1]), r[2]) for r in wb["Hoja 3"].iter_rows(values_only=True) if r[1] is not None and r[2] in ("Sí", "No")]
assert len(h3) == 63 and [a for a, _ in h3] == list(xl.art_id)
xl["aerial_hoja3"] = [1 if v == "Sí" else 0 for _, v in h3]

# Hoja "Copia de Hoja 4": atribucion por metodo a uav/ugv (fuente de la Fig. 6)
ws2 = wb["Copia de Hoja 4"]
rows2 = [r for r in ws2.iter_rows(values_only=True) if isinstance(r[0], (int, float)) and r[1] is not None][:63]
for j, name in zip(range(14, 19), ["f6_STS", "f6_DEM", "f6_prop", "f6_GP", "f6_x"]):
    xl[name] = [clean(r[j]) for r in rows2]

nb = json.load(open(ipynb))
src = "".join(nb["cells"][4]["source"])
nbrows = [list(map(int, l.split(","))) for l in src.split("\n") if l and l[0] in "01"]
assert len(nbrows) == 63
nbdf = pd.DataFrame(nbrows, columns=["nb_M1", "nb_M2", "nb_M3", "nb_M4", "nb_off", "nb_uns", "nb_out", "nb_aer"])

t7df = pd.DataFrame(t7.T7, columns=t7.COLS)
df = t7df.merge(xl, on="n").join(nbdf)
df.to_csv(os.path.join(out, "tabla_canonica.csv"), index=False)

print("== Excel binario vs notebook (deben coincidir):")
for a, b in [("b_M1", "nb_M1"), ("b_M2", "nb_M2"), ("b_M3", "nb_M3"), ("b_M4", "nb_M4"), ("b_off", "nb_off"), ("b_uns", "nb_uns"), ("b_out", "nb_out"), ("b_aer", "nb_aer")]:
    d = df[df[a] != df[b]]
    print(f"  {a} vs {b}: {len(d)} diferencias", list(d.n))

yn = lambda s: 1 if str(s).strip().lower().startswith(("yes", "sí", "si")) else 0
print("== Tabla 7 vs binario:")
for t, b in [("M1_t7", "b_M1"), ("M2_t7", "b_M2"), ("M3_t7", "b_M3")]:
    d = df[df[t].map(yn) != df[b]]
    print(f"  {t} vs {b}:", [(r.n, r.etiqueta, r[t], r[b]) for r in d.itertuples()] if False else [(int(x.n), x.etiqueta, x[t], int(x[b])) for _, x in d.iterrows()])
d = df[(df.M4_t7.isin(["-", "No", ""])) != (df.b_M4 == 0)]
print("  M4:", [(int(x.n), x.etiqueta, x.M4_t7, int(x.b_M4)) for _, x in d.iterrows()])
d = df[df.aerial_t7.map(yn) != df.b_aer]
print("  aerial T7 vs binario:", [(int(x.n), x.etiqueta, repr(x.aerial_t7), x.aerial_xl, int(x.b_aer), int(x.aerial_hoja3)) for _, x in d.iterrows()])
d = df[df.aerial_hoja3 != df.b_aer]
print("  aerial Hoja3 vs binario:", [(int(x.n), x.etiqueta, x.aerial_xl) for _, x in d.iterrows()])
print("  aereos: T7 Yes =", int(df.aerial_t7.map(yn).sum()), "| Hoja3 =", int(df.aerial_hoja3.sum()), "| notebook =", int(df.nb_aer.sum()))
tb = df.apply(lambda x: "off-road" if x.b_off else "unstructured" if x.b_uns else "outdoor" if x.b_out else "ninguno", axis=1)
d = df[(tb != df.terreno_t7) & ~((tb == "ninguno") & df.terreno_t7.isin(["-", "in-door"]))]
print("  terreno T7 vs binario:", [(int(x.n), x.etiqueta, x.terreno_t7) for _, x in d.iterrows()])
print("  terreno sin categoria:", [(int(x.n), x.etiqueta, x.terreno_t7) for _, x in df[tb == "ninguno"].iterrows()])
d = df[df.anio_t7 != df.anio_xl]; print("== anio T7 vs Excel:", [(int(x.n), x.etiqueta, x.anio_t7, x.anio_xl) for _, x in d.iterrows()])
d = df[df.anio_ref.notna() & (df.anio_ref != df.anio_t7)]; print("== anio referencia vs Tabla 7:", [(int(x.n), x.etiqueta, int(x.anio_ref), int(x.anio_t7)) for _, x in d.iterrows()])
print("== celdas crudas no estandar:")
for c in ["STS_xl", "DEM_xl", "prop_xl", "GP_xl", "aerial_xl", "terreno_xl", "topic_xl"]:
    print("  ", c, df[c].fillna("<vacio>").value_counts().to_dict())
print("== Fig. 6 (hoja 'Copia de Hoja 4'): atribucion uav/ugv por metodo")
for c in ["f6_STS", "f6_DEM", "f6_prop", "f6_GP"]:
    print("  ", c, df[c].fillna("<vacio>").value_counts().to_dict())
print("== altura anotada:", df[df.altura_xl.notna() & (df.altura_xl != "-")][["n", "etiqueta", "aerial_xl", "altura_xl"]].to_string(index=False))
