# ==============================================================================
# NEXUS LAB-V9 — CORRIDA DE HUMO SINTÉTICA de Fase_3_lab y Fase_4_lab con los interruptores de lab-v9 (rama lab-v9)
# Bitácora V0.1 (2026-11-28): creación. Datos inventados: un precio con un ciclo de período que deriva y osciladores calculados del
#   propio precio (el gatillo tiene algo que encontrar); ningún dato real. Trabaja en una carpeta temporal fuera del repositorio.
#   Primer intento descartado antes de leer resultados: con osciladores independientes del precio, 0 de 100 pruebas completas en 2 010.
#   Reglas fijadas antes de correr:
#   H1 Fase 3 en defecto (METRICA=final, sin interruptores de lab-v9): sale con código 0, escribe Reporte_Fase3_WFO_V5.8_EURUSDm.csv
#      sin ninguna columna de lab-v9, no escribe archivo de descartes y no imprime líneas [LAB-V9].
#   H2 Fase 3 con METRICA=v7 + AZAR=1 + DEDUP=0.8: escribe ..._MV7_V9_AZ_DD80.csv; Z_Azar_IS, Z_Azar_OOS, Cob_IS y Cob_OOS finitos en
#      todas las filas; Ventana_IS = 'completa'; rangos 1..n consecutivos en cada (Fold, Dir); ninguna fila del reporte trae Dup_De;
#      cada descarte trae Dup_De; la relectura del texto reproduce Ops_IS (sin aviso de desajuste).
#   H3 Fase 3 con METRICA=final + AZAR=1 + VALIDACION=0.3 + DEDUP=0.8: anuncia la búsqueda en round(0.7·IS) velas en los dos pliegues;
#      cada fila del reporte trae Val_Pasa = True, Ventana_IS = 'busqueda' y Ops_Val > 0; cada descarte trae Dup_De o Val_Pasa = False;
#      Holm recalculado aparte sobre las no duplicadas de cada (Fold, Dir) coincide con Val_Pasa.
#   H4 Fase 4 con el tablero del CRO (METRICA v7, F3 v7, CIERRE V3, T V3, VIDA 3.1, TAMANO A, CENSO 1) + PUERTA_V=1 + AZAR=1 +
#      F3_SUFIJO=_V9_AZ_DD80 sobre el CSV de H2: sale con código 0; el censo existe; toda fila con v9_r2_V finito trae v9_z_is_crudo y
#      v9_z_oos_crudo; causa 'Ridge1_sin_habilidad_OOF' si y solo si v9_r2_V ≤ 0; el tag lleva _V9_PV_AZ_F3V9_AZ_DD80.
#   H5 Fase 4 en defecto (con CENSO=1) sobre el CSV de H1: sale con código 0 y el censo no trae columnas v9_.
# Uso: python lab_v7/v9_humo.py [--n 60000] [--n-sim 100] [--startup 50]  -> v9_humo_resultados.json (en lab_v7/)
# ==============================================================================
import os, sys, json, time, glob, argparse, subprocess, tempfile
import numpy as np
import pandas as pd
from scipy.signal import lfilter
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
sys.path[:0] = [RAIZ, AQUI]
import v9_azar as AZ

PERIODO_TF = {'Fast': 24, 'Mid': 48, 'Slow': 96}; FACTOR_RES = {'30': 0.5, '60': 1.0, '120': 2.0, '240': 4.0}; PZ = (60, 120)
GRUPOS = (('FPP', 'FPP_V', 'FPP_A'), ('Int_Area', 'Int_V', 'Int_A'), ('Int2_Area', 'Int2_V', 'Int2_A'))


def ar1(rng, n, a):
    return lfilter([np.sqrt(1 - a * a)], [1, -a], rng.normal(0, 1, n))


def zrod(x, w):
    s = pd.Series(x); m = s.rolling(w, min_periods=w).mean(); d = s.rolling(w, min_periods=w).std()
    return ((s - m) / d).fillna(0.0).replace([np.inf, -np.inf], 0.0).to_numpy(np.float32)


def datos(n, semilla=2811):
    """Precio = paseo al azar + un ciclo con período que deriva (96 velas en promedio, 10 pips de amplitud). Los osciladores salen del
    precio (diferencia de medias exponenciales, causal) con escalas por marco y resolución, más ruido propio de cada familia."""
    rng = np.random.default_rng(semilla); cols = {}
    fi = np.cumsum(2 * np.pi / 96 * (1 + 0.3 * ar1(rng, n, 1 - 1 / 2000)))
    o = 1.1 + np.cumsum(0.5e-4 * rng.normal(0, 1, n)) + 1e-3 * np.sin(fi); s = pd.Series(o)
    for tf, p0 in PERIODO_TF.items():
        for res, fr in FACTOR_RES.items():
            pr = p0 * fr
            osc = (s.ewm(span=max(pr / 4, 2), adjust=False).mean() - s.ewm(span=pr, adjust=False).mean()).to_numpy(); osc = osc / osc.std()   # escala constante
            v = np.diff(osc, prepend=osc[0]); v = v / v.std(); ac = np.diff(v, prepend=v[0]); ac = ac / ac.std()
            for area, vn, an in GRUPOS:
                serie = {area: osc + 0.2 * ar1(rng, n, 0.5), vn: v + 0.3 * ar1(rng, n, 0.8), an: ac + 0.5 * ar1(rng, n, 0.8)}
                for nom, x in serie.items():
                    cols[f'{nom}_{tf}_{res}'] = x.astype(np.float32)
                    for pz in PZ: cols[f'Z{pz}_{nom}_{tf}_{res}'] = zrod(x, pz)
    o1 = np.append(o[1:], o[-1]); sig = 0.5e-4
    df = pd.DataFrame({'Time': pd.date_range('2023-06-05', periods=n, freq='min'), 'OpenM1': o,
                       'HighM1': np.maximum(o, o1) + np.abs(rng.normal(0, 0.3 * sig, n)), 'LowM1': np.minimum(o, o1) - np.abs(rng.normal(0, 0.3 * sig, n)),
                       'Phantom': (rng.random(n) < 0.003).astype(np.float32)})
    return pd.concat([df, pd.DataFrame(cols)], axis=1)


def correr(script, env, carpeta, nombre, tope_s):
    t0 = time.time(); log = os.path.join(carpeta, f'{nombre}.log')
    base = {k: v for k, v in os.environ.items() if not k.startswith('NEXUS_LAB_')}
    base.update({'PYTHONPATH': f"{RAIZ}:{AQUI}", 'NEXUS_LAB_SIMBOLOS': 'EURUSDm', **env})
    with open(log, 'w', encoding='utf-8') as fh:
        r = subprocess.run([sys.executable, os.path.join(AQUI, script)], cwd=carpeta, env=base, stdout=fh, stderr=subprocess.STDOUT, timeout=tope_s)
    texto = open(log, encoding='utf-8', errors='replace').read()
    print(f"   {nombre}: código {r.returncode} en {time.time() - t0:.0f} s")
    return r.returncode, texto, round(time.time() - t0, 1)


def holm_ok(df_todo):
    malos = 0
    for _, g in df_todo[df_todo['Dup_De'].isna()].groupby(['Fold', 'Dir']):
        pasa = AZ.holm(g['P_Val'].astype(float).to_numpy())
        malos += int((pasa != g['Val_Pasa'].astype(bool).to_numpy()).sum())
    return malos


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--n', type=int, default=60000); ap.add_argument('--n-sim', type=int, default=100)
    ap.add_argument('--startup', type=int, default=50); ap.add_argument('--tope-s', type=int, default=3600); a = ap.parse_args()
    W = tempfile.mkdtemp(prefix='v9humo_'); print(f"carpeta de trabajo: {W}")
    df = datos(a.n); df.to_parquet(os.path.join(W, 'nexus_df_salida_3D_EURUSDm_MultiZ.parquet'), index=False)
    print(f"datos sintéticos: {len(df)} velas x {df.shape[1]} columnas"); del df
    pres = {'NEXUS_LAB_N_SIM': str(a.n_sim), 'NEXUS_LAB_STARTUP': str(a.startup)}
    out = {'parametros': vars(a), 'carpeta': W}
    def ok(k, d, p): out[k] = {'detalle': d, 'pasa': bool(p)}; print(f"{'PASA ' if p else 'FALLA'} {k}")
    v9cols = ('Z_Azar_IS', 'Z_Azar_OOS', 'Cob_IS', 'Cob_OOS', 'Ventana_IS', 'Dup_De', 'Ops_Val', 'Z_Azar_Val', 'P_Val', 'Val_Pasa', 'Rank_F3_Original')
    # H1
    rc, txt, s = correr('Fase_3_lab.py', {**pres}, W, 'h1_f3_defecto', a.tope_s)
    f1 = os.path.join(W, 'Reporte_Fase3_WFO_V5.8_EURUSDm.csv'); d1 = pd.read_csv(f1) if os.path.exists(f1) else None
    ok('H1_f3_defecto', {'codigo': rc, 'seg': s, 'filas': None if d1 is None else len(d1), 'cols_v9': [] if d1 is None else [c for c in d1.columns if c in v9cols],
                         'descartes': glob.glob(os.path.join(W, '*_descartes.csv'))},
       rc == 0 and d1 is not None and len(d1) > 0 and not any(c in v9cols for c in d1.columns) and not glob.glob(os.path.join(W, '*_descartes.csv')) and '[LAB-V9' not in txt)
    # H2
    rc, txt, s = correr('Fase_3_lab.py', {**pres, 'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_AZAR': '1', 'NEXUS_LAB_DEDUP': '0.8'}, W, 'h2_f3_v7_az_dd', a.tope_s)
    f2 = os.path.join(W, 'Reporte_Fase3_WFO_V5.8_EURUSDm_MV7_V9_AZ_DD80.csv'); d2 = pd.read_csv(f2) if os.path.exists(f2) else None
    x2 = os.path.join(W, 'Reporte_Fase3_WFO_V5.8_EURUSDm_MV7_V9_AZ_DD80_descartes.csv'); e2 = pd.read_csv(x2) if os.path.exists(x2) else pd.DataFrame()
    det2 = {'codigo': rc, 'seg': s, 'filas': None if d2 is None else len(d2), 'descartes': len(e2), 'lineas_v9': txt.count('[LAB-V9 |'), 'desajuste': 'no reproduce Ops_IS' in txt}
    p2 = rc == 0 and d2 is not None and len(d2) > 0
    if p2:
        rangos = all(sorted(g['Rank'].tolist()) == list(range(1, len(g) + 1)) for _, g in d2.groupby(['Fold', 'Dir']))
        fin = all(np.isfinite(d2[c].astype(float)).all() for c in ('Z_Azar_IS', 'Z_Azar_OOS', 'Cob_IS', 'Cob_OOS'))
        det2.update({'rangos_consecutivos': rangos, 'z_finitos': fin, 'ventana': sorted(d2['Ventana_IS'].unique().tolist()),
                     'dup_en_reporte': int(d2['Dup_De'].notna().sum()) if 'Dup_De' in d2 else 0, 'descartes_sin_dup': int(e2['Dup_De'].isna().sum()) if len(e2) else 0,
                     'z_mediano_is': float(d2['Z_Azar_IS'].median()), 'z_mediano_oos': float(d2['Z_Azar_OOS'].median())})
        p2 = rangos and fin and det2['ventana'] == ['completa'] and det2['dup_en_reporte'] == 0 and det2['descartes_sin_dup'] == 0 and not det2['desajuste'] and det2['lineas_v9'] >= 4
    ok('H2_f3_v7_azar_dedup', det2, p2)
    # H3
    rc, txt, s = correr('Fase_3_lab.py', {**pres, 'NEXUS_LAB_AZAR': '1', 'NEXUS_LAB_VALIDACION': '0.3', 'NEXUS_LAB_DEDUP': '0.8'}, W, 'h3_f3_val_az_dd', a.tope_s)
    f3 = os.path.join(W, 'Reporte_Fase3_WFO_V5.8_EURUSDm_V9_AZ_VAL30_DD80.csv'); d3 = pd.read_csv(f3) if os.path.exists(f3) else pd.DataFrame()
    x3 = os.path.join(W, 'Reporte_Fase3_WFO_V5.8_EURUSDm_V9_AZ_VAL30_DD80_descartes.csv'); e3 = pd.read_csv(x3) if os.path.exists(x3) else pd.DataFrame()
    import nexus_tablero as TAB
    G = TAB.geometria(a.n); esperado = [int(round((G['folds'][k][1] - G['folds'][k][0]) * 0.7)) for k in (1, 2)]
    anuncios = [f"búsqueda en {b} velas" in txt for b in esperado]
    det3 = {'codigo': rc, 'seg': s, 'filas_reporte': len(d3), 'filas_descartes': len(e3), 'anuncio_busqueda': anuncios, 'velas_busqueda': esperado}
    p3 = rc == 0 and all(anuncios) and (len(d3) + len(e3)) > 0
    if p3:
        todo = pd.concat([d3, e3], ignore_index=True)
        if 'Dup_De' not in todo: todo['Dup_De'] = np.nan
        rep_ok = len(d3) == 0 or (d3['Val_Pasa'].astype(bool).all() and (d3['Ventana_IS'] == 'busqueda').all() and (d3['Ops_Val'] > 0).all())
        des_ok = len(e3) == 0 or (e3['Dup_De'].notna() | (e3['Val_Pasa'].astype(str) == 'False')).all() if 'Dup_De' in e3 else (len(e3) == 0 or (e3['Val_Pasa'].astype(str) == 'False').all())
        mal_holm = holm_ok(todo)
        det3.update({'reporte_ok': bool(rep_ok), 'descartes_ok': bool(des_ok), 'holm_desacuerdos': mal_holm, 'pasan_validacion': len(d3),
                     'z_mediano_val': float(pd.to_numeric(todo['Z_Azar_Val'], errors='coerce').median())})
        p3 = rep_ok and des_ok and mal_holm == 0
    ok('H3_f3_validacion', det3, p3)
    # H4
    env4 = {'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_F3': 'v7', 'NEXUS_LAB_CIERRE': 'V3', 'NEXUS_LAB_T': 'V3', 'NEXUS_LAB_VIDA': '3.1', 'NEXUS_LAB_TAMANO': 'A',
            'NEXUS_LAB_CENSO': '1', 'NEXUS_LAB_PUERTA_V': '1', 'NEXUS_LAB_AZAR': '1', 'NEXUS_LAB_F3_SUFIJO': '_V9_AZ_DD80'}
    antes = set(glob.glob(os.path.join(W, 'Censo_Fase4_*')))
    rc, txt, s = correr('Fase_4_lab.py', env4, W, 'h4_f4_v9', a.tope_s)
    c4 = sorted(set(glob.glob(os.path.join(W, 'Censo_Fase4_*'))) - antes); det4 = {'codigo': rc, 'seg': s, 'censos': [os.path.basename(c) for c in c4]}
    p4 = rc == 0 and len(c4) == 1 and '_V9_PV_AZ_F3V9_AZ_DD80' in os.path.basename(c4[0])
    if p4:
        cz = pd.read_csv(c4[0]); con = cz[pd.to_numeric(cz.get('v9_r2_V'), errors='coerce').notna()] if 'v9_r2_V' in cz else cz.iloc[0:0]
        r2 = pd.to_numeric(con['v9_r2_V'], errors='coerce') if len(con) else pd.Series(dtype=float)
        causa_v = con['causa'].astype(str).eq('Ridge1_sin_habilidad_OOF') if len(con) else pd.Series(dtype=bool)
        det4.update({'filas_censo': len(cz), 'con_r2_V': len(con), 'r2_V_positivo': int((r2 > 0).sum()), 'descartados_por_puerta': int(causa_v.sum()),
                     'estados': cz['estado'].value_counts().to_dict(), 'causas': cz['causa'].astype(str).value_counts().head(8).to_dict(),
                     'z_is_crudo_mediano': float(pd.to_numeric(con.get('v9_z_is_crudo'), errors='coerce').median()) if len(con) else None,
                     'z_oos_crudo_mediano': float(pd.to_numeric(con.get('v9_z_oos_crudo'), errors='coerce').median()) if len(con) else None})
        p4 = (len(con) > 0 and bool(np.isfinite(pd.to_numeric(con['v9_z_is_crudo'], errors='coerce')).all())
              and bool(np.isfinite(pd.to_numeric(con['v9_z_oos_crudo'], errors='coerce')).all()) and bool((causa_v == (r2 <= 0)).all()))
    ok('H4_f4_puerta_azar', det4, p4)
    # H5
    antes = set(glob.glob(os.path.join(W, 'Censo_Fase4_*')))
    rc, txt, s = correr('Fase_4_lab.py', {'NEXUS_LAB_CENSO': '1'}, W, 'h5_f4_defecto', a.tope_s)
    c5 = sorted(set(glob.glob(os.path.join(W, 'Censo_Fase4_*'))) - antes); det5 = {'codigo': rc, 'seg': s, 'censos': [os.path.basename(c) for c in c5]}
    p5 = rc == 0 and len(c5) == 1
    if p5:
        cz = pd.read_csv(c5[0]); det5.update({'filas_censo': len(cz), 'cols_v9': [c for c in cz.columns if c.startswith('v9_')], 'estados': cz['estado'].value_counts().to_dict()})
        p5 = not det5['cols_v9']
    ok('H5_f4_defecto', det5, p5)
    out['todas_pasan'] = all(v['pasa'] for k, v in out.items() if isinstance(v, dict) and 'pasa' in v)
    json.dump(out, open(os.path.join(AQUI, 'v9_humo_resultados.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    print('TODAS PASAN' if out['todas_pasan'] else 'HAY FALLAS'); print(f"logs en {W}")


if __name__ == '__main__':
    main()
