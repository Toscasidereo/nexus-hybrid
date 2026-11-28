# ==============================================================================
# NEXUS LAB-V9 — v9_azar.py: medidor del azar, lista sin duplicados, Holm y R² fuera de pliegue del Ridge 1
# Carpeta: lab_v7/ (la versión la dice la rama: lab-v9, nacida de lab-v8 @ 5b70f35)
# ==============================================================================
# BITÁCORA LAB-V9
#   V0.1 (2026-11-28) — Creación. Delegación del CRO (02:31 Buenos Aires: "todo lo que vos quieras cambiar y probar en código generá otra
#     rama y trabajá libremente sin luz verde"). Origen: dictamen de la orden 088 (Toscasidereo, docs/dictamen_f4_operaciones_2026-11-28.md;
#     hallazgos H-F4-01 a 03) y MAPA-G (orden 089: el gatillo no tiene ventaja propia que persista del IS al OOS en EURUSDm).
#     Todo es Python puro (numpy): no se replica en el EA, así que no rige la paridad de ADR-008.
#     • mv_ventana: media M(d) y varianza V(d) del cambio de precio a d velas con entrada al azar en [0, N - d - 1] de la ventana, para
#       todo d (sumas acumuladas y autocorrelación por FFT). Es el nulo de "entradas al azar del mismo lado y con las mismas duraciones".
#     • z_azar: z de un conjunto de operaciones contra ese nulo, con la CORRECCIÓN POR COBERTURA: el nulo descuenta la deriva realizada de
#       la ventana, y con una fracción c del tiempo en el mercado la varianza del estadístico es ΣV·(1 − c) bajo un paseo al azar
#       (dictamen MAPA-G, enmienda 1). z = lado·(ΣΔo − ΣM(d)) / √(ΣV(d)·(1 − c)). Sin corrección, el z queda con desvío √(1 − c).
#     • cercania / dedup: dos configuraciones son la misma si una fracción ≥ umbral de las entradas de la de menor rango cae a 10 velas o
#       menos de una entrada de la de mayor rango (H-F4-03).
#     • holm: puertas de Holm de una cola.
#     • r2_oof_ridge1: R² fuera de pliegue del Ridge 1 de producción (mismo objetivo V_cruda robusto, mismas alfas, KFold contiguo de 5,
#       la misma receta que entrenar_cabeza_T de Fase 4, con su respaldo alfa = 1 si RidgeCV falla). La producción no lo mide (H-F4-02).
#     • mv_cache: M(d), V(d) por ventana con memoria acotada (8 ventanas); la clave la da quien llama (símbolo, inicio, fin).
#     • sufijo_f3: sufijo del CSV de Fase_3_lab con los interruptores de lab-v9 (una sola fórmula para Fase_3_lab y correr_tablero.sh).
# ==============================================================================
import math
import numpy as np


def sufijo_f3(azar, validacion, dedup):
    """'' si nada de lab-v9 está activo; si no, '_V9' + '_AZ' + '_VAL<f·100>' + '_DD<u·100>' según corresponda."""
    if not (azar or validacion > 0 or dedup > 0): return ''
    return '_V9' + ('_AZ' if azar else '') + (f"_VAL{int(round(validacion * 100))}" if validacion > 0 else '') + (f"_DD{int(round(dedup * 100))}" if dedup > 0 else '')


def mv_ventana(o):
    """M(d), V(d) para d = 0..N-1 (precio en unidades del precio) con entrada al azar en la ventana `o` (arreglo de aperturas)."""
    o = np.asarray(o, dtype=np.float64); x = o - o.mean(); N = len(x)
    if N < 3: return np.zeros(max(N, 1)), np.zeros(max(N, 1))
    S1 = np.concatenate(([0.0], np.cumsum(x))); S2 = np.concatenate(([0.0], np.cumsum(x * x)))
    nfft = 1 << int(math.ceil(math.log2(2 * N))); F = np.fft.rfft(x, nfft); C = np.fft.irfft(F * np.conj(F), nfft)[:N]
    d = np.arange(1, N); m = (N - d).astype(np.float64); M = np.zeros(N); V = np.zeros(N)
    M[1:] = ((S1[N] - S1[d]) - S1[N - d]) / m
    V[1:] = ((S2[N] - S2[d]) + S2[N - d] - 2.0 * C[1:]) / m - M[1:] ** 2
    return M, np.maximum(V, 0.0)


_MV_CACHE = {}


def mv_cache(clave, o, maximo=8):
    """mv_ventana con memoria acotada por clave (la Fase 4 evalúa muchas configuraciones sobre la misma ventana)."""
    r = _MV_CACHE.get(clave)
    if r is None:
        r = mv_ventana(o)
        while len(_MV_CACHE) >= maximo: _MV_CACHE.pop(next(iter(_MV_CACHE)), None)
        _MV_CACHE[clave] = r
    return r


def z_azar(o, ent, sal, lado, M, V, corregir=True):
    """z de las operaciones (índices locales de la ventana `o`) contra entradas al azar con las mismas duraciones. Devuelve (z, cobertura)."""
    ent = np.asarray(ent, dtype=np.int64); sal = np.asarray(sal, dtype=np.int64); N = len(o)
    if len(ent) < 2: return float('nan'), 0.0
    d = sal - ent; side = 1.0 if lado in ('LONG', 'L', 1) else -1.0
    sg = float(np.sum(np.asarray(o, dtype=np.float64)[sal] - np.asarray(o, dtype=np.float64)[ent])); sm = float(np.sum(M[d])); sv = float(np.sum(V[d]))
    c = min(float(np.sum(d)) / max(N - 1, 1), 1.0)
    den = sv * (1.0 - c) if corregir else sv
    if not den > 0: return float('nan'), c
    return side * (sg - sm) / math.sqrt(den), c


def p_una_cola(z):
    return float('nan') if z != z else 0.5 * math.erfc(z / math.sqrt(2.0))


def cercania(e, b, tol=10):
    """Fracción de las entradas `e` con una entrada de `b` a `tol` velas o menos."""
    e = np.sort(np.asarray(e, dtype=np.int64)); b = np.sort(np.asarray(b, dtype=np.int64))
    if len(e) == 0 or len(b) == 0: return 0.0
    if len(b) == 1: return float(np.mean(np.abs(e - b[0]) <= tol))
    i = np.clip(np.searchsorted(b, e), 1, len(b) - 1); dd = np.minimum(np.abs(e - b[i - 1]), np.abs(e - b[i]))
    return float(np.mean(dd <= tol))


def dedup(entradas, umbral, tol=10):
    """Recorre la lista en orden de rango. Devuelve, para cada configuración, -1 si se queda o el índice de la que repite."""
    guardadas = []; out = []
    for j, e in enumerate(entradas):
        dup = -1
        for g in guardadas:
            if cercania(e, entradas[g], tol) >= umbral: dup = g; break
        out.append(dup)
        if dup < 0: guardadas.append(j)
    return out


def holm(p, alfa=0.05):
    """Puertas de Holm (de una cola): True si la hipótesis nula se rechaza."""
    p = np.asarray(p, dtype=np.float64); k = len(p); orden = np.argsort(np.where(np.isnan(p), np.inf, p), kind='stable'); out = np.zeros(k, dtype=bool)
    for r, i in enumerate(orden):
        if not (p[i] <= alfa / (k - r)): break
        out[i] = True
    return out


def objetivo_v(df_ml):
    """Objetivo del Ridge 1 tal como lo arma `entrenar_modelo_ridge`: (y, mediana, MAD) de V_cruda sobre las ganadoras."""
    d = df_ml
    v = (d['MFE_Pips'] - d['MAE_Pips'].abs()) / (d['Velas_Vida'] * (1.0 + d['MAE_Pips'].abs() / 10.0)); g = v[d['Profit_Pips'] > 0.0]
    if len(g) < 5: g = v
    med = g.median(); mad = (g - med).abs().median(); mad = 0.01 if mad < 1e-8 else mad
    return ((v - med) / mad).to_numpy(np.float64), float(med), float(mad)


def r2_oof_ridge1(df_ml, cols_x, alphas, estandarizar, n_splits=5):
    """R² fuera de pliegue del Ridge 1 (objetivo de `entrenar_modelo_ridge`, alfa elegida por RidgeCV como en producción)."""
    from sklearn.linear_model import Ridge, RidgeCV
    from sklearn.model_selection import KFold
    y, _, _ = objetivo_v(df_ml); X = df_ml[cols_x].to_numpy(np.float64)
    if len(y) < 2 * n_splits or not (np.isfinite(X).all() and np.isfinite(y).all()): return float('nan')
    Xs, mu, sd = estandarizar(X)
    try: alfa = float(RidgeCV(alphas=alphas, cv=None).fit(Xs, y).alpha_)
    except Exception: alfa = 1.0   # el mismo respaldo que entrenar_cabeza_T
    oof = np.empty_like(y)
    for tr, te in KFold(n_splits=n_splits, shuffle=False).split(Xs):
        oof[te] = Ridge(alpha=alfa, solver='auto', random_state=42).fit(Xs[tr], y[tr]).predict(Xs[te])
    sst = float(((y - y.mean()) ** 2).sum())
    return 1.0 - float(((y - oof) ** 2).sum()) / sst if sst > 1e-12 else 0.0
