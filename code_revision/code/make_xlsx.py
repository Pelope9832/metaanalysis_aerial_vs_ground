"""Genera el Excel de entrega: tabla revisada, dudas, resumen vivo, escenarios y candidatos.
Uso: python3 -I src/make_xlsx.py <out_dir> <destino.xlsx>
"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
import doubts

out, dest = sys.argv[1], sys.argv[2]
raw = pd.read_csv(os.path.join(out, "tabla_canonica.csv"))
e0 = pd.read_csv(os.path.join(out, "esc_E0.csv")); e3 = pd.read_csv(os.path.join(out, "esc_E3.csv"))
ENV = {"off": "off-road", "uns": "unstructured", "out": "outdoor", "none": "sin dato"}
MN = {"M1": "apariencia", "M2": "geometría", "M3": "propioceptivo", "M4": "incertidumbre", "aer": "perspectiva", "terr": "entorno"}
F = "Arial"
hdr_font = Font(name=F, bold=True, color="FFFFFF", size=10); hdr_fill = PatternFill("solid", fgColor="1F4E79")
base = Font(name=F, size=10); bold = Font(name=F, size=10, bold=True)
yellow = PatternFill("solid", fgColor="FFFF00"); chg = PatternFill("solid", fgColor="FCE4D6"); grey = PatternFill("solid", fgColor="F2F2F2")
thin = Side(style="thin", color="BFBFBF"); border = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top"); center = Alignment(horizontal="center", vertical="top")


def header(ws, row, names, widths=None):
    for j, nme in enumerate(names, 1):
        c = ws.cell(row=row, column=j, value=nme); c.font = hdr_font; c.fill = hdr_fill; c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center"); c.border = border
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[L(j)].width = w
    ws.row_dimensions[row].height = 42


wb = Workbook()
# ---------------- Leeme ----------------
ws = wb.active; ws.title = "Leeme"
lines = [
 ("Tabla revisada de los 63 artículos y candidatos terrestres", bold),
 ("Manuscrito ROBOT-D-26-00978. Generado el 19 de diciembre de 2026 con los scripts de la carpeta 'codigo'.", base),
 ("", base),
 ("Hojas", bold),
 ("Tabla revisada: una fila por artículo. Codificación actual (notebook), codificación propuesta (correcciones de nivel A) y columnas amarillas para tu decisión.", base),
 ("Resumen: recuentos por perspectiva calculados con fórmulas sobre las columnas 'Final' de la hoja anterior. Cambia al rellenar las columnas amarillas.", base),
 ("Dudas: lista completa de dudas de codificación, con nivel y motivo.", base),
 ("Escenarios: comparación aéreo frente a terrestre en los diez escenarios (valores calculados por el script scenarios.py; no son fórmulas).", base),
 ("Candidatos: los 87 títulos de la muestra aleatoria de OpenAlex, con decisión de criba y codificación provisional por abstract.", base),
 ("", base),
 ("Cómo rellenar", bold),
 ("Solo se editan las celdas amarillas de 'Tabla revisada' (columnas Z a AE). Déjalas vacías para aceptar la propuesta.", base),
 ("Métodos y perspectiva: escribe 1 o 0. Entorno: escribe off-road, outdoor, unstructured o sin dato.", base),
 ("Ejemplo: en la fila de Xue 2023, si confirmas que es off-road no escribas nada; si decides que es outdoor, escribe outdoor en la columna AD.", base),
 ("", base),
 ("Colores", bold),
 ("Naranja claro: celda de la propuesta que difiere de la codificación actual.", base),
 ("Amarillo: celda para tu decisión.", base),
 ("", base),
 ("Niveles de duda", bold),
 ("A: el abstract, el título o el propio manuscrito contradicen la celda. B: hace falta el texto completo.", base),
 ("Ninguna corrección procede de la lectura del texto completo. Son propuestas hasta que las confirmes.", base),
]
for i, (t, f) in enumerate(lines, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = f; c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 130
ws["A17"].fill = chg; ws["A18"].fill = yellow

# ---------------- Tabla revisada ----------------
ws = wb.create_sheet("Tabla revisada")
cols = ["N.º", "ID", "Artículo", "Título", "Año (Tabla 7)", "Año (referencia)", "Dominio",
        "M1 apariencia, actual", "M2 geometría, actual", "M3 propioceptivo, actual", "M4 incertidumbre, actual", "Entorno, actual", "Aéreo, actual", "Ruta, actual",
        "M1, propuesta", "M2, propuesta", "M3, propuesta", "M4, propuesta", "Entorno, propuesta", "Aéreo, propuesta",
        "Nivel A: qué cambia y por qué", "Nivel B: duda pendiente", "Altura baja", "Candidato a exclusión", "Línea de trabajo repetida",
        "Tu decisión: M1", "Tu decisión: M2", "Tu decisión: M3", "Tu decisión: M4", "Tu decisión: entorno", "Tu decisión: aéreo",
        "Final M1", "Final M2", "Final M3", "Final M4", "Final entorno", "Final aéreo"]
widths = [5, 6, 24, 48, 8, 9, 13, 9, 9, 9, 9, 12, 8, 7, 9, 9, 9, 9, 12, 9, 60, 60, 26, 40, 30, 9, 9, 9, 9, 13, 9, 8, 8, 8, 8, 12, 8]
header(ws, 1, cols, widths)
cl = {}
for name, ns in doubts.CLUSTERS.items():
    for n in ns:
        cl[n] = name
for i in range(63):
    r = i + 2; n = int(raw.n[i])
    A = [f"{MN[v]}: {('sí' if to == 1 else 'no' if to == 0 else ENV.get(to, to)) if v != 'aer' else ('aéreo' if to == 1 else 'terrestre')}. {why}" for nn, v, to, lv, why in doubts.D if nn == n and lv == "A" and v in MN]
    B = [f"{MN[v]}: ¿{('sí' if to == 1 else 'no' if to == 0 else ENV.get(to, to)) if v != 'aer' else ('aéreo' if to == 1 else 'terrestre')}? {why}" for nn, v, to, lv, why in doubts.D if nn == n and lv == "B" and v in MN]
    baja = [f"{lv}: {why}" for nn, v, to, lv, why in doubts.D if nn == n and v == "baja"]
    excl = [f"{lv}: {why}" for nn, v, to, lv, why in doubts.D if nn == n and v == "excl"]
    anio_ref = "" if pd.isna(raw.anio_ref[i]) else int(raw.anio_ref[i])
    vals = [n, raw.art_id[i], raw.etiqueta[i], raw.titulo[i], int(raw.anio_t7[i]), anio_ref, raw.topic_t7[i],
            int(e0.M1[i]), int(e0.M2[i]), int(e0.M3[i]), int(e0.M4[i]), ENV[e0.terr[i]], int(e0.aer[i]), int(e0.path[i]),
            int(e3.M1[i]), int(e3.M2[i]), int(e3.M3[i]), int(e3.M4[i]), ENV[e3.terr[i]], int(e3.aer[i]),
            " | ".join(A), " | ".join(B), " | ".join(baja), " | ".join(excl), cl.get(n, "")]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v); c.font = base; c.border = border
        c.alignment = wrap if j in (3, 4, 21, 22, 23, 24, 25) else center
    # resaltar propuesta distinta de actual (cols 15-20 frente a 8-13)
    for a, p in zip(range(8, 14), range(15, 21)):
        if ws.cell(row=r, column=a).value != ws.cell(row=r, column=p).value:
            ws.cell(row=r, column=p).fill = chg
    if anio_ref != "" and anio_ref != int(raw.anio_t7[i]):
        ws.cell(row=r, column=5).fill = chg; ws.cell(row=r, column=6).fill = chg
    for j in range(26, 32):
        c = ws.cell(row=r, column=j); c.fill = yellow; c.border = border; c.font = base; c.alignment = center
    for k in range(6):
        dec = L(26 + k); prop = L(15 + k)
        c = ws.cell(row=r, column=32 + k, value=f'=IF({dec}{r}="",{prop}{r},{dec}{r})'); c.font = base; c.border = border; c.alignment = center; c.fill = grey
r = 66
ws.cell(row=r, column=3, value="Total con valor 1").font = bold
for j in list(range(8, 12)) + [13, 14] + list(range(15, 19)) + [20] + list(range(32, 36)) + [37]:
    c = ws.cell(row=r, column=j, value=f"=SUM({L(j)}2:{L(j)}64)"); c.font = bold; c.alignment = center; c.border = border
ws.freeze_panes = "D2"
ws.auto_filter.ref = "A1:AK64"

# ---------------- Resumen (fórmulas) ----------------
ws = wb.create_sheet("Resumen")
ws["A1"] = "Recuentos por perspectiva con la codificación final (propuesta más tus decisiones)"; ws["A1"].font = bold
header(ws, 3, ["Resultado", "Aéreo: sí", "Aéreo: total", "Aéreo: %", "Terrestre: sí", "Terrestre: total", "Terrestre: %", "Diferencia (puntos)"], [34, 11, 12, 10, 12, 14, 12, 16])
T = "'Tabla revisada'!"
rng = lambda col: f"{T}${col}$2:${col}$64"
items = [("Apariencia (M1)", "AF", 1), ("Geometría (M2)", "AG", 1), ("Propioceptivo (M3)", "AH", 1), ("Incertidumbre (M4)", "AI", 1),
         ("Entorno off-road", "AJ", '"off-road"'), ("Entorno outdoor", "AJ", '"outdoor"'), ("Entorno unstructured", "AJ", '"unstructured"')]
for k, (name, col, val) in enumerate(items):
    r = 4 + k
    ws.cell(row=r, column=1, value=name).font = base
    env = col == "AJ"
    for g, (c_yes, c_tot, c_pct) in ((1, (2, 3, 4)), (0, (5, 6, 7))):
        ws.cell(row=r, column=c_yes, value=f"=COUNTIFS({rng('AK')},{g},{rng(col)},{val})")
        if env:
            ws.cell(row=r, column=c_tot, value=f'=COUNTIFS({rng("AK")},{g})-COUNTIFS({rng("AK")},{g},{rng("AJ")},"sin dato")')
        else:
            ws.cell(row=r, column=c_tot, value=f"=COUNTIFS({rng('AK')},{g})")
        ws.cell(row=r, column=c_pct, value=f"=IF({L(c_tot)}{r}=0,0,{L(c_yes)}{r}/{L(c_tot)}{r})").number_format = "0.0%"
    ws.cell(row=r, column=8, value=f"=(D{r}-G{r})*100").number_format = "+0.0;-0.0;0.0"
    for j in range(1, 9):
        ws.cell(row=r, column=j).font = base; ws.cell(row=r, column=j).border = border
        if j > 1:
            ws.cell(row=r, column=j).alignment = Alignment(horizontal="center")
ws["A12"] = "El entorno se calcula sobre los artículos con entorno conocido (se restan los 'sin dato')."; ws["A12"].font = base
ws["A13"] = "Los p-valores, intervalos y márgenes de equivalencia no se recalculan aquí: se obtienen con el script scenarios.py."; ws["A13"].font = base

# ---------------- Dudas ----------------
ws = wb.create_sheet("Dudas")
header(ws, 1, ["N.º", "Artículo", "Celda", "Valor actual", "Propuesta", "Nivel", "Motivo"], [5, 26, 18, 14, 14, 7, 110])
lab = dict(zip(raw.n, raw.etiqueta))
cur = {"M1": e0.M1, "M2": e0.M2, "M3": e0.M3, "M4": e0.M4, "aer": e0.aer, "terr": e0.terr}
names = {"M1": "M1 apariencia", "M2": "M2 geometría", "M3": "M3 propioceptivo", "M4": "M4 incertidumbre", "aer": "Perspectiva", "terr": "Entorno", "excl": "Exclusión", "baja": "Altura baja"}
r = 2
for n, v, to, lv, why in sorted(doubts.D, key=lambda x: (x[3], x[0])):
    i = n - 1
    if v in cur:
        cv = cur[v][i]; cv = ENV[cv] if v == "terr" else ("aéreo" if cv == 1 else "terrestre") if v == "aer" else int(cv)
        tv = ENV[to] if v == "terr" else ("aéreo" if to == 1 else "terrestre") if v == "aer" else to
    else:
        cv, tv = "", "candidato" if v == "excl" else "perspectiva terrestre"
    for j, val in enumerate([n, lab[n], names[v], cv, tv, lv, why], 1):
        c = ws.cell(row=r, column=j, value=val); c.font = base; c.border = border; c.alignment = wrap if j == 7 else Alignment(vertical="top", horizontal="left" if j == 2 else "center")
    r += 1
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:G{r - 1}"

# ---------------- Escenarios ----------------
ws = wb.create_sheet("Escenarios")
P = pd.read_csv(os.path.join(out, "escenarios_perspectiva.csv"))
ON = {"M1": "Apariencia", "M2": "Geometría", "M3": "Propioceptivo", "M4": "Incertidumbre", "k2": "Dos o más métodos", "M1yM2": "Apariencia y geometría", "soloM1": "Apariencia sin geometría",
      "soloM2": "Geometría sin apariencia", "path": "Planificación de ruta", "off": "Entorno off-road", "out": "Entorno outdoor", "uns": "Entorno unstructured"}
header(ws, 1, ["Escenario", "Resultado", "Aéreo: sí", "Aéreo: total", "Terrestre: sí", "Terrestre: total", "Aéreo %", "Terrestre %", "Diferencia (puntos)", "IC 90 % inferior", "IC 90 % superior",
               "p de Fisher", "Margen de equivalencia, α = 0,10 (puntos)", "Factor de Bayes a favor de la igualdad", "Probabilidad de diferencia < 25 puntos", "Probabilidad de diferencia positiva"],
       [44, 26, 9, 10, 11, 12, 9, 11, 12, 11, 11, 10, 16, 16, 16, 16])
for i, x in enumerate(P.itertuples(), 2):
    vals = [x.escenario, ON[x.resultado], x.k1, x.n1, x.k2, x.n2, x.p1, x.p2, 100 * x.dif, 100 * x.ic90_inf, 100 * x.ic90_sup, x.fisher_p, 100 * x.margen_eq_a10, x.bf01, x.P_abs_lt_25, x.P_gt_0]
    fm = [None, None, "0", "0", "0", "0", "0.0%", "0.0%", "+0.0;-0.0;0.0", "+0.0;-0.0;0.0", "+0.0;-0.0;0.0", "0.000", "0.0", "0.00", "0.0%", "0.0%"]
    for j, (v, f) in enumerate(zip(vals, fm), 1):
        c = ws.cell(row=i, column=j, value=v); c.font = base; c.border = border
        if f:
            c.number_format = f; c.alignment = Alignment(horizontal="center")
last = len(P) + 3
ws.cell(row=last, column=1, value="Fuente: salida de scenarios.py sobre la tabla de 63 artículos. Intervalos de Newcombe; test exacto de Fisher bilateral; priors uniformes en las cifras bayesianas.").font = base
ws.freeze_panes = "C2"; ws.auto_filter.ref = f"A1:P{len(P) + 1}"

# ---------------- Candidatos ----------------
ws = wb.create_sheet("Candidatos")
C = pd.read_csv(os.path.join(out, "candidatos_terrestres.csv"))
DEC = {"I": "Candidato terrestre", "X": "Excluido", "Y": "Ya está en los 63", "A": "Aéreo o satélite", "D": "Duplicado"}
EV = {"off-road": "off-road", "planetary": "planetario", "farmland": "agrícola", "unclear": "no lo dice"}
header(ws, 1, ["Orden", "Marco", "Título", "Año", "Tipo", "DOI", "Decisión", "Motivo o nota de criba", "Abstract accesible", "Vista (abstract)", "M1 apariencia", "M2 geometría", "M3 propioceptivo", "M4 incertidumbre",
               "Entorno (abstract)", "Ruta", "Qué hace, según el abstract"], [7, 7, 70, 7, 16, 34, 19, 44, 10, 11, 10, 10, 12, 12, 13, 7, 70])
for i, x in enumerate(C.itertuples(), 2):
    g = lambda v: "" if pd.isna(v) else v
    num = lambda v: "" if pd.isna(v) else int(v)
    vals = [x.orden, x.marco, x.titulo, x.anio, x.tipo, g(x.doi), DEC[x.decision], g(x.motivo), g(x.abstract), {"ground": "terrestre", "unclear": "no lo dice"}.get(g(x.vista), ""),
            num(x.M1), num(x.M2), num(x.M3), num(x.M4), EV.get(g(x.entorno_abstract), ""), num(x.ruta), g(x.nota)]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=i, column=j, value=v); c.font = base; c.border = border; c.alignment = wrap if j in (3, 8, 17) else Alignment(vertical="top", horizontal="center")
last = len(C) + 3
for k, t in enumerate(["Fuente: OpenAlex, 19 de diciembre de 2026. Marco A: título con 'traversability' y 'terrain', 2016-2025 (238 registros, muestra de 70). Marco B: título con 'traversability' y 'off-road' (57 registros, muestra de 17). Semilla 61226.",
                       "La codificación M1 a M4, entorno y ruta es provisional: sale solo del abstract, leído por un modelo automático. 'No lo dice' y las celdas vacías no son un 0 confirmado."]):
    ws.cell(row=last + k, column=1, value=t).font = base
ws.freeze_panes = "D2"; ws.auto_filter.ref = f"A1:Q{len(C) + 1}"

wb.save(dest)
print("guardado", dest)
