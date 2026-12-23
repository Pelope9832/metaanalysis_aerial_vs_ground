"""Utilidades estadisticas para tablas 2x2 (proporciones independientes y asociacion)."""
import math
import numpy as np
from scipy import stats
from scipy.special import betaln

Z = lambda conf: stats.norm.ppf(1 - (1 - conf) / 2)


def wilson(k, n, conf=0.90):
    if n == 0:
        return (float("nan"), float("nan"))
    z = Z(conf); p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def newcombe(k1, n1, k2, n2, conf=0.90):
    """IC de Newcombe (hibrido de Wilson) para p1 - p2."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1, conf); l2, u2 = wilson(k2, n2, conf)
    d = p1 - p2
    return (d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))


def phi(a, b, c, d):
    den = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    return (a * d - b * c) / den if den else float("nan")


def bf01(k1, n1, k2, n2):
    """Factor de Bayes a favor de 'misma proporcion' frente a 'proporciones distintas' (priors uniformes)."""
    k, n = k1 + k2, n1 + n2
    log01 = betaln(k + 1, n - k + 1) - betaln(k1 + 1, n1 - k1 + 1) - betaln(k2 + 1, n2 - k2 + 1)
    return math.exp(log01)


_rng = np.random.default_rng(20261219)


def posterior(k1, n1, k2, n2, deltas=(0.10, 0.15, 0.20, 0.25, 0.30), draws=400_000):
    """Posterior de p1 - p2 con priors Beta(1,1). Devuelve P(|d|<delta), P(d>0) e intervalo creible 90%."""
    rng = np.random.default_rng(12345)
    d = rng.beta(k1 + 1, n1 - k1 + 1, draws) - rng.beta(k2 + 1, n2 - k2 + 1, draws)
    out = {f"P_abs_lt_{int(x * 100)}": float(np.mean(np.abs(d) < x)) for x in deltas}
    out["P_gt_0"] = float(np.mean(d > 0))
    out["cri90"] = (float(np.quantile(d, 0.05)), float(np.quantile(d, 0.95)))
    return out


def compare(k1, n1, k2, n2, bayes=True, boschloo=True):
    """Compara dos proporciones independientes: grupo 1 (aereo) frente a grupo 2 (terrestre)."""
    a, b, c, d = k1, n1 - k1, k2, n2 - k2
    res = {"k1": k1, "n1": n1, "k2": k2, "n2": n2, "p1": k1 / n1, "p2": k2 / n2, "dif": k1 / n1 - k2 / n2}
    res["fisher_p"] = float(stats.fisher_exact([[a, b], [c, d]])[1])
    if boschloo:
        try:
            res["boschloo_p"] = float(stats.boschloo_exact([[a, c], [b, d]], n=64).pvalue)
        except Exception:
            res["boschloo_p"] = float("nan")
    res["phi"] = phi(a, b, c, d)
    res["ic80"] = newcombe(k1, n1, k2, n2, 0.80)
    res["ic90"] = newcombe(k1, n1, k2, n2, 0.90)
    res["ic95"] = newcombe(k1, n1, k2, n2, 0.95)
    # margen minimo de equivalencia (TOST por inclusion del IC): alfa=0.10 -> IC 80 %; alfa=0.05 -> IC 90 %
    res["margen_eq_a10"] = max(abs(res["ic80"][0]), abs(res["ic80"][1]))
    res["margen_eq_a05"] = max(abs(res["ic90"][0]), abs(res["ic90"][1]))
    res["bf01"] = bf01(k1, n1, k2, n2)
    if bayes:
        res.update(posterior(k1, n1, k2, n2))
    return res


def assoc(x, y):
    """Asociacion entre dos binarias (vectores 0/1): tabla, phi, Fisher, chi2 sin correccion, esperado minimo."""
    x = np.asarray(x); y = np.asarray(y)
    a = int(((x == 1) & (y == 1)).sum()); b = int(((x == 1) & (y == 0)).sum())
    c = int(((x == 0) & (y == 1)).sum()); d = int(((x == 0) & (y == 0)).sum())
    n = a + b + c + d
    out = {"n": n, "a11": a, "a10": b, "a01": c, "a00": d, "phi": phi(a, b, c, d)}
    if min(a + b, c + d, a + c, b + d) == 0:
        out.update({"fisher_p": float("nan"), "chi2_p": float("nan"), "emin": 0.0})
        return out
    out["fisher_p"] = float(stats.fisher_exact([[a, b], [c, d]])[1])
    chi2, p, _, exp = stats.chi2_contingency([[a, b], [c, d]], correction=False)
    out["chi2_p"] = float(p); out["emin"] = float(exp.min())
    # IC 90 % de phi por transformacion z de Fisher (aproximado en binarias)
    r = out["phi"]
    if abs(r) < 1 and n > 3:
        zr = math.atanh(r); se = 1 / math.sqrt(n - 3)
        out["phi_ic90"] = (math.tanh(zr - 1.645 * se), math.tanh(zr + 1.645 * se))
    return out


def bh(pvals):
    """p ajustados de Benjamini-Hochberg (ignora NaN)."""
    p = np.asarray(pvals, float); out = np.full(p.shape, np.nan)
    idx = np.where(~np.isnan(p))[0]
    if len(idx) == 0:
        return out
    order = idx[np.argsort(p[idx])]; m = len(order)
    adj = p[order] * m / np.arange(1, m + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out[order] = np.minimum(adj, 1.0)
    return out


def holm(pvals):
    p = np.asarray(pvals, float); out = np.full(p.shape, np.nan)
    idx = np.where(~np.isnan(p))[0]
    order = idx[np.argsort(p[idx])]; m = len(order)
    adj = np.maximum.accumulate(p[order] * (m - np.arange(m)))
    out[order] = np.minimum(adj, 1.0)
    return out


def power_two_prop(p1, p2, n1, n2, alpha=0.10):
    """Potencia aproximada (normal, bilateral) para comparar dos proporciones."""
    pb = (p1 * n1 + p2 * n2) / (n1 + n2)
    se0 = math.sqrt(pb * (1 - pb) * (1 / n1 + 1 / n2))
    se1 = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    z = stats.norm.ppf(1 - alpha / 2)
    d = abs(p1 - p2)
    return float(stats.norm.cdf((d - z * se0) / se1) + stats.norm.cdf((-d - z * se0) / se1))


def exact_power_fisher(p1, p2, n1, n2, alpha=0.10):
    """Potencia exacta del test de Fisher bilateral (enumeracion completa)."""
    from scipy.stats import binom
    pw = 0.0
    pm1 = binom.pmf(np.arange(n1 + 1), n1, p1); pm2 = binom.pmf(np.arange(n2 + 1), n2, p2)
    for k1 in range(n1 + 1):
        if pm1[k1] < 1e-9:
            continue
        for k2 in range(n2 + 1):
            w = pm1[k1] * pm2[k2]
            if w < 1e-10:
                continue
            if stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1] < alpha:
                pw += w
    return pw


def mde(p_base, n1, n2, alpha=0.10, power=0.80):
    """Diferencia minima detectable (hacia arriba y hacia abajo desde p_base en el grupo 2)."""
    out = {}
    for sign in (1, -1):
        lo, hi = 0.0, (1 - p_base) if sign == 1 else p_base
        for _ in range(40):
            mid = (lo + hi) / 2
            if power_two_prop(p_base + sign * mid, p_base, n1, n2, alpha) >= power:
                hi = mid
            else:
                lo = mid
        out["arriba" if sign == 1 else "abajo"] = hi
    return out
