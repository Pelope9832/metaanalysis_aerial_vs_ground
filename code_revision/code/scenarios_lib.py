"""Funciones comunes: tabla base, aplicacion de cambios y recuentos por perspectiva."""
import numpy as np, pandas as pd
M = ["M1", "M2", "M3", "M4"]


def base(raw):
    df = pd.DataFrame({"n": raw.n, "etiqueta": raw.etiqueta})
    for m in M:
        df[m] = raw["nb_" + m]
    df["aer"] = raw.nb_aer
    df["terr"] = np.where(raw.nb_off == 1, "off", np.where(raw.nb_uns == 1, "uns", np.where(raw.nb_out == 1, "out", "none")))
    df["path"] = (~raw.path_xl.isna() & (raw.path_xl != "-")).astype(int)
    df["anio"] = raw.anio_ref.fillna(raw.anio_xl).astype(int)
    t = raw.topic_xl.str.lower()
    df["topic"] = np.where(t.eq("sar"), "SAR", np.where(t.isin(["military", "defense"]), "military", np.where(t.eq("autonomous"), "autonomous", "other")))
    df["baja"] = 0
    return df


def apply(df, changes):
    df = df.copy()
    for n, var, to in changes:
        if var == "excl":
            continue
        df.loc[df.n == n, var] = to
    return df


def outcome_vec(df, o):
    one = np.ones(len(df), bool)
    if o in M or o == "path":
        return df[o].values, one
    if o == "k2":
        return (df[M].sum(axis=1) >= 2).astype(int).values, one
    if o == "M1yM2":
        return ((df.M1 == 1) & (df.M2 == 1)).astype(int).values, one
    if o == "soloM1":
        return ((df.M1 == 1) & (df.M2 == 0)).astype(int).values, one
    if o == "soloM2":
        return ((df.M1 == 0) & (df.M2 == 1)).astype(int).values, one
    return (df.terr == o).astype(int).values, (df.terr != "none").values  # entorno: sin dato fuera del denominador


def counts(df, o):
    v, ok = outcome_vec(df, o)
    a = (df.aer.values == 1) & ok; g = (df.aer.values == 0) & ok
    return int(v[a].sum()), int(a.sum()), int(v[g].sum()), int(g.sum())
