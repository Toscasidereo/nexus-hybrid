# ==============================================================================
# NEXUS LAB-V9 — PRUEBAS de v9_azar.py y de los interruptores nuevos de Fase_3_lab / Fase_4_lab (rama lab-v9)
# Bitácora V0.1 (2026-11-28): creación. Reglas fijadas antes de correr (cada prueba dice qué demuestra y qué no):
#   V1 mv_ventana = fuerza bruta: M(d) y V(d) para todo d de una serie de 400 velas, error relativo ≤ 1e-9.
#   V2 calibración del z bajo un paseo al azar con operaciones que no miran el precio (1 500 réplicas, cobertura ≈ 0.6):
#      z corregido con media en [-0.1, 0.1] y desvío en [0.92, 1.08]; z sin corregir con desvío a ±0.06 de √(1 − c);
#      con ventaja sembrada (deriva a favor de 0.15 desvíos por vela dentro de las operaciones; z esperado ≈ 5.7) el z mediano > 4.
#   V3 cercania, dedup y holm con casos armados a mano.
#   V4 Ridge 1 fuera de pliegue: (a) el objetivo (mediana y MAD) coincide con el de entrenar_modelo_ridge de Fase_4_lab;
#      (b) el R² coincide (≤ 1e-9) con una reimplementación independiente en forma cerrada; (c) con señal lineal sembrada R² > 0.3;
#      con ruido puro R² < 0.05.
#   V5 Fase_4_lab: con los interruptores de lab-v9 apagados, TAG_ARCHIVOS y PATRON_CSV_FASE3 son idénticos a los de lab-v8 (archivo
#      de la rama lab-v8 importado aparte) en cuatro combinaciones del tablero; con PUERTA_V, AZAR y F3_SUFIJO activos el tag y el
#      patrón cambian como se documenta; valores inválidos detienen el arranque.
#   V6 Fase_3_lab: el bloque de interruptores (extraído del código fuente) da el sufijo documentado en siete combinaciones, falla con
#      valores inválidos, y el nombre que escribe Fase 3 coincide con el que lee Fase 4 con NEXUS_LAB_F3_SUFIJO = sufijo_f3(...).
#   V7 aditivo: frente a lab-v8, Fase_3_lab.py y Fase_4_lab.py solo AGREGAN líneas (difflib sin reemplazos ni borrados).
#   V8 posproceso de Fase 3 (_v9_post, extraído del código fuente y corrido con un simulador de prueba): duplicados fuera, Holm sobre
#      los que quedan, la configuración con ventaja en la validación pasa y las que operan en los huecos de la ventaja no, rangos
#      renumerados, nada se pierde (reporte + descartes = filas de entrada) y las filas de antes del pliegue no se tocan.
# Uso: python lab_v7/v9_pruebas.py  -> v9_pruebas_resultados.json
# ==============================================================================
import os, sys, json, math, subprocess, tempfile, difflib, textwrap
import numpy as np
import pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
sys.path[:0] = [RAIZ, AQUI]
import v9_azar as AZ

out = {}


def registrar(clave, detalle, pasa, demuestra, no_demuestra):
    out[clave] = {'detalle': detalle, 'pasa': bool(pasa), 'demuestra': demuestra, 'no_demuestra': no_demuestra}
    print(f"{'PASA ' if pasa else 'FALLA'} {clave}")


# ---------------------------------------------------------------- V1
rng = np.random.default_rng(91)
o = np.cumsum(rng.normal(0, 1e-4, 400)) + 1.1
M, V = AZ.mv_ventana(o); N = len(o); err = 0.0
for d in range(1, N):
    dx = o[d:] - o[:-d]; m = dx.mean(); v = (dx * dx).mean() - m * m
    err = max(err, abs(M[d] - m) / (abs(m) + 1e-12), abs(V[d] - v) / (abs(v) + 1e-18))
registrar('V1_mv_fuerza_bruta', {'err_rel_max': err}, err <= 1e-9,
          'las sumas acumuladas y la autocorrelación por FFT dan la media y la varianza exactas del cambio a d velas con entrada al azar',
          'que esa varianza sea la adecuada para precios con volatilidad cambiante (supone la varianza incondicional de la ventana)')

# ---------------------------------------------------------------- V2


def operaciones(rng, N, cob, dur_media=40):
    """Operaciones sin solaparse, independientes del precio, con cobertura aproximada `cob`."""
    ent, sal = [], []; i = 1; hueco = dur_media * (1 - cob) / cob
    while True:
        i += int(rng.exponential(hueco)) + 1; d = int(rng.exponential(dur_media)) + 1
        if i + d >= N - 1: break
        ent.append(i); sal.append(i + d); i += d
    return np.array(ent), np.array(sal)


zc, zs, cs, zp = [], [], [], []
for r in range(1500):
    o = np.cumsum(rng.normal(0, 1e-4, 6000)) + 1.1; M, V = AZ.mv_ventana(o)
    e, s = operaciones(rng, len(o), 0.6)
    z1, c = AZ.z_azar(o, e, s, 'LONG', M, V); z0, _ = AZ.z_azar(o, e, s, 'LONG', M, V, corregir=False)
    zc.append(z1); zs.append(z0); cs.append(c)
    if r < 60:   # ventaja sembrada: deriva a favor de 0.15 desvíos por vela en los incrementos de cada operación
        inc = rng.normal(0, 1e-4, 6000); dentro = np.zeros(6000, dtype=bool)
        for a, b in zip(e, s): dentro[a + 1:b + 1] = True
        inc[dentro] += 0.15e-4; o2 = np.concatenate(([1.1], 1.1 + np.cumsum(inc[1:]))); M2, V2 = AZ.mv_ventana(o2)
        zp.append(AZ.z_azar(o2, e, s, 'LONG', M2, V2)[0])
zc, zs, cs = np.array(zc), np.array(zs), np.array(cs)
d2 = {'media_z_corr': float(zc.mean()), 'sd_z_corr': float(zc.std()), 'sd_z_sin_corr': float(zs.std()), 'raiz_1_menos_c': float(np.sqrt(1 - cs.mean())),
      'cobertura_media': float(cs.mean()), 'z_mediano_con_ventaja': float(np.median(zp))}
ok2 = (-0.1 <= d2['media_z_corr'] <= 0.1) and (0.92 <= d2['sd_z_corr'] <= 1.08) and abs(d2['sd_z_sin_corr'] - d2['raiz_1_menos_c']) <= 0.06 and d2['z_mediano_con_ventaja'] > 4
registrar('V2_calibracion_z', d2, ok2,
          'bajo un paseo al azar el z corregido es normal estándar; sin la corrección su desvío es √(1 − c); una ventaja real se detecta',
          'la calibración con precios reales (colas pesadas, volatilidad por horario); para eso están los mundos desplazados de MAPA-G')

# ---------------------------------------------------------------- V3
c1 = AZ.cercania([0, 100, 200], [5, 300]); c2 = AZ.cercania([0, 100, 200], [3, 97, 204]); c3 = AZ.cercania([], [1])
A = np.arange(50, 5000, 100); B = A + 3; C = A + 50
dd = AZ.dedup([A, B, C, A[:10]], 0.8)
h1 = AZ.holm([0.001, 0.02, 0.04, 0.5]).tolist(); h2 = AZ.holm([0.001, 0.011, 0.0125, float('nan')]).tolist(); h3 = AZ.holm([]).tolist()
d3 = {'cercania': [c1, c2, c3], 'dedup': dd, 'holm': [h1, h2, h3]}
ok3 = abs(c1 - 1 / 3) < 1e-12 and c2 == 1.0 and c3 == 0.0 and dd == [-1, 0, -1, 0] and h1 == [True, False, False, False] and h2 == [True, True, True, False] and h3 == []
registrar('V3_cercania_dedup_holm', d3, ok3, 'las reglas de cercanía (10 velas), duplicado por rango y Holm de una cola hacen lo documentado',
          'que el umbral u elegido sea el adecuado para los datos reales')

# ---------------------------------------------------------------- V4
import Fase_4_lab as L
from sklearn.linear_model import RidgeCV


def df_sint(rng, n, senal):
    X = rng.normal(0, 1, (n, 10)); vel = rng.integers(1, 120, n).astype(float)
    base = (X @ np.linspace(0.4, -0.3, 10)) if senal else np.zeros(n)
    mae = -np.abs(rng.normal(3, 2, n)); mfe = np.abs(rng.normal(6, 3, n)) + np.maximum(base, 0) * 4
    v_obj = base * 0.05 + rng.normal(0, 0.02 if senal else 0.05, n)
    mfe = v_obj * vel * (1 + np.abs(mae) / 10) + np.abs(mae)   # V_cruda = v_obj exactamente
    prof = rng.normal(0.5, 5, n)
    d = pd.DataFrame(X, columns=L.COLS_X_ENTRADA); d['Profit_Pips'] = prof; d['MAE_Pips'] = mae; d['MFE_Pips'] = mfe
    d['Velas_Vida'] = vel; d['T_Terminal'] = 0.0; d['Idx_Decision'] = np.arange(n, dtype=float)
    return d


def r2_cerrado(df):
    y, _, _ = AZ.objetivo_v(df); X = df[L.COLS_X_ENTRADA].to_numpy(np.float64); Xs, _, _ = L._estandarizar(X)
    alfa = float(RidgeCV(alphas=L.ALPHAS_RIDGE, cv=None).fit(Xs, y).alpha_); n = len(y); oof = np.empty(n); k = 5
    bordes = [(i * n) // k for i in range(k + 1)]
    for i in range(k):
        te = np.arange(bordes[i], bordes[i + 1]); tr = np.setdiff1d(np.arange(n), te)
        xm = Xs[tr].mean(0); ym = y[tr].mean(); Xc = Xs[tr] - xm
        w = np.linalg.solve(Xc.T @ Xc + alfa * np.eye(Xs.shape[1]), Xc.T @ (y[tr] - ym)); oof[te] = (Xs[te] - xm) @ w + ym
    return 1.0 - float(((y - oof) ** 2).sum()) / float(((y - y.mean()) ** 2).sum())


d4 = {}
for nombre, senal in (('senal', True), ('ruido', False)):
    df = df_sint(rng, 1500, senal)
    W, B, med_v, mad_v, atrac, msg = L.entrenar_modelo_ridge(df); _, med, mad = AZ.objetivo_v(df)
    r2 = AZ.r2_oof_ridge1(df, L.COLS_X_ENTRADA, L.ALPHAS_RIDGE, L._estandarizar); r2c = r2_cerrado(df)
    d4[nombre] = {'med_prod': med_v, 'med_v9': round(med, L.DEC_W), 'mad_prod': mad_v, 'mad_v9': round(mad, L.DEC_W), 'r2_v9': r2, 'r2_cerrado': r2c}
ok4 = all(abs(x['med_prod'] - x['med_v9']) < 1e-12 and abs(x['mad_prod'] - x['mad_v9']) < 1e-12 and abs(x['r2_v9'] - x['r2_cerrado']) <= 1e-9 for x in d4.values())
ok4 = ok4 and d4['senal']['r2_v9'] > 0.3 and d4['ruido']['r2_v9'] < 0.05
registrar('V4_ridge1_fuera_de_pliegue', d4, ok4,
          'la puerta mide el mismo objetivo que entrena la producción, con la receta de la cabeza T, y distingue señal de ruido',
          'cuántas configuraciones reales pasan la puerta (eso lo mide una corrida); el R² se mide sobre el IS, no sobre el OOS')

# ---------------------------------------------------------------- V5
V8_F4 = subprocess.run(['git', '-C', RAIZ, 'show', 'lab-v8:lab_v7/Fase_4_lab.py'], capture_output=True, text=True, check=True).stdout
tmp_v8 = tempfile.mkdtemp(prefix='v9p_'); open(os.path.join(tmp_v8, 'Fase_4_lab.py'), 'w', encoding='utf-8').write(V8_F4)
BASE_ENV = {k: v for k, v in os.environ.items() if not k.startswith('NEXUS_LAB_')}


def f4(env, version):
    ruta = [tmp_v8, RAIZ, AQUI] if version == 'v8' else [AQUI, RAIZ]
    cod = f"import sys; sys.path[:0]={ruta!r}; import Fase_4_lab as X; print(X.TAG_ARCHIVOS); print(X.PATRON_CSV_FASE3)"
    r = subprocess.run([sys.executable, '-c', cod], capture_output=True, text=True, env={**BASE_ENV, **env}, cwd=tmp_v8 if version == 'v8' else AQUI)
    return (r.stdout.strip().splitlines()[-2:] if r.returncode == 0 else None), r.returncode


combos = [{}, {'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_F3': 'v7'},
          {'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_F3': 'v7', 'NEXUS_LAB_CIERRE': 'V3', 'NEXUS_LAB_T': 'V3', 'NEXUS_LAB_VIDA': '3.1', 'NEXUS_LAB_TAMANO': 'A'},
          {'NEXUS_LAB_METRICA': 'v52', 'NEXUS_LAB_F3': 'v52'}]
d5 = {'defecto_igual_v8': []}
for c in combos:
    a, _ = f4(c, 'v8'); b, _ = f4(c, 'v9'); d5['defecto_igual_v8'].append({'env': c, 'v8': a, 'v9': b, 'igual': a is not None and a == b})
act = {'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_F3': 'v7', 'NEXUS_LAB_PUERTA_V': '1', 'NEXUS_LAB_AZAR': '1', 'NEXUS_LAB_F3_SUFIJO': '_V9_AZ_VAL30_DD80'}
b, _ = f4(act, 'v9'); d5['activo'] = b
ok_act = b is not None and b[0].endswith('_V9_PV_AZ_F3V9_AZ_VAL30_DD80') and b[1] == 'Reporte_Fase3_WFO_V5.8_{simbolo}_MV7_V9_AZ_VAL30_DD80.csv'
malos = [{'NEXUS_LAB_PUERTA_V': '2'}, {'NEXUS_LAB_AZAR': 'si'}, {'NEXUS_LAB_F3_SUFIJO': '../x'}, {'NEXUS_LAB_F3_SUFIJO': '_MV7'}]
d5['invalidos_codigo_salida'] = [f4(m, 'v9')[1] for m in malos]
ok5 = all(x['igual'] for x in d5['defecto_igual_v8']) and ok_act and all(rc != 0 for rc in d5['invalidos_codigo_salida'])
registrar('V5_fase4_interruptores', d5, ok5,
          'apagado, Fase 4 lee y nombra igual que lab-v8; encendido, lee el CSV de Fase 3 lab-v9 y no pisa archivos de lab-v8',
          'el comportamiento numérico de procesar_candidato con los interruptores apagados (lo cubre V7: solo se agregan líneas, en bloques condicionados)')

# ---------------------------------------------------------------- V6
txt3 = open(os.path.join(AQUI, 'Fase_3_lab.py'), encoding='utf-8').read()
i0 = txt3.index("LAB_METRICA = os.environ.get('NEXUS_LAB_METRICA', 'final')"); i1 = txt3.index("# ---------------------------------------------------------------- [F3-V52] evaluador de búsqueda")
bloque3 = txt3[i0:i1]


def f3(env):
    viejo = {k: os.environ.get(k) for k in env}; os.environ.update(env)
    try:
        ns = {'os': os}; exec(bloque3, ns); return ns['SUF_CSV_LAB']
    except AssertionError: return 'ERROR'
    finally:
        for k, v in viejo.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v


for k in list(os.environ):
    if k.startswith('NEXUS_LAB_'): os.environ.pop(k)
casos = [({}, ''), ({'NEXUS_LAB_METRICA': 'v7'}, '_MV7'), ({'NEXUS_LAB_AZAR': '1'}, '_V9_AZ'), ({'NEXUS_LAB_VALIDACION': '0.3'}, '_V9_VAL30'),
         ({'NEXUS_LAB_DEDUP': '0.8'}, '_V9_DD80'), ({'NEXUS_LAB_AZAR': '1', 'NEXUS_LAB_VALIDACION': '0.3', 'NEXUS_LAB_DEDUP': '0.8'}, '_V9_AZ_VAL30_DD80'),
         ({'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_AZAR': '1', 'NEXUS_LAB_DEDUP': '0.8'}, '_MV7_V9_AZ_DD80'),
         ({'NEXUS_LAB_VALIDACION': '0.6'}, 'ERROR'), ({'NEXUS_LAB_DEDUP': '1.5'}, 'ERROR'), ({'NEXUS_LAB_AZAR': '2'}, 'ERROR')]
d6 = {'casos': [{'env': e, 'esperado': x, 'obtenido': f3(e)} for e, x in casos]}
cadena = []
for az, va, du in ((True, 0.0, 0.8), (False, 0.3, 0.0), (True, 0.25, 0.5)):
    env = {'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_AZAR': '1' if az else '0', 'NEXUS_LAB_VALIDACION': str(va), 'NEXUS_LAB_DEDUP': str(du)}
    escribe = f"Reporte_Fase3_WFO_V5.8_EURUSDm{f3(env)}.csv"
    lee, _ = f4({'NEXUS_LAB_METRICA': 'v7', 'NEXUS_LAB_F3': 'v7', 'NEXUS_LAB_F3_SUFIJO': AZ.sufijo_f3(az, va, du)}, 'v9')
    cadena.append({'escribe_f3': escribe, 'lee_f4': lee[1].format(simbolo='EURUSDm') if lee else None})
d6['cadena_f3_f4'] = cadena
ok6 = all(c['esperado'] == c['obtenido'] for c in d6['casos']) and all(c['escribe_f3'] == c['lee_f4'] for c in cadena)
registrar('V6_fase3_interruptores_y_cadena', d6, ok6,
          'el sufijo de Fase 3 es el documentado y Fase 4 lee exactamente el archivo que Fase 3 escribe (la fórmula es una sola: sufijo_f3)',
          'la búsqueda en sí con los interruptores encendidos (eso lo cubre la corrida sintética de humo, v9_humo.py)')

# ---------------------------------------------------------------- V7
d7 = {}
for f in ('Fase_3_lab.py', 'Fase_4_lab.py'):
    viejo = subprocess.run(['git', '-C', RAIZ, 'show', f'lab-v8:lab_v7/{f}'], capture_output=True, text=True, check=True).stdout.splitlines()
    nuevo = open(os.path.join(AQUI, f), encoding='utf-8').read().splitlines()
    ops = [op for op in difflib.SequenceMatcher(None, viejo, nuevo, autojunk=False).get_opcodes() if op[0] != 'equal']
    d7[f] = {'tipos': sorted(set(op[0] for op in ops)), 'lineas_agregadas': sum(op[4] - op[3] for op in ops if op[0] == 'insert'),
             'lineas_v8': len(viejo), 'lineas_v9': len(nuevo)}
ok7 = all(x['tipos'] == ['insert'] and x['lineas_v9'] == x['lineas_v8'] + x['lineas_agregadas'] for x in d7.values())
registrar('V7_solo_agrega_lineas', d7, ok7,
          'ninguna línea de lab-v8 cambió ni se borró en Fase_3_lab ni en Fase_4_lab (Regla 7 y valor por defecto idéntico, §6.3)',
          'que cada línea agregada esté condicionada a un interruptor (se revisa a mano: todas llevan [LAB-V9] y van bajo if LAB_*)')

# ---------------------------------------------------------------- V8
j0 = txt3.index("        def _v9_post(n0, dir_, fold):"); j1 = txt3.index("        def _lab_filas_v7(completed, dir_, fold, etiqueta_dir, nombre_estudio, study):")
fuente = textwrap.dedent(txt3[j0:j1])
NV = 6000; o_is = 1.1 + np.cumsum(rng.normal(0, 1e-4, NV)); o_oos = 1.1 + np.cumsum(rng.normal(0, 1e-4, NV))
inc = rng.normal(0, 1e-4, NV); e_buena, s_buena = operaciones(rng, NV, 0.5)
dentro = np.zeros(NV, dtype=bool)
for a, b in zip(e_buena, s_buena): dentro[a + 1:b + 1] = True
inc[dentro] += 0.15e-4; o_val = 1.1 + np.concatenate(([0.0], np.cumsum(inc[1:])))
e_hueco, s_hueco = s_buena[:-1], e_buena[1:]   # operaciones en los huecos: no tocan la deriva y el nulo la descuenta → z muy negativo
e_is, s_is = operaciones(rng, NV, 0.5)
tablas = {}   # (i_in, ventana) -> (ent, sal)
for i_in in range(4):
    tablas[(i_in, 'is')] = (e_is + 7 * (i_in == 3), s_is + 7 * (i_in == 3)) if i_in in (0, 3) else operaciones(rng, NV, 0.5)
    tablas[(i_in, 'oos')] = operaciones(rng, NV, 0.5)
    tablas[(i_in, 'val')] = (e_buena, s_buena) if i_in == 0 else (e_hueco, s_hueco)


def sim_prueba(dir_, i_in, i_out, ventana, *prm):
    e, s = tablas[(i_in, ventana)]; z = np.zeros(len(e)); return (z, z, np.ones(len(e)), z, e, s)


ns = {'np': np, 'AZ': AZ, 'LAB_DEDUP': 0.8, 'LAB_VALIDACION': 0.3, '_lab_sim_ix': sim_prueba, 'opens_train': o_is, 'opens_test': o_oos, 'opens_val': o_val,
      'resultados_optuna': [], 'V9_DESCARTES': [], '_V9_IDX': {(f'B{i}', f'A{i}'): i for i in range(4)}}
exec(fuente, ns)
previas = [{'Rank': 0, 'marca': 'otra'}]
filas = [{'Rank': r + 1, '⚖️ BASE IN': f'B{i}', '📊 ACUM IN': f'A{i}', '⚖️ BASE OUT': f'B{i}', '📊 ACUM OUT': f'A{i}', '⚙️ Arm_IN': '50.0%', '⚡ Chq_IN': '10.0%',
          '⚙️ Arm_OUT': '50.0%', '⚡ Chq_OUT': '10.0%', 'Ops_IS': len(tablas[(i, 'is')][0])} for r, i in enumerate((0, 1, 2, 3))]
ns['resultados_optuna'].extend(previas + filas)
ns['_v9_post'](1, 'L', 0)
rep = ns['resultados_optuna']; des = ns['V9_DESCARTES']
d8 = {'reporte': [(f.get('⚖️ BASE IN'), f.get('Rank'), f.get('Rank_F3_Original'), f.get('Val_Pasa'), f.get('Z_Azar_Val')) for f in rep[1:]],
      'descartes': [(f['⚖️ BASE IN'], f['Rank_F3_Original'], f.get('Dup_De'), f.get('Val_Pasa')) for f in des], 'previa_intacta': rep[0] == previas[0]}
ok8 = (d8['previa_intacta'] and len(rep) - 1 + len(des) == len(filas)
       and [x[0] for x in d8['reporte']] == ['B0'] and d8['reporte'][0][1] == 1 and d8['reporte'][0][3] is True
       and any(x[0] == 'B3' and x[2] == 1 for x in d8['descartes']) and all(x[3] is False for x in d8['descartes'] if x[0] in ('B1', 'B2')))
registrar('V8_posproceso_fase3', d8, ok8,
          'la cadena duplicados → validación → Holm → renumeración trata bien un caso armado: la copia sale con Dup_De, la que tiene ventaja en la validación pasa, las de ruido no, y las filas de antes del pliegue no se tocan',
          'el posproceso dentro de la búsqueda real con Optuna (lo cubre v9_humo.py sobre datos sintéticos)')

out['todas_pasan'] = all(v['pasa'] for k, v in out.items() if isinstance(v, dict))
json.dump(out, open(os.path.join(AQUI, 'v9_pruebas_resultados.json'), 'w'), indent=1, ensure_ascii=False, default=str)
print('TODAS PASAN' if out['todas_pasan'] else 'HAY FALLAS')
