# ==============================================================================
# NEXUS LAB-V7 — FASE 3 LAB (copia de Fase_3.py V5.11; el original en la raíz no se toca)
# ==============================================================================
# BITÁCORA LAB
#   V0.1 (2026-11-05) — Creación. Orden del CRO: "fase 3 para que guarde coherencia con fase 4 ... con las métricas refinadas de lab 7".
#     Interruptores (variables de entorno; sin ninguna, el comportamiento es el de Fase_3.py):
#       NEXUS_LAB_METRICA = final (defecto) | v7
#           final: idéntico a Fase_3.py (mismos kernels, mismo evaluador, mismo CSV).
#           v7   : HÍBRIDO. (1) Optuna maximiza Score_v7 con R=0 (C1, C2, C4; C3 neutro = 0.5; h en caché por ventana). (2) Al terminar,
#                  el top se reevalúa con Score_v7 completo (nulo R=20) en IS y OOS; el DSR de IS se deflacta con el N_t real
#                  (trials completos del estudio) y sigma_sr (desvío del Sharpe de alfa entre esos trials). (3) El rango final se ordena
#                  por Score_v7 completo en IS (nunca por OOS). Columnas extra: Metrica_F3, SF_IS, V7_IS, SF_OOS, V7_OOS, N_t, Sigma_SR.
#       NEXUS_LAB_F3_MEDIR = 0 (defecto) | N
#           N>0: modo de medición de costo. Un símbolo, un fold, N trials, sin escribir el CSV oficial. Imprime ms por trial de
#                simulación, Score_final, Score_v7 (R=0) y Score_v7 (R=20) y la estimación del tiempo de la corrida completa.
#     El CSV de v7 se escribe como Reporte_Fase3_WFO_V5.8_{SIMBOLO}_MV7.csv (no pisa el de main). Fase 4 lab lo lee con NEXUS_LAB_F3=v7.
#     Kernels simular_motor_{long,short}_T_ix: copia de los originales con dos salidas más (vela de entrada y de salida de cada trade).
#     Las cuatro primeras salidas son iguales bit a bit a las de los originales (control L14). Entrada = i+1, salida = i+1 (cierre) o
#     n_velas-1 (cierre forzado de fin de ventana).
#     Límites declarados: N_t = trials completos (sobreestima los independientes: deflación conservadora); Close≈Open; los trials
#     podados no entran en N_t; nada corrió sobre datos reales.
#   V0.2 (2026-11-13) — PARCHE F3-V52 (LUZ VERDE del CRO, opción A: solo el puntaje; sin tope por par de señales).
#     NEXUS_LAB_METRICA = v52: Optuna busca y el reporte ordena con el puntaje de Fase 3 V5.2 (eval_robustez_numba_v5):
#       Sortino 35 (riesgo = pérdidas cerradas) · RF 25 (DD al cierre) · PF 20 · MFE/MAE 10 · WR 10, sin T(t).
#       Piso IS = MIN_OPS_IS_REPORTE (200, sin cambio) y OOS = MIN_OPS_OOS_REPORTE (3, sin cambio); sin premio por volumen.
#       Columnas descriptivas del reporte (PF, WR, RF, MaxDD, T(Life), RECHAZADO) siguen saliendo de eval_robustez_numba_v6;
#       solo SCORE_TPE_IS (y el valor que maximiza Optuna) es el de V5.2. Filtros eliminatorios idénticos en ambos.
#       Copia LITERAL del evaluador V5.2 (solo cambia el nombre); como ordena en el lugar sus entradas, se le pasan copias.
#       CSV: Reporte_Fase3_WFO_V5.8_{SIMBOLO}_MV52.csv, columna Metrica_F3='v52', sello Busq_* con la métrica.
#     Con METRICA = final | v7 nada cambia: _eval_busqueda devuelve eval_robustez_numba_v6 tal cual (prueba L21).
#     Fase 4 lab todavía NO lee el CSV _MV52 (paso siguiente, fuera de este parche).
#   V0.3 (2026-11-13) — CENSO-F3 + JUEZ-V52 (orden del CRO: "apliquemos los cambios solo en fase 3 y 4", rama lab-v8).
#     NEXUS_LAB_F3_CENSO = 0 (defecto: nada cambia) | 1: antes de borrar la base de Optuna de cada (fold, dirección) se guardan TODAS las
#       pruebas en Censo_Fase3_{SIMBOLO}{sufijo}.csv.gz: número, estado (COMPLETE/PRUNED/FAIL), Azar (número < STARTUP_TRIALS: aproximado,
#       el TPE cuenta todas las pruebas del estudio), parámetros, señales IN/OUT, armado/chasquido y el valor que vio Optuna. Para las
#       completas se vuelve a simular IS (motor estándar) y se agregan Ops_IS, Pips_IS, PF_IS, WR_IS, SF_IS (v6) y V52_IS. Las podadas
#       quedan sin Ops_IS (guardarlo exigiría una escritura más por prueba en la base, lo más caro de Fase 3: H-F3-COSTO-01).
#       El censo es para lectura del CRO y del sistema: Fase 4 no lo lee. No se escribe en modo medición.
#     H-V52-09: en modo medición (_lab_obj) el puntaje de la prueba pasa por _eval_busqueda (antes v6 directo); con final/v7 no cambia nada.
#   V0.4 (2026-11-28) — LAB-V9 (rama lab-v9, nacida de lab-v8 @ 5b70f35; delegación del CRO de las 02:31 Buenos Aires: "todo lo que vos
#     quieras cambiar y probar en código generá otra rama y trabajá libremente sin luz verde"). Origen: orden 088 (la Fase 4 entrena con las
#     mismas operaciones que eligió la Fase 3; el top-100 es casi una sola estrategia) y MAPA-G (orden 089: el gatillo no tiene ventaja propia
#     que persista del IS al OOS). Interruptores nuevos (sin ninguno, el comportamiento y el CSV son los de lab-v8: todo es aditivo y en
#     bloques [LAB-V9]; ninguna línea de Fase_3.py cambia, control L16):
#       NEXUS_LAB_AZAR = 0 (defecto) | 1: columnas Z_Azar_IS, Z_Azar_OOS (y Cob_IS, Cob_OOS) en el reporte: z de las operaciones de cada
#           configuración contra entradas al azar con el mismo lado y las mismas duraciones en la misma ventana, con la corrección por
#           cobertura (v9_azar.py). Descriptivo: no cambia la selección.
#       NEXUS_LAB_DEDUP = 0 (defecto) | u ∈ (0, 1]: lista sin duplicados. Dentro de las TOP_REPORTE de cada (pliegue, dirección), una
#           configuración que repite a otra de mayor rango (fracción ≥ u de sus entradas del IS a 10 velas o menos) sale del reporte; se
#           anota Dup_De en el archivo de descartes. Los rangos se renumeran.
#       NEXUS_LAB_VALIDACION = 0 (defecto) | f ∈ (0, 0.5]: validación interna. Optuna busca solo en los primeros (1 − f) del IS
#           (Ventana_IS = 'busqueda': las columnas *_IS del reporte se miden ahí); el último f del IS mide a cada configuración contra el
#           azar (Ops_Val, Z_Azar_Val, P_Val) y Holm al 5 % sobre las que quedan (sin duplicados si DEDUP está activo) decide Val_Pasa.
#           El reporte trae solo las que pasan; las demás van a Reporte_..._descartes.csv. El OOS no participa de ninguna decisión.
#     Cualquiera activo agrega '_V9' y las marcas _AZ, _VAL<f·100>, _DD<u·100> al nombre del CSV (no pisa los de lab-v8). Fase 4 lab lo
#     lee con NEXUS_LAB_F3_SUFIJO. Límites: los parámetros se releen del texto del reporte (como Fase 4); el z supone que el cambio del
#     precio a d velas tiene la varianza incondicional de la ventana; con VALIDACION la Fase 4 sigue entrenando con todo el IS.
# ==============================================================================
# ==============================================================================
# 📋 BITÁCORA V5.11 (TRAZABILIDAD DEL PRESUPUESTO DE BÚSQUEDA — REFACTORIZACION FASE_3_PARAMETROS, orden del CRO):
#    - El presupuesto de búsqueda queda agrupado en UN bloque (PRESUPUESTO DE BÚSQUEDA) y se estampa en el CSV
#      (columnas Busq_*) junto al sello del tablero: MIN_OPS_IS_REPORTE, MIN_OPS_OOS_REPORTE, N_SIMULACIONES,
#      STARTUP_TRIALS, TOP_REPORTE, RANGO_ARMADO, RANGO_CHASQUIDO y su hash SHA-1 (Busq_Hash).
#    - El literal 3 del umbral OOS (antes escrito dos veces en el cuerpo) pasa a la constante MIN_OPS_OOS_REPORTE = 3 (mismo valor).
#    - Valores fijados por el CRO en esta versión (cambian el comportamiento; los reportes anteriores NO son comparables):
#        MIN_OPS_IS_REPORTE 50 -> 200 · N_SIMULACIONES 5000 -> 20000 · STARTUP_TRIALS 1000 -> 5000.
#      El resto de valores del bloque queda igual que en V5.10. Sin ningún otro cambio de lógica.
#    - Nota: los trials podados cuentan para STARTUP_TRIALS (sampler TPE) pero NO para N_SIMULACIONES (solo completos).
# ==============================================================================
# ==============================================================================
# 📋 BITÁCORA V5.10 (TABLERO ÚNICO — edición programática, ver parche_fase3_tablero.py y Fase_3.tablero.diff):
#    - N_FOLDS, RATIO_TRAIN_TEST y MEMORIA_FIFO ya NO se definen acá: se importan de nexus_tablero.py (Axioma 3; cierra H-12).
#    - La geometría de folds (IS/OOS) sale de TAB.geometria(N_total): una sola fórmula para Fase 3, Fase 4 y Fase 4.5.
#    - RESERVA CIEGA: TAB.recortar() descarta el tramo final reservado ANTES de construir cualquier matriz. Con RESERVA_FINAL=0
#      (default) el comportamiento es idéntico a V5.9.
#    - El CSV de salida lleva columnas de sello (Tab_*). Nombre del archivo SIN cambios (contrato V5.8 con Fase 4, Axioma 2).
#    - Sin ningún otro cambio de lógica. Cambiar el tablero invalida resultados previos: volver a correr Fase 3.
# ==============================================================================
# ==============================================================================
# 🧠 FASE 3: EL ORÁCULO OHLC DESACOPLADO (MOTORES L/S INDEPENDIENTES)
# ⚡ BATCH MULTI-SÍMBOLO CON TPE BAYESIANO DINÁMICO CONDICIONAL "TREE-BRANCHING"
# ⚙️ V5.9 CONSOLIDADA — EXPANSIVA: (5 FAMILIAS X 3 TFs) OOS D.R.Y
# ==============================================================================
# 📋 BITÁCORA MLOPS INYECTADA V5.7:
#    - [THIRD WAY] Arquitectura Bayesiana Jerárquica OOS (Zero Dead-Prune Error).
#    - Buffer MLL Numba protegido a `(N_Velas // 2) + 5` GIL Open Loop True.
#    - Asimilador Target "Vida Virtuosa T(Life)" y Matrix Spreads SSOT Institucional.
# ==============================================================================
# 📋 BITÁCORA DE CONSOLIDACIÓN V5.7.1 (Auditoría NEXUS V3.0):
#    - eval_robustez_numba_v6 y MATRIZ_SPREADS/SPREAD_FALLBACK MIGRADOS a
#      nexus_formulas_core.py (SSOT compartido, candidato a reutilizar en
#      Fase 4). El EA MQL5 no importa este módulo — acoplamiento unidireccional
#      vía export D.R.Y (Axioma 2), sin riesgo de desincronizar estático/dinámico.
#    - N_JOBS=32 hardcodeado REEMPLAZADO por autocalibrar_n_jobs_optuna()
#      por-fold: mide dimensión REAL de las matrices compartidas por fork()
#      (num_metricas × TOTAL_FOLD_LEN), no tamaño de archivo en disco.
#    - edad_gatillo (filtro de frescura de señal del EA en vivo): CERRADO por
#      decisión de diseño de CRO — es un filtro de EJECUCIÓN en tiempo real,
#      no una propiedad a replicar en backtest vela-a-vela. Sin código.
#    - FAMILIAS_A_EVALUAR (asimetría de autoinclusión de métrica base cruda
#      en familia 'FPP' vs las otras 4): CERRADO — intencionalidad confirmada
#      por CRO. Sin cambio.
#    - [C1-Saturador] Alineación Topológica EA: rolling_median ya no recorta a
#      abs(>5.0), validando signos direccionales (>=0.0 / <=0.0). obtener_extremos
#      separa tracking min/max basado en polaridad final de ciclo.
#    - [M1-B Phantom] Injectado phantom_arr: omite incrementos espurios t_gain/loss.
#    - [A2-A4 Telemetría] Inclusión Simbolo, Versioning SSoT, Reemplazo 0.0->RECHAZADO.
# ==============================================================================
# 📋 BITÁCORA DE CONSOLIDACIÓN V5.8 (Auditoría NEXUS — Turno 5/8):
#    - [T5-H1 CERRADO — BLOQUEANTE MÁXIMO RESUELTO] Bug crítico de presupuesto
#      de simulaciones: `run_opt_L`/`run_opt_S` calculaban
#      `target_completas = N_SIMULACIONES // N_JOBS` y lo cotejaban contra
#      `local_study.trials`, que es el conteo GLOBAL compartido vía SQLite
#      (no un conteo local del worker). Resultado real: el enjambre se
#      detenía al alcanzar `N_SIMULACIONES / N_JOBS` trials completos —
#      NO `N_SIMULACIONES` como declaraba el comentario original ("Garantiza
#      N simulaciones COMPLETAS"). Con N_JOBS≥5, el objetivo real podía caer
#      por debajo de STARTUP_TRIALS=1000, degradando TPE a muestreo
#      aleatorio puro sin ningún síntoma visible. CORREGIDO: el objetivo ya
#      no se divide por N_JOBS — el conteo global se coteja contra el total
#      real deseado. Aplicado idéntico en ambas ramas (Long/Short).
#    - [T5-H_SSOT CERRADO] La fórmula T(t) per-trade, antes reimplementada
#      inline en `simular_motor_long_T`/`simular_motor_short_T` (idéntica a
#      la de Fase_4.py), ahora se importa desde
#      `nexus_formulas_core.calcular_t_score_trade_numba` — cierra la
#      violación de Axioma 3 (S.S.O.T.) confirmada en auditoría cruzada
#      Turno 5 ↔ Turno 6. Numba permite inlining de funciones @njit sin
#      penalidad de performance.
#    - [T5-Doc CERRADO] Documentado explícitamente el mecanismo de
#      auto-exclusión temporal por `shift` en `rolling_median_causal_numba`
#      — verificado sin fuga temporal en auditoría (rastreo completo), pero
#      el mecanismo no es evidente a primera lectura y merece nota
#      explicativa para futuros auditores.
#    - [Estampado FORMULAS_CORE_VERSION] Confirmado: ya se importaba y
#      estampaba correctamente en el CSV de salida (columna 'Core_Ver').
#      Sin cambios necesarios en este punto — el pendiente crítico
#      equivalente detectado en Fase_4.py se resuelve en su propio turno.
#    - [Reserva ABIERTA, no resuelta aquí] `min_trades=3` en la validación
#      OOS permanece sin cambio — pendiente de decisión del CRO sobre si
#      debe elevarse, dado que Fase 4 re-filtra con MIN_OPS_OOS_EXPORT=30
#      antes de exportar al EA. No se asume unilateralmente cuál es el
#      valor correcto.
# ==============================================================================
# 📋 BITÁCORA DE CONSOLIDACIÓN V5.9 (Auditoría Integral NEXUS — Octubre 2026):
#    - [C1 CERRADO — CRÍTICO] Corrección de flags Fastmath en LLVM:
#      `rolling_median_causal_numba` utilizaba `fastmath=True`, habilitando el flag
#      `nnan` ("No NaNs") en LLVM. Esto provocaba que `np.isnan(val)` y
#      `not np.isnan(shifted[i])` se plegaran incorrectamente a False/True,
#      propagando NaN por todo `sat_inf` y bloqueando por completo la apertura de
#      trades Long (0 trades IS -> podados todos los trials Long).
#      CORREGIDO: Se restringe fastmath al conjunto seguro sin 'nnan' ni 'ninf':
#      `fastmath={'reassoc', 'nsz', 'arcp', 'contract', 'afn'}`.
#      Se agrega aserción de regresión en el warm-up JIT.
#    - [A1 CERRADO — ALTO] Guarda de corte por podas masivas (Anti-Hang):
#      En `run_opt_L` y `run_opt_S`, el bucle `while True` evaluaba únicamente
#      `TrialState.COMPLETE >= N_SIMULACIONES`. Ante combinaciones con podas del
#      100% (TrialPruned no incrementa COMPLETE), el enjambre quedaba colgado
#      indefinidamente. CORREGIDO: Se incorpora techo absoluto de simulaciones
#      `max_trials_totales = N_SIMULACIONES * 20` para terminar ordenadamente.
#    - [A2 CERRADO — ALTO] Eliminación de cuello de botella I/O en SQLite:
#      `[t for t in local_study.trials if ...]` deserializaba la base entera cada
#      10 trials por worker (costo cuadrático O(N^2)). CORREGIDO: Se sustituye por
#      `len(local_study.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)))`
#      reduciendo la latencia de serialización de ~460ms a ~3ms por consulta.
#    - [A3 CERRADO — ALTO] Resiliencia de Workers ante contención de SQLite:
#      El bloque try/except envolvía el `while True` completo; un error transitorio
#      de SQLite (e.g. database locked) mataba al worker permanentemente.
#      CORREGIDO: Se implementa try/except por iteración con reintentos y
#      backoff progresivo (hasta 5 reintentos), y validación post-pool alertando
#      si el número de trials completados fue inferior a N_SIMULACIONES.
#    - [M3 CERRADO — MEDIO] Limpieza activa de SQLite en `/dev/shm`:
#      Se añade remoción explícita (`os.remove`) de las bases temporales (.db,
#      -shm, -wal) al finalizar cada estudio (Long y Short), liberando la RAM
#      física de tmpfs y evitando la reducción acumulativa de MemAvailable.
#    - [M5 CERRADO — MEDIO] Unificación de firmas JIT en warm-up:
#      El calentamiento inicial utilizaba float64 (`1.2`, `100.0`) mientras que
#      los workers invocaban con `float32`. CORREGIDO: Se castea a `np.float32`
#      en la compilación seca para asegurar una única firma compilada.
#    - [M1 CERRADO — MEDIO] Blindaje de paridad Phantom y Parquet ausente:
#      Se erradica el fallback silencioso `if 'Phantom' in df` por una excepción
#      estricta `RuntimeError` (Códex M1-B). Se añade log de advertencia en caso
#      de no encontrar el parquet del símbolo antes de saltar.
#    - [B7 CERRADO — HIGIENE] Código muerto y excepciones desnudas:
#      Eliminados imports sin uso (`sys`, `math`, `traceback`), eliminadas
#      variables muertas (`idx_in_L`, `idx_in_S`) y tipado de `except OSError:`.
#    - [REGISTRO DE RESERVAS Y HALLAZGOS METODOLÓGICOS (AUDITORÍA 2026)]:
#      * [M2 - Reserva CRO]: Umbral `min_trades=3` en OOS se conserva; se deja
#        constancia de que neutraliza el castigo `n_factor` (vale 1.0 para n>=3)
#        a la espera de la directiva formal de armonización con Fase 4 (umbral 30).
#      * [M4 - Nota Metodológica WFO]: Se documenta que el OOS de Fold 0 forma
#        parte del Train de Fold 1; no deben promediarse como folds independientes.
#      * [M6 - Consulta CRO]: Velas fantasma modulan `t_gain`/`t_loss`; aperturas
#        y cierres en velas sintéticas permanecen según diseño original.
#      * [B1-B3 - HPC Core]: Notas sobre os.cpu_count() en containers, doble
#        descuento de RAM en autocalibración y redundancia columnar 17x en 2D.
#      * [CONTRATO V5.8 CSV]: El artefacto de salida conserva el nombre
#        `Reporte_Fase3_WFO_V5.8_{SIMBOLO}.csv` para estricta compatibilidad con
#        los importadores de Fase 4 (Axioma 2).
# ==============================================================================

import os
import gc
import time
import multiprocessing as mp
import sqlite3
import logging
import warnings
from optuna.exceptions import ExperimentalWarning
from optuna.trial import TrialState

# 🛠️ SISTEMA DE LOGGING Y LIMPIEZA
logging.basicConfig(filename='errores_fase3_V5_9.log', filemode='a', format='%(asctime)s - [%(levelname)s] - %(message)s', level=logging.INFO)
logging.captureWarnings(True)
logger = logging.getLogger("Oraculo_V5")

warnings.filterwarnings("ignore", category=ExperimentalWarning)
warnings.filterwarnings("ignore", message=".*IProgress not found.*")
warnings.filterwarnings("ignore", category=UserWarning, module="optuna")
warnings.simplefilter('ignore', category=UserWarning)

try:
    from numba.core.errors import NumbaWarning
    warnings.simplefilter('ignore', category=NumbaWarning)
except ImportError:
    pass

import pandas as pd
import numpy as np
from numba import njit, set_num_threads
import optuna
from optuna.samplers import TPESampler
from optuna.storages import RDBStorage

# 🛡️ [FIX T5-H_SSOT] Se importa calcular_t_score_trade_numba — ÚNICA fuente
# de la fórmula T(t) per-trade. Ya no se reimplementa localmente.
from nexus_formulas_core import (
    eval_robustez_numba_v6, MATRIZ_SPREADS, SPREAD_FALLBACK,
    autocalibrar_n_jobs_optuna, FORMULAS_CORE_VERSION,
    calcular_t_score_trade_numba
)

import v7_metricas as V7
import nexus_tablero as TAB   # [TABLERO] fuente única de folds / IS-OOS / reserva ciega / MEMORIA_FIFO
import hashlib, json

optuna.logging.set_verbosity(optuna.logging.WARNING)
set_num_threads(1)

# ---------------------------------------------------------------- LAB-V7: interruptores
LAB_METRICA = os.environ.get('NEXUS_LAB_METRICA', 'final')
assert LAB_METRICA in ('final', 'v7', 'v52'), f"NEXUS_LAB_METRICA invalido: {LAB_METRICA}"
LAB_V7 = (LAB_METRICA == 'v7')
LAB_V52 = (LAB_METRICA == 'v52')   # [F3-V52] puntaje de Fase 3 V5.2
LAB_MEDIR = int(os.environ.get('NEXUS_LAB_F3_MEDIR', '0'))
LAB_F3_CENSO = os.environ.get('NEXUS_LAB_F3_CENSO', '0')   # [CENSO-F3] 0 = sin censo (defecto) | 1 = censo de todas las pruebas
assert LAB_F3_CENSO in ('0', '1'), f"NEXUS_LAB_F3_CENSO invalido: {LAB_F3_CENSO}"
LAB_F3_CENSO = (LAB_F3_CENSO == '1')
assert LAB_MEDIR >= 0
LAB_V7_OPCION = 'A'; LAB_V7_R = 20
SUF_CSV_LAB = '_MV7' if LAB_V7 else ('_MV52' if LAB_V52 else '')
# ---------------------------------------------------------------- [LAB-V9] interruptores (defecto: nada cambia)
LAB_AZAR = os.environ.get('NEXUS_LAB_AZAR', '0'); assert LAB_AZAR in ('0', '1'), f"NEXUS_LAB_AZAR invalido: {LAB_AZAR}"; LAB_AZAR = (LAB_AZAR == '1')
LAB_VALIDACION = float(os.environ.get('NEXUS_LAB_VALIDACION', '') or 0.0); assert 0.0 <= LAB_VALIDACION <= 0.5, f"NEXUS_LAB_VALIDACION fuera de [0, 0.5]: {LAB_VALIDACION}"
LAB_DEDUP = float(os.environ.get('NEXUS_LAB_DEDUP', '') or 0.0); assert 0.0 <= LAB_DEDUP <= 1.0, f"NEXUS_LAB_DEDUP fuera de [0, 1]: {LAB_DEDUP}"
LAB_V9 = LAB_AZAR or LAB_VALIDACION > 0.0 or LAB_DEDUP > 0.0
if LAB_V9:
    import v9_azar as AZ
    SUF_CSV_LAB = SUF_CSV_LAB + AZ.sufijo_f3(LAB_AZAR, LAB_VALIDACION, LAB_DEDUP)

# ---------------------------------------------------------------- [F3-V52] evaluador de búsqueda
# Copia LITERAL del evaluador de Fase3OptunaV5.2SQLite.ipynb (solo cambia el nombre). Ordena en el lugar sus entradas:
# por eso _eval_busqueda le pasa COPIAS (los arreglos de la simulación no se tocan).
@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)   # solo Python (puntaje de búsqueda): fastmath permitido (§2.4)
def eval_robustez_numba_v5_lab(mfe_lst, mae_lst, prof_lst, min_trades):
    n = len(prof_lst)
    if n < min_trades:
        return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0

    sum_prof = 0.0; sum_neg_sq = 0.0; ganadores = 0
    sum_ganancias = 0.0; perdedores_sum = 0.0
    cum_equity = 0.0; peak = 0.0; max_dd = 0.0

    for i in range(n):
        p = prof_lst[i]
        sum_prof += p
        if p > 0:
            ganadores += 1; sum_ganancias += p
        else:
            perdedores_sum += np.abs(p); sum_neg_sq += p * p
        cum_equity += p
        if cum_equity > peak: peak = cum_equity
        dd = peak - cum_equity
        if dd > max_dd: max_dd = dd

    prof_lst.sort()
    mfe_lst.sort()
    mae_lst.sort()

    if n % 2 == 1:
        med_prof = prof_lst[n // 2]
        med_mfe = mfe_lst[n // 2]
        med_mae = mae_lst[n // 2]
    else:
        med_prof = (prof_lst[(n // 2) - 1] + prof_lst[n // 2]) / 2.0
        med_mfe = (mfe_lst[(n // 2) - 1] + mfe_lst[n // 2]) / 2.0
        med_mae = (mae_lst[(n // 2) - 1] + mae_lst[n // 2]) / 2.0

    if med_prof <= 0.05 or sum_ganancias <= perdedores_sum or med_mfe <= 0.0:
        return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0

    avg_prof = sum_prof / n
    win_rate = (ganadores / n) * 100.0
    pf = sum_ganancias / (perdedores_sum + 0.01)

    efic = (med_prof / med_mfe) * 100.0
    ratio_mfe_mae = med_mfe / (np.abs(med_mae) + 0.01)

    downside_std = np.sqrt(sum_neg_sq / max(n, 1))
    if downside_std < 0.01: downside_std = 0.01

    sortino = avg_prof / downside_std

    if max_dd > 0.0: rf = cum_equity / max_dd
    elif max_dd == 0.0 and cum_equity > 0.0: rf = 8.0
    else: rf = 0.0

    s_sortino = min(max(sortino, 0.0) / 2.5, 1.0)
    s_rf      = min(max(rf, 0.0) / 4.0, 1.0)
    s_pf      = min(max(pf - 1.0, 0.0) / 1.0, 1.0)
    s_mfe     = min(max(ratio_mfe_mae, 0.0) / 3.0, 1.0)
    s_wr      = win_rate / 100.0

    n_factor = min(np.sqrt(n) / np.sqrt(min_trades), 1.0)

    score_base = (s_sortino * 35.0) + (s_rf * 25.0) + (s_pf * 20.0) + (s_mfe * 10.0) + (s_wr * 10.0)
    score_final = score_base * n_factor

    return score_final, med_mfe, med_mae, med_prof, efic, ratio_mfe_mae, win_rate, pf, max_dd, rf, n, sortino

def _eval_busqueda(mfe, mae, prof, tsc, min_trades):
    """[F3-V52] Evaluador de la búsqueda y del reporte. METRICA final|v7: eval_robustez_numba_v6 sin cambios.
    METRICA v52: misma tupla de v6, con r[0] (el puntaje) reemplazado por el puntaje V5.2."""
    r = eval_robustez_numba_v6(mfe, mae, prof, tsc, min_trades)
    if not LAB_V52: return r
    return (eval_robustez_numba_v5_lab(mfe.copy(), mae.copy(), prof.copy(), min_trades)[0],) + tuple(r[1:])

t_global_start = time.perf_counter()
print("🚀 [Fase 3 HPC V5.9] Iniciando Oráculo Causal Condicional (Expansión WFO Bayes Tree)...")

# ==============================================================================
# 🎛️ TABLERO DE CONTROL MULTI-SÍMBOLO EXTREMO
# ==============================================================================
LISTA_SIMBOLOS =  ['EURUSDm', 'EURJPYm', 'EURCADm', 'EURAUDm', 'EURGBPm', 'EURCHFm', 'EURNZDm',
                  'GBPUSDm', 'GBPAUDm', 'GBPNZDm', 'GBPCHFm', 'GBPCADm', 'GBPJPYm',
                  'AUDJPYm', 'AUDUSDm', 'AUDNZDm', 'AUDCADm', 'AUDCHFm',
                  'NZDJPYm', 'NZDUSDm', 'NZDCHFm', 'NZDCADm',
                  'USDCADm', 'USDJPYm', 'USDCHFm', 'CADCHFm', 'CADJPYm', 'CHFJPYm']

# LAB-V7 (2026-11-06): lista de símbolos desde el tablero (NEXUS_LAB_SIMBOLOS="EURUSDm,GBPUSDm"); vacío = lista completa de arriba.
if os.environ.get('NEXUS_LAB_SIMBOLOS', '').strip():
    _lab_sel = [s.strip() for s in os.environ['NEXUS_LAB_SIMBOLOS'].split(',') if s.strip()]
    _lab_mal = [s for s in _lab_sel if s not in LISTA_SIMBOLOS]
    if _lab_mal: raise SystemExit(f"NEXUS_LAB_SIMBOLOS: símbolos desconocidos {_lab_mal}")
    LISTA_SIMBOLOS = _lab_sel

# 🛡️ GATING Y LIMITES HPC BATCH
# ------------------------------------------------------------------------------
# 🔎 PRESUPUESTO DE BÚSQUEDA (V5.11) — se estampa completo en el CSV (columnas Busq_*)
# ------------------------------------------------------------------------------
MIN_OPS_IS_REPORTE = 200       # mínimo de operaciones IS: poda en el objetivo de Optuna y filtro del reporte
MIN_OPS_OOS_REPORTE = 3        # mínimo de operaciones OOS para puntuar (antes literal 3, dos veces)
N_SIMULACIONES = 20000         # trials COMPLETOS objetivo por (fold, dirección); tope de evaluados = N_SIMULACIONES * 20
STARTUP_TRIALS = 5000          # trials aleatorios iniciales del TPE (cuentan completos Y podados)
# LAB-V7: presupuesto desde el tablero (vacío = valores de arriba). Se estampa igual en el CSV (Busq_*).
if os.environ.get('NEXUS_LAB_N_SIM', '').strip(): N_SIMULACIONES = int(os.environ['NEXUS_LAB_N_SIM'])
if os.environ.get('NEXUS_LAB_STARTUP', '').strip(): STARTUP_TRIALS = int(os.environ['NEXUS_LAB_STARTUP'])
TOP_REPORTE = 100
if LAB_MEDIR:   # LAB-V7: modo de medición de costo (no cambia nada si LAB_MEDIR = 0)
    N_SIMULACIONES = LAB_MEDIR; STARTUP_TRIALS = max(1, LAB_MEDIR // 2); TOP_REPORTE = 10
RANGO_ARMADO    = (0.10, 0.98, 0.02)
RANGO_CHASQUIDO = (0.04, 0.90, 0.02)
# ------------------------------------------------------------------------------
MEMORIA_FIFO = TAB.MEMORIA_FIFO   # [TABLERO] no editar acá: nexus_tablero.py
N_FOLDS = TAB.N_FOLDS   # [TABLERO] no editar acá: nexus_tablero.py
RATIO_TRAIN_TEST = TAB.RATIO_TRAIN_TEST   # [TABLERO] no editar acá: nexus_tablero.py

def sello_busqueda():
    """Columnas de trazabilidad del presupuesto de búsqueda (todas las filas del CSV llevan el mismo valor)."""
    _p = {'min_ops_is': MIN_OPS_IS_REPORTE, 'min_ops_oos': MIN_OPS_OOS_REPORTE, 'n_sim': N_SIMULACIONES,
          'startup': STARTUP_TRIALS, 'top': TOP_REPORTE, 'r_arm': list(RANGO_ARMADO), 'r_chq': list(RANGO_CHASQUIDO)}
    if LAB_V52: _p['metrica'] = 'v52'   # [F3-V52] solo en v52: con final/v7 el hash queda igual que antes
    _h = hashlib.sha1(json.dumps(_p, sort_keys=True).encode('utf-8')).hexdigest()[:16]
    return {'Busq_Min_Ops_IS': MIN_OPS_IS_REPORTE, 'Busq_Min_Ops_OOS': MIN_OPS_OOS_REPORTE, 'Busq_N_Sim': N_SIMULACIONES,
            'Busq_Startup': STARTUP_TRIALS, 'Busq_Top': TOP_REPORTE, 'Busq_Hash': _h}

# 🔥 INYECCIÓN MACRO EXPANDIDA V5.7 (Condiciones Paramétricas 5x3x2 Dimensional)
FAMILIAS_A_EVALUAR = {
    'FPP':       ['FPP', 'FPP_V', 'FPP_A', 'Z_FPP', 'Z_FPP_V', 'Z_FPP_A'],
    'Int_Area':  ['Int_V', 'Int_A', 'Z_Int_Area', 'Z_Int_V', 'Z_Int_A'],
    'Int_V':     ['Int_A', 'Z_Int_V', 'Z_Int_A'],
    'Int2_Area': ['Int2_V', 'Int2_A', 'Z_Int2_Area', 'Z_Int2_V', 'Z_Int2_A'],
    'Int2_V':    ['Int2_A', 'Z_Int2_V', 'Z_Int2_A']
}
TFS_A_EVALUAR = ['Fast', 'Mid', 'Slow']
PERIODOS_Z_A_EVALUAR = [30, 60, 120, 240, 330, 500]
RES_A_EVALUAR = ['30', '60', '120', '240']


# ==============================================================================
# 🚀 CORE MLOps JIT: SILICIO ACELERADO Y T-LIFE INYECCIÓN SCORING P3
# ==============================================================================

# 🛡️ [FIX C1] Fastmath explícito sin 'nnan' ni 'ninf' para prevenir que LLVM
# pliegue `np.isnan` a False. Preserva comportamiento determinista de centinelas NaN.
@njit(cache=True, fastmath={'reassoc', 'nsz', 'arcp', 'contract', 'afn'}, boundscheck=False, nogil=True)
def rolling_median_causal_numba(extremos_ciclo, direction=1, memoria_fifo=100, min_periods=5):
    """
    Mediana rodante causal (FIFO) sobre picos de ciclo, usada como saturador
    de armado/chasquido.

    🛡️ [DOC T5-Doc] MECANISMO DE AUTO-EXCLUSIÓN TEMPORAL — verificado sin
    fuga causal en auditoría (Turno 5, rastreo completo línea por línea):

    1. El bucle principal calcula `result[i]` usando la ventana FIFO
       ACUMULADA HASTA `i` inclusive (mediana de hasta `memoria_fifo` picos
       ya observados).
    2. El bloque `shifted[1:] = result[:-1]` desplaza esa serie UNA posición
       hacia adelante: el saturador efectivo en la posición `i` queda
       construido exclusivamente con picos de ciclos `< i`, EXCLUYENDO
       explícitamente el propio ciclo `i` de su propio umbral.
    3. Esto es lo que garantiza que, al indexar este saturador con
       `ciclos_global[start_train:end_test]` (ver bucle de folds más abajo,
       construido sobre TRAIN+TEST concatenados), un ciclo activo `c` en
       la ventana TRAIN jamás pueda indexar contra información de ciclos
       cerrados en la ventana TEST — el shift lo hace estructuralmente
       imposible, no por casualidad de los límites de slicing.
    4. La continuidad de la memoria FIFO cruzando la frontera train→test es
       INTENCIONAL: replica el comportamiento real del EA en vivo
       (`ObtenerSatCausalOptimizada`), que tampoco resetea su memoria de
       ciclos al cruzar una frontera arbitraria de backtest.
    """
    n = len(extremos_ciclo); result = np.full(n, np.nan, dtype=np.float32); window = np.empty(memoria_fifo, dtype=np.float32)
    count = 0; idx = 0
    for i in range(n):
        val = extremos_ciclo[i]
        if not np.isnan(val): 
            if (direction == 1 and val >= 0.0) or (direction == -1 and val <= 0.0):
                window[idx] = val; idx = (idx + 1) % memoria_fifo; count = min(count + 1, memoria_fifo)
        if count >= min_periods:
            temp = window[:count].copy(); temp.sort()
            if count % 2 == 1: result[i] = temp[count // 2]
            else: result[i] = (temp[(count // 2) - 1] + temp[count // 2]) / 2.0
    shifted = np.full(n, np.nan, dtype=np.float32)
    if n > 0: shifted[1:] = result[:-1]
    last = np.nan
    for i in range(n):
        if not np.isnan(shifted[i]): last = shifted[i]
        if not np.isnan(last): result[i] = last
        else: result[i] = 10.0 if direction == 1 else -10.0
    return result

@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)
def simular_motor_long_T(signos_in, extremo_in, sat_inf_in, acum_in, signos_out, extremo_out, sat_sup_out, acum_out, opens_arr, highs_arr, lows_arr, phantom_arr, pips_mult, n_velas, armado_in, chasquido_in, armado_out, chasquido_out, spread_pips):
    pos_L = 0; p_in_L = 0.0; max_L = 0.0; min_L = 0.0
    t_gain_L = 0.0; t_loss_L = 0.0
    
    max_trades = (n_velas // 2) + 5
    mfe_L = np.empty(max_trades, dtype=np.float32); mae_L = np.empty(max_trades, dtype=np.float32)
    prof_L = np.empty(max_trades, dtype=np.float32); tscore_L = np.empty(max_trades, dtype=np.float32) 
    cnt_L = 0

    for i in range(1, n_velas - 1):
        if pos_L == 1:
            if highs_arr[i] > max_L: max_L = highs_arr[i]
            if lows_arr[i] < min_L: min_L = lows_arr[i]
            
            if phantom_arr[i] == 0.0:
                prof_vela_vivente = ((opens_arr[i] - p_in_L) * pips_mult) - spread_pips
                if prof_vela_vivente > 0.0: t_gain_L += 1.0
                else: t_loss_L += 1.0

            if signos_out[i] > 0 and extremo_out[i] >= (sat_sup_out[i] * armado_out) and acum_out[i] <= (extremo_out[i] * (1.0 - chasquido_out)):
                prof_bruto = (opens_arr[i+1] - p_in_L) * pips_mult
                mfe_actual = (max_L - p_in_L) * pips_mult; mae_actual = (min_L - p_in_L) * pips_mult

                if cnt_L < max_trades:
                    mfe_L[cnt_L] = max(mfe_actual, prof_bruto); mae_L[cnt_L] = min(mae_actual, prof_bruto)
                    prof_neta = prof_bruto - spread_pips; prof_L[cnt_L] = prof_neta
                    # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida
                    tscore_L[cnt_L] = calcular_t_score_trade_numba(mfe_L[cnt_L], mae_L[cnt_L], prof_neta, t_gain_L, t_loss_L, spread_pips)
                    cnt_L += 1
                pos_L = 0

        elif pos_L == 0:
            if signos_in[i] < 0 and extremo_in[i] <= (sat_inf_in[i] * armado_in) and acum_in[i] >= (extremo_in[i] * (1.0 - chasquido_in)):
                pos_L = 1; p_in_L = opens_arr[i+1]; max_L = p_in_L; min_L = p_in_L; t_gain_L = 0.0; t_loss_L = 0.0

    if pos_L == 1 and cnt_L < max_trades:
        prof_bruto = (opens_arr[n_velas - 1] - p_in_L) * pips_mult; mfe_actual = (max_L - p_in_L) * pips_mult; mae_actual = (min_L - p_in_L) * pips_mult
        mfe_L[cnt_L] = max(mfe_actual, prof_bruto); mae_L[cnt_L] = min(mae_actual, prof_bruto); prof_neta = prof_bruto - spread_pips; prof_L[cnt_L] = prof_neta
        # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida (cierre forzado de fin de ventana)
        tscore_L[cnt_L] = calcular_t_score_trade_numba(mfe_L[cnt_L], mae_L[cnt_L], prof_neta, t_gain_L, t_loss_L, spread_pips)
        cnt_L += 1

    return mfe_L[:cnt_L], mae_L[:cnt_L], prof_L[:cnt_L], tscore_L[:cnt_L]

@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)
def simular_motor_short_T(signos_in, extremo_in, sat_sup_in, acum_in, signos_out, extremo_out, sat_inf_out, acum_out, opens_arr, highs_arr, lows_arr, phantom_arr, pips_mult, n_velas, armado_in, chasquido_in, armado_out, chasquido_out, spread_pips):
    pos_S = 0; p_in_S = 0.0; max_S = 0.0; min_S = 0.0
    t_gain_S = 0.0; t_loss_S = 0.0

    max_trades = (n_velas // 2) + 5
    mfe_S = np.empty(max_trades, dtype=np.float32); mae_S = np.empty(max_trades, dtype=np.float32)
    prof_S = np.empty(max_trades, dtype=np.float32); tscore_S = np.empty(max_trades, dtype=np.float32)
    cnt_S = 0

    for i in range(1, n_velas - 1):
        if pos_S == -1:
            if highs_arr[i] > max_S: max_S = highs_arr[i]
            if lows_arr[i] < min_S: min_S = lows_arr[i]

            if phantom_arr[i] == 0.0:
                prof_vela_vivente = ((p_in_S - opens_arr[i]) * pips_mult) - spread_pips
                if prof_vela_vivente > 0.0: t_gain_S += 1.0
                else: t_loss_S += 1.0

            if signos_out[i] < 0 and extremo_out[i] <= (sat_inf_out[i] * armado_out) and acum_out[i] >= (extremo_out[i] * (1.0 - chasquido_out)):
                prof_bruto = (p_in_S - opens_arr[i+1]) * pips_mult
                mfe_actual = (p_in_S - min_S) * pips_mult; mae_actual = (p_in_S - max_S) * pips_mult

                if cnt_S < max_trades:
                    mfe_S[cnt_S] = max(mfe_actual, prof_bruto); mae_S[cnt_S] = min(mae_actual, prof_bruto)
                    prof_neta = prof_bruto - spread_pips; prof_S[cnt_S] = prof_neta
                    # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida
                    tscore_S[cnt_S] = calcular_t_score_trade_numba(mfe_S[cnt_S], mae_S[cnt_S], prof_neta, t_gain_S, t_loss_S, spread_pips)
                    cnt_S += 1
                pos_S = 0

        elif pos_S == 0:
            if signos_in[i] > 0 and extremo_in[i] >= (sat_sup_in[i] * armado_in) and acum_in[i] <= (extremo_in[i] * (1.0 - chasquido_in)):
                pos_S = -1; p_in_S = opens_arr[i+1]; max_S = p_in_S; min_S = p_in_S; t_gain_S = 0.0; t_loss_S = 0.0

    if pos_S == -1 and cnt_S < max_trades:
        prof_bruto = (p_in_S - opens_arr[n_velas - 1]) * pips_mult; mfe_actual = (p_in_S - min_S) * pips_mult; mae_actual = (p_in_S - max_S) * pips_mult
        mfe_S[cnt_S] = max(mfe_actual, prof_bruto); mae_S[cnt_S] = min(mae_actual, prof_bruto); prof_neta = prof_bruto - spread_pips; prof_S[cnt_S] = prof_neta
        # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida (cierre forzado de fin de ventana)
        tscore_S[cnt_S] = calcular_t_score_trade_numba(mfe_S[cnt_S], mae_S[cnt_S], prof_neta, t_gain_S, t_loss_S, spread_pips)
        cnt_S += 1

    return mfe_S[:cnt_S], mae_S[:cnt_S], prof_S[:cnt_S], tscore_S[:cnt_S]

# LAB-V7: kernels con índices de entrada/salida (copias de los anteriores; 4 primeras salidas idénticas)
@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)
def simular_motor_long_T_ix(signos_in, extremo_in, sat_inf_in, acum_in, signos_out, extremo_out, sat_sup_out, acum_out, opens_arr, highs_arr, lows_arr, phantom_arr, pips_mult, n_velas, armado_in, chasquido_in, armado_out, chasquido_out, spread_pips):
    pos_L = 0; p_in_L = 0.0; max_L = 0.0; min_L = 0.0
    t_gain_L = 0.0; t_loss_L = 0.0
    
    max_trades = (n_velas // 2) + 5
    mfe_L = np.empty(max_trades, dtype=np.float32); mae_L = np.empty(max_trades, dtype=np.float32)
    prof_L = np.empty(max_trades, dtype=np.float32); tscore_L = np.empty(max_trades, dtype=np.float32) 
    cnt_L = 0
    ent_L = np.empty(max_trades, dtype=np.int64); sal_L = np.empty(max_trades, dtype=np.int64); idx_ent_L = 0

    for i in range(1, n_velas - 1):
        if pos_L == 1:
            if highs_arr[i] > max_L: max_L = highs_arr[i]
            if lows_arr[i] < min_L: min_L = lows_arr[i]
            
            if phantom_arr[i] == 0.0:
                prof_vela_vivente = ((opens_arr[i] - p_in_L) * pips_mult) - spread_pips
                if prof_vela_vivente > 0.0: t_gain_L += 1.0
                else: t_loss_L += 1.0

            if signos_out[i] > 0 and extremo_out[i] >= (sat_sup_out[i] * armado_out) and acum_out[i] <= (extremo_out[i] * (1.0 - chasquido_out)):
                prof_bruto = (opens_arr[i+1] - p_in_L) * pips_mult
                mfe_actual = (max_L - p_in_L) * pips_mult; mae_actual = (min_L - p_in_L) * pips_mult

                if cnt_L < max_trades:
                    mfe_L[cnt_L] = max(mfe_actual, prof_bruto); mae_L[cnt_L] = min(mae_actual, prof_bruto)
                    prof_neta = prof_bruto - spread_pips; prof_L[cnt_L] = prof_neta
                    # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida
                    tscore_L[cnt_L] = calcular_t_score_trade_numba(mfe_L[cnt_L], mae_L[cnt_L], prof_neta, t_gain_L, t_loss_L, spread_pips)
                    ent_L[cnt_L] = idx_ent_L; sal_L[cnt_L] = i + 1
                    cnt_L += 1
                pos_L = 0

        elif pos_L == 0:
            if signos_in[i] < 0 and extremo_in[i] <= (sat_inf_in[i] * armado_in) and acum_in[i] >= (extremo_in[i] * (1.0 - chasquido_in)):
                pos_L = 1; p_in_L = opens_arr[i+1]; idx_ent_L = i + 1; max_L = p_in_L; min_L = p_in_L; t_gain_L = 0.0; t_loss_L = 0.0

    if pos_L == 1 and cnt_L < max_trades:
        prof_bruto = (opens_arr[n_velas - 1] - p_in_L) * pips_mult; mfe_actual = (max_L - p_in_L) * pips_mult; mae_actual = (min_L - p_in_L) * pips_mult
        mfe_L[cnt_L] = max(mfe_actual, prof_bruto); mae_L[cnt_L] = min(mae_actual, prof_bruto); prof_neta = prof_bruto - spread_pips; prof_L[cnt_L] = prof_neta
        # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida (cierre forzado de fin de ventana)
        tscore_L[cnt_L] = calcular_t_score_trade_numba(mfe_L[cnt_L], mae_L[cnt_L], prof_neta, t_gain_L, t_loss_L, spread_pips)
        ent_L[cnt_L] = idx_ent_L; sal_L[cnt_L] = n_velas - 1
        cnt_L += 1

    return mfe_L[:cnt_L], mae_L[:cnt_L], prof_L[:cnt_L], tscore_L[:cnt_L], ent_L[:cnt_L], sal_L[:cnt_L]

@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)
def simular_motor_short_T_ix(signos_in, extremo_in, sat_sup_in, acum_in, signos_out, extremo_out, sat_inf_out, acum_out, opens_arr, highs_arr, lows_arr, phantom_arr, pips_mult, n_velas, armado_in, chasquido_in, armado_out, chasquido_out, spread_pips):
    pos_S = 0; p_in_S = 0.0; max_S = 0.0; min_S = 0.0
    t_gain_S = 0.0; t_loss_S = 0.0

    max_trades = (n_velas // 2) + 5
    mfe_S = np.empty(max_trades, dtype=np.float32); mae_S = np.empty(max_trades, dtype=np.float32)
    prof_S = np.empty(max_trades, dtype=np.float32); tscore_S = np.empty(max_trades, dtype=np.float32)
    cnt_S = 0
    ent_S = np.empty(max_trades, dtype=np.int64); sal_S = np.empty(max_trades, dtype=np.int64); idx_ent_S = 0

    for i in range(1, n_velas - 1):
        if pos_S == -1:
            if highs_arr[i] > max_S: max_S = highs_arr[i]
            if lows_arr[i] < min_S: min_S = lows_arr[i]

            if phantom_arr[i] == 0.0:
                prof_vela_vivente = ((p_in_S - opens_arr[i]) * pips_mult) - spread_pips
                if prof_vela_vivente > 0.0: t_gain_S += 1.0
                else: t_loss_S += 1.0

            if signos_out[i] < 0 and extremo_out[i] <= (sat_inf_out[i] * armado_out) and acum_out[i] >= (extremo_out[i] * (1.0 - chasquido_out)):
                prof_bruto = (p_in_S - opens_arr[i+1]) * pips_mult
                mfe_actual = (p_in_S - min_S) * pips_mult; mae_actual = (p_in_S - max_S) * pips_mult

                if cnt_S < max_trades:
                    mfe_S[cnt_S] = max(mfe_actual, prof_bruto); mae_S[cnt_S] = min(mae_actual, prof_bruto)
                    prof_neta = prof_bruto - spread_pips; prof_S[cnt_S] = prof_neta
                    # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida
                    tscore_S[cnt_S] = calcular_t_score_trade_numba(mfe_S[cnt_S], mae_S[cnt_S], prof_neta, t_gain_S, t_loss_S, spread_pips)
                    ent_S[cnt_S] = idx_ent_S; sal_S[cnt_S] = i + 1
                    cnt_S += 1
                pos_S = 0

        elif pos_S == 0:
            if signos_in[i] > 0 and extremo_in[i] >= (sat_sup_in[i] * armado_in) and acum_in[i] <= (extremo_in[i] * (1.0 - chasquido_in)):
                pos_S = -1; p_in_S = opens_arr[i+1]; idx_ent_S = i + 1; max_S = p_in_S; min_S = p_in_S; t_gain_S = 0.0; t_loss_S = 0.0

    if pos_S == -1 and cnt_S < max_trades:
        prof_bruto = (p_in_S - opens_arr[n_velas - 1]) * pips_mult; mfe_actual = (p_in_S - min_S) * pips_mult; mae_actual = (p_in_S - max_S) * pips_mult
        mfe_S[cnt_S] = max(mfe_actual, prof_bruto); mae_S[cnt_S] = min(mae_actual, prof_bruto); prof_neta = prof_bruto - spread_pips; prof_S[cnt_S] = prof_neta
        # 🛡️ [FIX T5-H_SSOT] T(t) vía función SSOT compartida (cierre forzado de fin de ventana)
        tscore_S[cnt_S] = calcular_t_score_trade_numba(mfe_S[cnt_S], mae_S[cnt_S], prof_neta, t_gain_S, t_loss_S, spread_pips)
        ent_S[cnt_S] = idx_ent_S; sal_S[cnt_S] = n_velas - 1
        cnt_S += 1

    return mfe_S[:cnt_S], mae_S[:cnt_S], prof_S[:cnt_S], tscore_S[:cnt_S], ent_S[:cnt_S], sal_S[:cnt_S]

@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)
def calcular_extremos_numba(signos_arr, acum_arr, cambios):
    n_velas = len(signos_arr); extremo_arr = np.zeros(n_velas, dtype=np.float32); running_val = 0.0
    for i in range(n_velas):
        if cambios[i] == 1: running_val = acum_arr[i]
        else:
            if signos_arr[i] > 0:
                if acum_arr[i] > running_val: running_val = acum_arr[i]
            else:
                if acum_arr[i] < running_val: running_val = acum_arr[i]
        extremo_arr[i] = running_val
    return extremo_arr

@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)
def calcular_acum_ciclo_numba(metrica_arr, cambios):
    N = len(metrica_arr); out = np.empty(N, dtype=np.float32); running_sum = 0.0
    for i in range(N):
        if cambios[i] == 1: running_sum = metrica_arr[i]
        else: running_sum += metrica_arr[i]
        out[i] = running_sum
    return out

@njit(cache=True, fastmath=True, boundscheck=False, nogil=True)
def obtener_extremos_ciclo_numba(ciclos_id, acum_arr, signos_arr, max_ciclo):
    max_arr = np.full(max_ciclo + 1, np.nan, dtype=np.float32)
    min_arr = np.full(max_ciclo + 1, np.nan, dtype=np.float32)
    temp_max = np.full(max_ciclo + 1, -1e9, dtype=np.float32)
    temp_min = np.full(max_ciclo + 1, 1e9, dtype=np.float32)
    cycle_sign = np.zeros(max_ciclo + 1, dtype=np.int32)
    for i in range(len(ciclos_id)):
        c = ciclos_id[i]; val = acum_arr[i]
        if val > temp_max[c]: temp_max[c] = val
        if val < temp_min[c]: temp_min[c] = val
        cycle_sign[c] = 1 if signos_arr[i] > 0 else -1
    for c in range(max_ciclo + 1):
        if cycle_sign[c] == 1: max_arr[c] = temp_max[c]
        elif cycle_sign[c] == -1: min_arr[c] = temp_min[c]
    return max_arr, min_arr

# 👻 COMPILACIÓN SECA Y TEST DE REGRESIÓN DE FIRMAS (M5 & C1)
_d32 = np.zeros(100, dtype=np.float32)
_dummy_spread = np.float32(1.2)
_dummy_pips_mult = np.float32(100.0)

# 🛡️ [TEST REGRESIÓN C1] Verificar que los centinelas NaN no sean eliminados por LLVM fastmath
_test_extremos = np.array([np.nan, 1.5, np.nan, 2.0, 1.8], dtype=np.float32)
_test_sat = rolling_median_causal_numba(_test_extremos, direction=1, memoria_fifo=10, min_periods=2)
assert not np.isnan(_test_sat[-1]), "🚨 [REGRESIÓN C1] rolling_median_causal_numba propagó NaN por optimización de fastmath!"

_ = simular_motor_long_T(_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_dummy_pips_mult,100,0.5,0.1,0.5,0.1,_dummy_spread)
_ = simular_motor_short_T(_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_dummy_pips_mult,100,0.5,0.1,0.5,0.1,_dummy_spread)
_ = eval_robustez_numba_v6(_d32,_d32,_d32,_d32,5)
_ = eval_robustez_numba_v5_lab(_d32.copy(),_d32.copy(),_d32.copy(),5)   # [F3-V52] compilación previa
_ = simular_motor_long_T_ix(_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_dummy_pips_mult,100,0.5,0.1,0.5,0.1,_dummy_spread)
_ = simular_motor_short_T_ix(_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_d32,_dummy_pips_mult,100,0.5,0.1,0.5,0.1,_dummy_spread)

# ---------------------------------------------------------------- LAB-V7: evaluador Score_v7 y reporte híbrido
def lab_v7_ventana(opens_w, highs_w, lows_w, pm):
    """Arreglos float64 contiguos y escala h, una vez por ventana (no una vez por trial)."""
    O = np.ascontiguousarray(opens_w, dtype=np.float64); H = np.ascontiguousarray(highs_w, dtype=np.float64)
    L = np.ascontiguousarray(lows_w, dtype=np.float64)
    return {'O': O, 'H': H, 'L': L, 'h': V7.escala_h(O, pm)}

def lab_v7_eval(tup, dircode, W, c, pm, R, nt, sigma_sr, n_min, seed):
    """Score_v7 de la tabla de trades `tup` (salida de los kernels _ix). R=0: C3 neutro (objetivo barato de Optuna)."""
    prof = tup[2]; n = len(prof)
    if n < 3: return {'N': n, 'score_v7': 0.0}
    d = np.full(n, dircode, dtype=np.int64)
    return V7.score_v7(d, tup[4], tup[5], prof.astype(np.float64), W['O'], W['H'], W['L'], W['O'], pm, c, nt=nt, sigma_sr=sigma_sr,
                       opcion=LAB_V7_OPCION, rng=np.random.default_rng(seed), R=R, n_min=n_min, h=W['h'])

LAB_T_TOP = []   # segundos de Score_v7 completo (R=20) por candidato del top (modo de medición)

def lab_sigma_sr(study):
    """Desvío del Sharpe de alfa entre los trials completos (insumo del DSR deflactado) y N_t real."""
    srs = [t.user_attrs['sr'] for t in study.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)) if 'sr' in t.user_attrs]
    return (float(np.std(srs, ddof=1)) if len(srs) > 1 else 0.0), len(srs)

def lab_resumen_tiempos(study, etiqueta, n_jobs):
    tr = study.get_trials(deepcopy=False); n_tot = len(tr); n_ok = len(study.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)))
    a = {k: [t.user_attrs[k] for t in tr if k in t.user_attrs] for k in ('t_sim', 't_fin', 't_v7')}
    if not a['t_sim']: print(f"   ⏱️ [{etiqueta}] sin tiempos registrados"); return
    m = {k: 1e3 * float(np.mean(v)) for k, v in a.items()}
    top = (1e3 * float(np.mean(LAB_T_TOP))) if LAB_T_TOP else float('nan')
    ratio = max(n_ok / max(n_tot, 1), 1e-3); tot_est = min(20000 / ratio, 400000)
    print(f"   ⏱️ [{etiqueta}] trials evaluados={n_tot} completos={n_ok} | ms/trial: simulación={m['t_sim']:.2f} | Score_final={m['t_fin']:.3f} | Score_v7(R=0)={m['t_v7']:.2f} | Score_v7 completo(R=20, por candidato del top)={top:.1f}")
    for nom, tm in (('final', m['t_fin']), ('v7', m['t_v7'])):
        seg = tot_est * (m['t_sim'] + tm) / 1e3 / max(n_jobs, 1)
        print(f"      estimación con 20000 completos (orden de magnitud; tasa de poda del arranque aleatorio no es representativa) | objetivo {nom}: ~{seg/60:.1f} min por (fold, dirección) con {n_jobs} procesos")

# Replace_Function crear_sampler
def crear_sampler(seed=None):
    # group=True inyectado (Códex A3): Obligatorio para muestreo multivariado en espacios condicionales
    return TPESampler(multivariate=True, group=True, constant_liar=True, seed=seed, n_startup_trials=STARTUP_TRIALS)

# ==============================================================================
# 🔄 BUCLE DE EXTRAYENTE OPTUNA-TP MULTIDIMENSIONAL H.P.C V5.9
# ==============================================================================
for SIMBOLO_A_EVALUAR in LISTA_SIMBOLOS:
    print("\n" + "█"*100)
    print(f"🪙 INICIANDO ORÁCULO CAUSAL F3 V5.9 EXPANDIDO WFO OOS P/ T_SCORE_INSTA: {SIMBOLO_A_EVALUAR}")
    print("█"*100)
    
    SPREAD_ACTIVO = MATRIZ_SPREADS.get(SIMBOLO_A_EVALUAR, SPREAD_FALLBACK)
    ARCHIVO_ENTRADA = f'nexus_df_salida_3D_{SIMBOLO_A_EVALUAR}_MultiZ.parquet'
    
    # 🛡️ [FIX M1] Detección explícita de archivo con log y alerta
    if not os.path.exists(ARCHIVO_ENTRADA):
        msg_omision = f"⚠️ [OMISIÓN] Archivo no encontrado: {ARCHIVO_ENTRADA}. Se omite símbolo {SIMBOLO_A_EVALUAR}."
        print(f"❌ {msg_omision}")
        logger.warning(msg_omision)
        continue
    
    df_map = pd.read_parquet(ARCHIVO_ENTRADA).reset_index(drop=True)
    N_total = len(df_map); df_map = TAB.recortar(df_map)   # [TABLERO] reserva ciega: Fase 3 no ve el tramo reservado
    
    # 🛡️ [FIX M1] Fallback de Phantom eliminado según Códex M1-B (prohibición de asumir cero fricción)
    if 'Phantom' not in df_map.columns:
        raise RuntimeError(f"🚨 [CÓDEX M1-B FATAL] Falta columna 'Phantom' en {ARCHIVO_ENTRADA}. No se permite fallback a cero fricción.")
    
    PIPS_MULT = np.float32(100.0 if 'JPY' in SIMBOLO_A_EVALUAR else 10000.0)
    opens_arr = df_map['OpenM1'].astype(np.float32).values; highs_arr = df_map['HighM1'].astype(np.float32).values; lows_arr = df_map['LowM1'].astype(np.float32).values
    phantom_arr = df_map['Phantom'].astype(np.float32).values
    N_velas = len(df_map)

    GEOM = TAB.geometria(N_total)   # [TABLERO] geometría única (reemplaza TEST_SIZE=int(N/(RATIO+N_FOLDS)) local)
    assert GEOM['n_ef'] == N_velas, f"[TABLERO] N efectivo {GEOM['n_ef']} != filas cargadas {N_velas}"
    TEST_SIZE = GEOM['test']; TRAIN_SIZE = GEOM['train']
    print(f"   🧭 [TABLERO v{TAB.TABLERO_VERSION} | hash {TAB.hash_params()}] N_total={N_total} N_efectivo={N_velas} "
          f"reserva={'[%d, %d)' % GEOM['reserva'] if GEOM['reserva'] else 'ninguna'} | folds={N_FOLDS} | IS/OOS={TRAIN_SIZE}/{TEST_SIZE}")

    nombres_metricas = []; nombres_bases = []; signos_list = []; acum_list = []; extremo_list = []; ciclos_id_list = []
    lookup_idx = {}  

    # EXTRACCIÓN DINÁMICA MATRICIAL ARAMAYO T-C Array 
    for base_family, acumuladores in FAMILIAS_A_EVALUAR.items():
        for tf in TFS_A_EVALUAR:
            for res in RES_A_EVALUAR:
                col_base = f"{base_family}_{tf}_{res}"
                if col_base not in df_map.columns: continue

                valores_base = df_map[col_base].values; signos_arr = np.sign(valores_base); mask_zero = (signos_arr == 0)
                if mask_zero.any():
                    idx_validos = np.where(~mask_zero)[0]
                    if len(idx_validos) > 0:
                        if mask_zero[0]: signos_arr[0] = 1.0
                        idx_arr = np.arange(len(signos_arr)); idx_arr[mask_zero] = 0; idx_arr = np.maximum.accumulate(idx_arr); signos_arr = signos_arr[idx_arr]
                    else: signos_arr[:] = 1.0

                cambios = (signos_arr[1:] != signos_arr[:-1]).astype(np.int32); cambios = np.concatenate((np.array([0], dtype=np.int32), cambios)); ciclos_id = cambios.cumsum().astype(np.int32)
                columnas_vistas_este_base = set()

                for metrica_raw in acumuladores:
                    es_z = metrica_raw.startswith('Z_')
                    if es_z: metrica_raiz = metrica_raw.replace('Z_', ''); periodos_a_iterar = PERIODOS_Z_A_EVALUAR
                    else: metrica_raiz = metrica_raw; periodos_a_iterar = [0] 

                    for pz in periodos_a_iterar:
                        col_acumular = f"Z{pz}_{metrica_raiz}_{tf}_{res}" if es_z else f"{metrica_raiz}_{tf}_{res}"
                        if col_acumular in columnas_vistas_este_base or col_acumular not in df_map.columns: continue
                        columnas_vistas_este_base.add(col_acumular)

                        metrica_arr = df_map[col_acumular].astype(np.float32).values
                        acum_arr = calcular_acum_ciclo_numba(metrica_arr, cambios); extremo_arr = calcular_extremos_numba(signos_arr, acum_arr, cambios)
                        
                        idx_actual = len(nombres_metricas)  
                        nombres_metricas.append(col_acumular); nombres_bases.append(col_base); signos_list.append(signos_arr.astype(np.float32)); extremo_list.append(extremo_arr); acum_list.append(acum_arr); ciclos_id_list.append(ciclos_id)
                        
                        # INDEXACIÓN C ++ VECTOR ABSOLUTA SSOT
                        lookup_idx[(base_family, tf, res, metrica_raw, pz)] = idx_actual

    num_metricas = len(nombres_metricas)
    signos_2d = np.array(np.column_stack(signos_list), order='F'); extremo_2d = np.array(np.column_stack(extremo_list), order='F')
    acum_2d = np.array(np.column_stack(acum_list), order='F'); ciclos_id_2d = np.array(np.column_stack(ciclos_id_list), order='F', dtype=np.int32)
    
    del signos_list, extremo_list, acum_list, ciclos_id_list, df_map; gc.collect()
    censo_f3 = []   # [CENSO-F3]
    resultados_optuna = []

    V9_DESCARTES = []   # [LAB-V9] filas que salen por duplicadas o por la validación interna
    _V9_IDX = {(nombres_bases[i], nombres_metricas[i]): i for i in range(len(nombres_metricas))}   # [LAB-V9]
    for fold in range(1 if LAB_MEDIR else N_FOLDS):
        start_train, end_train, start_test, end_test = GEOM['folds'][fold + 1]   # [TABLERO] ventanas únicas
        TRAIN_LEN = end_train - start_train; TEST_LEN = end_test - start_test; TOTAL_FOLD_LEN = end_test - start_train
        
        sat_sup_fold = np.empty((TOTAL_FOLD_LEN, num_metricas), dtype=np.float32, order='F'); sat_inf_fold = np.empty((TOTAL_FOLD_LEN, num_metricas), dtype=np.float32, order='F')

        for m in range(num_metricas):
            acum_global = acum_2d[:, m]; ciclos_global = ciclos_id_2d[:, m]; max_ciclo_total = ciclos_global[end_test - 1]
            signos_global = signos_2d[:, m]
            max_vals_total, min_vals_total = obtener_extremos_ciclo_numba(ciclos_global[:end_test], acum_global[:end_test], signos_global[:end_test], max_ciclo_total)
            sat_sup_series = rolling_median_causal_numba(max_vals_total, direction=1, memoria_fifo=MEMORIA_FIFO, min_periods=5)
            sat_inf_series = rolling_median_causal_numba(min_vals_total, direction=-1, memoria_fifo=MEMORIA_FIFO, min_periods=5)
            cycle_idx_total = np.clip(ciclos_global[start_train:end_test], 0, len(sat_sup_series) - 1)
            sat_sup_fold[:, m] = sat_sup_series[cycle_idx_total]; sat_inf_fold[:, m] = sat_inf_series[cycle_idx_total]

        N_JOBS, ram_disp_bytes, huella_bytes = autocalibrar_n_jobs_optuna(num_metricas, N_velas, TOTAL_FOLD_LEN)
        print(f"   🎛️ [AUTOCALIBRACIÓN N_JOBS | Fold {fold+1}] RAM disp={ram_disp_bytes/(1024**3):.1f}GB | "
              f"Huella fork/worker≈{huella_bytes/(1024**3):.3f}GB | N_JOBS calibrado={N_JOBS} "
              f"(nexus_formulas_core v{FORMULAS_CORE_VERSION})")

        sat_sup_train = sat_sup_fold[:TRAIN_LEN, :]; sat_inf_train = sat_inf_fold[:TRAIN_LEN, :]
        sat_sup_test = sat_sup_fold[TRAIN_LEN:, :];  sat_inf_test = sat_inf_fold[TRAIN_LEN:, :]

        signos_train = signos_2d[start_train:end_train, :]; extremo_train = extremo_2d[start_train:end_train, :]; acum_train = acum_2d[start_train:end_train, :]
        opens_train = opens_arr[start_train:end_train]; highs_train = highs_arr[start_train:end_train]; lows_train = lows_arr[start_train:end_train]; phantom_train = phantom_arr[start_train:end_train]
        
        signos_test = signos_2d[start_test:end_test, :]; extremo_test = extremo_2d[start_test:end_test, :]; acum_test = acum_2d[start_test:end_test, :]
        opens_test = opens_arr[start_test:end_test]; highs_test = highs_arr[start_test:end_test]; lows_test = lows_arr[start_test:end_test]; phantom_test = phantom_arr[start_test:end_test]

        # ---------------- [LAB-V9] validación interna: Optuna ve solo los primeros (1 - f) del IS; el resto mide contra el azar ----------------
        if LAB_VALIDACION > 0:
            BUSQ_LEN = int(round(TRAIN_LEN * (1.0 - LAB_VALIDACION))); VAL_LEN = TRAIN_LEN - BUSQ_LEN
            signos_val = signos_train[BUSQ_LEN:, :]; extremo_val = extremo_train[BUSQ_LEN:, :]; acum_val = acum_train[BUSQ_LEN:, :]
            sat_sup_val = sat_sup_train[BUSQ_LEN:, :]; sat_inf_val = sat_inf_train[BUSQ_LEN:, :]
            opens_val = opens_train[BUSQ_LEN:]; highs_val = highs_train[BUSQ_LEN:]; lows_val = lows_train[BUSQ_LEN:]; phantom_val = phantom_train[BUSQ_LEN:]
            signos_train = signos_train[:BUSQ_LEN, :]; extremo_train = extremo_train[:BUSQ_LEN, :]; acum_train = acum_train[:BUSQ_LEN, :]
            sat_sup_train = sat_sup_train[:BUSQ_LEN, :]; sat_inf_train = sat_inf_train[:BUSQ_LEN, :]
            opens_train = opens_train[:BUSQ_LEN]; highs_train = highs_train[:BUSQ_LEN]; lows_train = lows_train[:BUSQ_LEN]; phantom_train = phantom_train[:BUSQ_LEN]
            TRAIN_LEN = BUSQ_LEN
            print(f"   🧪 [LAB-V9 | Fold {fold+1}] validación interna: búsqueda en {BUSQ_LEN} velas, validación en las {VAL_LEN} siguientes del IS")

        # ---------------- LAB-V7: ventanas, simulación con índices y objetivo Score_v7 ----------------
        PM_F = float(PIPS_MULT); C_SPREAD = float(np.float32(SPREAD_ACTIVO))
        W_TRAIN = lab_v7_ventana(opens_train, highs_train, lows_train, PM_F) if (LAB_V7 or LAB_MEDIR) else None
        W_TEST = lab_v7_ventana(opens_test, highs_test, lows_test, PM_F) if (LAB_V7 or LAB_MEDIR) else None

        def _lab_sim_ix(dir_, idx_in, idx_out, ventana, arm_in, chq_in, arm_out, chq_out):
            if ventana == 'is':
                sg, ex, ac, op, hi, lo, ph, ss, si, ln = signos_train, extremo_train, acum_train, opens_train, highs_train, lows_train, phantom_train, sat_sup_train, sat_inf_train, TRAIN_LEN
            elif ventana == 'val':   # [LAB-V9]
                sg, ex, ac, op, hi, lo, ph, ss, si, ln = signos_val, extremo_val, acum_val, opens_val, highs_val, lows_val, phantom_val, sat_sup_val, sat_inf_val, VAL_LEN
            else:
                sg, ex, ac, op, hi, lo, ph, ss, si, ln = signos_test, extremo_test, acum_test, opens_test, highs_test, lows_test, phantom_test, sat_sup_test, sat_inf_test, TEST_LEN
            if dir_ == 'L':
                return simular_motor_long_T_ix(sg[:, idx_in], ex[:, idx_in], si[:, idx_in], ac[:, idx_in], sg[:, idx_out], ex[:, idx_out], ss[:, idx_out], ac[:, idx_out],
                                               op, hi, lo, ph, PIPS_MULT, ln, arm_in, chq_in, arm_out, chq_out, np.float32(SPREAD_ACTIVO))
            return simular_motor_short_T_ix(sg[:, idx_in], ex[:, idx_in], ss[:, idx_in], ac[:, idx_in], sg[:, idx_out], ex[:, idx_out], si[:, idx_out], ac[:, idx_out],
                                            op, hi, lo, ph, PIPS_MULT, ln, arm_in, chq_in, arm_out, chq_out, np.float32(SPREAD_ACTIVO))

        def _lab_obj(dir_, trial, idx_in, idx_out, arm_in, chq_in, arm_out, chq_out):
            t0 = time.perf_counter()
            tup = _lab_sim_ix(dir_, idx_in, idx_out, 'is', arm_in, chq_in, arm_out, chq_out)
            t1 = time.perf_counter(); n = len(tup[2])
            sf = _eval_busqueda(*tup[:4], MIN_OPS_IS_REPORTE) if LAB_MEDIR else None   # [H-V52-09] antes v6 directo; final/v7 = idéntico
            t2 = time.perf_counter()
            r7 = lab_v7_eval(tup, 1 if dir_ == 'L' else -1, W_TRAIN, C_SPREAD, PM_F, 0, 1, 0.0, MIN_OPS_IS_REPORTE, 0) if (LAB_V7 or LAB_MEDIR) else None
            t3 = time.perf_counter()
            if LAB_MEDIR:
                trial.set_user_attr('t_sim', t1 - t0); trial.set_user_attr('t_fin', t2 - t1); trial.set_user_attr('t_v7', t3 - t2)
            score = float(r7['score_v7']) if LAB_V7 else float(sf[0])
            if score <= 0.0 or n < MIN_OPS_IS_REPORTE: raise optuna.exceptions.TrialPruned()
            if LAB_V7: trial.set_user_attr('sr', float(r7.get('sr_alfa', 0.0)))
            return score

        def _v9_post(n0, dir_, fold):
            """[LAB-V9] z contra el azar, lista sin duplicados y validación interna sobre las filas que el rango acaba de agregar."""
            filas = resultados_optuna[n0:]; del resultados_optuna[n0:]
            if not filas: return
            lado = 'LONG' if dir_ == 'L' else 'SHORT'; pp = lambda x: round(float(str(x).replace('%', '')) / 100.0, 4)
            ventanas = {'is': opens_train, 'oos': opens_test}
            if LAB_VALIDACION > 0: ventanas['val'] = opens_val
            mv = {k: AZ.mv_ventana(v) for k, v in ventanas.items()}; entradas = []; datos = []
            for f in filas:
                i_in = _V9_IDX[(f['⚖️ BASE IN'], f['📊 ACUM IN'])]; i_out = _V9_IDX[(f['⚖️ BASE OUT'], f['📊 ACUM OUT'])]
                prm = (pp(f['⚙️ Arm_IN']), pp(f['⚡ Chq_IN']), pp(f['⚙️ Arm_OUT']), pp(f['⚡ Chq_OUT'])); x = {}
                for k in ventanas:
                    tup = _lab_sim_ix(dir_, i_in, i_out, k, *prm); z, c = AZ.z_azar(ventanas[k], tup[4], tup[5], lado, *mv[k])
                    x[k] = (tup, z, c)
                entradas.append(x['is'][0][4]); datos.append(x)
            desajuste = sum(1 for f, x in zip(filas, datos) if len(x['is'][0][2]) != int(f['Ops_IS']))   # control: la relectura del texto reproduce el IS
            if desajuste: print(f"   ⚠️ [LAB-V9 | fold {fold+1} {dir_}] {desajuste} filas cuya relectura no reproduce Ops_IS (parámetros redondeados en el texto)")
            dup = AZ.dedup(entradas, LAB_DEDUP) if LAB_DEDUP > 0 else [-1] * len(filas)
            for f, x, dd in zip(filas, datos, dup):
                f.update({'Z_Azar_IS': round(x['is'][1], 3), 'Cob_IS': round(x['is'][2], 3), 'Z_Azar_OOS': round(x['oos'][1], 3), 'Cob_OOS': round(x['oos'][2], 3),
                          'Ventana_IS': 'busqueda' if LAB_VALIDACION > 0 else 'completa'})
                if dd >= 0: f['Dup_De'] = int(filas[dd]['Rank'])
                if LAB_VALIDACION > 0:
                    tv, zv, cv = x['val']; f.update({'Ops_Val': int(len(tv[2])), 'Pips_Val': round(float(np.sum(tv[2])), 2), 'Z_Azar_Val': round(zv, 3), 'Cob_Val': round(cv, 3),
                                                     'P_Val': AZ.p_una_cola(zv)})
            quedan = [f for f, dd in zip(filas, dup) if dd < 0]; afuera = [f for f, dd in zip(filas, dup) if dd >= 0]
            if LAB_VALIDACION > 0 and quedan:
                pasa = AZ.holm([f['P_Val'] for f in quedan])
                for f, ok in zip(quedan, pasa): f['Val_Pasa'] = bool(ok)
                afuera += [f for f in quedan if not f['Val_Pasa']]; quedan = [f for f in quedan if f['Val_Pasa']]
            for r, f in enumerate(quedan, start=1): f['Rank_F3_Original'] = f['Rank']; f['Rank'] = r
            for f in afuera: f['Rank_F3_Original'] = f['Rank']
            resultados_optuna.extend(quedan); V9_DESCARTES.extend(afuera)
            print(f"   🧪 [LAB-V9 | {lado} fold {fold+1}] {len(filas)} filas · duplicadas {sum(1 for d in dup if d >= 0)} · "
                  + (f"pasan la validación {len(quedan)}" if LAB_VALIDACION > 0 else f"quedan {len(quedan)}")
                  + f" · z mediano IS {np.nanmedian([x['is'][1] for x in datos]):+.2f}, OOS {np.nanmedian([x['oos'][1] for x in datos]):+.2f}"
                  + (f", validación {np.nanmedian([x['val'][1] for x in datos]):+.2f}" if LAB_VALIDACION > 0 else ''))

        def _lab_filas_v7(completed, dir_, fold, etiqueta_dir, nombre_estudio, study):
            """Reevalúa el top con Score_v7 completo (nulo R=20): IS deflactado por N_t real; ranking por IS; OOS solo informativo."""
            sigma_sr, n_t = lab_sigma_sr(study); dircode = 1 if dir_ == 'L' else -1
            vistos = set(); cand = []
            for t in completed:
                frozen_p = tuple(sorted((k, round(v, 3) if isinstance(v, float) else v) for k, v in t.params.items()))
                if frozen_p in vistos: continue
                vistos.add(frozen_p)
                b = t.params; idx_in = _resolver_idx_desde_params(b, 'in'); idx_out = _resolver_idx_desde_params(b, 'out')
                if idx_in is None or idx_out is None: continue
                tup = _lab_sim_ix(dir_, idx_in, idx_out, 'is', b['armado_in'], b['chasquido_in'], b['armado_out'], b['chasquido_out'])
                ta = time.perf_counter()
                r7 = lab_v7_eval(tup, dircode, W_TRAIN, C_SPREAD, PM_F, LAB_V7_R, max(n_t, 1), sigma_sr, MIN_OPS_IS_REPORTE, 12345)
                LAB_T_TOP.append(time.perf_counter() - ta)
                if len(tup[2]) < MIN_OPS_IS_REPORTE or r7.get('score_v7', 0.0) <= 0.0: continue
                cand.append((float(r7['score_v7']), b, idx_in, idx_out, tup))
                if len(cand) >= TOP_REPORTE: break
            cand.sort(key=lambda x: -x[0]); filas = []
            for rank, (v7_is, b, idx_in, idx_out, tup) in enumerate(cand, start=1):
                sf_is = eval_robustez_numba_v6(*tup[:4], MIN_OPS_IS_REPORTE)
                tup_o = _lab_sim_ix(dir_, idx_in, idx_out, 'oos', b['armado_in'], b['chasquido_in'], b['armado_out'], b['chasquido_out'])
                sf_o = eval_robustez_numba_v6(*tup_o[:4], MIN_OPS_OOS_REPORTE)
                v7_o = lab_v7_eval(tup_o, dircode, W_TEST, C_SPREAD, PM_F, LAB_V7_R, 1, 0.0, MIN_OPS_OOS_REPORTE, 12345).get('score_v7', 0.0)
                if sf_o[0] == 0.0: pf_s = wr_s = dd_s = rf_s = mt_s = "RECHAZADO"
                else: pf_s = f"{sf_o[7]:.2f}"; wr_s = f"{sf_o[6]:.1f}%"; dd_s = f"{round(sf_o[8], 1)}"; rf_s = f"{sf_o[9]:.2f}"; mt_s = f"{round(sf_o[12], 2)}"
                filas.append({
                    'Simbolo': SIMBOLO_A_EVALUAR, 'Core_Ver': FORMULAS_CORE_VERSION,
                    'Fold': fold + 1, 'Dir': etiqueta_dir, 'Rank': rank,
                    '⚖️ BASE IN': nombres_bases[idx_in], '📊 ACUM IN': nombres_metricas[idx_in], '⚙️ Arm_IN': f"{b['armado_in']*100:.1f}%", '⚡ Chq_IN': f"{b['chasquido_in']*100:.1f}%", '|': '|',
                    '⚖️ BASE OUT': nombres_bases[idx_out], '📊 ACUM OUT': nombres_metricas[idx_out], '⚙️ Arm_OUT': f"{b['armado_out']*100:.1f}%", '⚡ Chq_OUT': f"{b['chasquido_out']*100:.1f}%", '||': '||',
                    'Ops_IS': int(sf_is[10]), 'PF_IS': f"{sf_is[7]:.2f}", 'WR_IS': f"{sf_is[6]:.1f}%", '🏅 SCORE_T(Life)IS': round(sf_is[12], 2), '🏆 SCORE_TPE_IS': round(v7_is, 1), '|||': '|||',
                    'Ops_OOS': int(sf_o[10]), 'PF_OOS': pf_s, 'WR_OOS': wr_s, '🏅 SCORE_T(Life)OOS': mt_s, '⚠️ RF_OOS': rf_s, 'MaxDD_OOS': dd_s,
                    'Metrica_F3': 'v7', 'SF_IS': round(float(sf_is[0]), 2), 'V7_IS': round(v7_is, 2), 'SF_OOS': round(float(sf_o[0]), 2), 'V7_OOS': round(float(v7_o), 2),
                    'N_t': int(n_t), 'Sigma_SR': round(sigma_sr, 5)})
            return filas

        def _resolver_idx(trial, sufijo):
            familia = trial.suggest_categorical(f'familia_{sufijo}', list(FAMILIAS_A_EVALUAR.keys()))
            tf = trial.suggest_categorical(f'tf_{sufijo}', TFS_A_EVALUAR)
            res = trial.suggest_categorical(f'res_{sufijo}', RES_A_EVALUAR)
            metrica_raw = trial.suggest_categorical(f'metrica_{sufijo}_{familia}', FAMILIAS_A_EVALUAR[familia])
            es_z = metrica_raw.startswith('Z_')
            if es_z: pz = trial.suggest_categorical(f'pz_{sufijo}', PERIODOS_Z_A_EVALUAR)
            else: pz = 0
            return lookup_idx.get((familia, tf, res, metrica_raw, pz))

        def _resolver_idx_desde_params(params, sufijo):
            familia = params[f'familia_{sufijo}']
            tf = params[f'tf_{sufijo}']
            res = params[f'res_{sufijo}']
            metrica_raw = params[f'metrica_{sufijo}_{familia}']  
            pz = params.get(f'pz_{sufijo}', 0)
            return lookup_idx.get((familia, tf, res, metrica_raw, pz))

        def _lab_censo(study, dir_, fold):
            """[CENSO-F3] Una fila por prueba del estudio (completas, podadas y fallidas). Solo lee la base y vuelve a simular IS las completas."""
            filas = []
            for t in study.get_trials(deepcopy=False):
                p = dict(t.params)
                f = {'Simbolo': SIMBOLO_A_EVALUAR, 'Fold': fold + 1, 'Dir': dir_, 'Trial': t.number, 'Estado': t.state.name,
                     'Azar': bool(t.number < STARTUP_TRIALS), 'Valor_Optuna': (float(t.value) if t.value is not None else np.nan),
                     'Metrica_F3': LAB_METRICA}
                for k in sorted(p): f['p_' + k] = p[k]
                try: i_in = _resolver_idx_desde_params(p, 'in'); i_out = _resolver_idx_desde_params(p, 'out')
                except KeyError: i_in = i_out = None
                f['BASE_IN'] = nombres_bases[i_in] if i_in is not None else ''; f['ACUM_IN'] = nombres_metricas[i_in] if i_in is not None else ''
                f['BASE_OUT'] = nombres_bases[i_out] if i_out is not None else ''; f['ACUM_OUT'] = nombres_metricas[i_out] if i_out is not None else ''
                if t.state == TrialState.COMPLETE and i_in is not None and i_out is not None and i_in != i_out:
                    if dir_ == 'L':
                        mfe, mae, prof, tsc = simular_motor_long_T(
                            signos_train[:, i_in], extremo_train[:, i_in], sat_inf_train[:, i_in], acum_train[:, i_in],
                            signos_train[:, i_out], extremo_train[:, i_out], sat_sup_train[:, i_out], acum_train[:, i_out],
                            opens_train, highs_train, lows_train, phantom_train, PIPS_MULT, TRAIN_LEN, p['armado_in'], p['chasquido_in'], p['armado_out'], p['chasquido_out'], np.float32(SPREAD_ACTIVO))
                    else:
                        mfe, mae, prof, tsc = simular_motor_short_T(
                            signos_train[:, i_in], extremo_train[:, i_in], sat_sup_train[:, i_in], acum_train[:, i_in],
                            signos_train[:, i_out], extremo_train[:, i_out], sat_inf_train[:, i_out], acum_train[:, i_out],
                            opens_train, highs_train, lows_train, phantom_train, PIPS_MULT, TRAIN_LEN, p['armado_in'], p['chasquido_in'], p['armado_out'], p['chasquido_out'], np.float32(SPREAD_ACTIVO))
                    r6 = eval_robustez_numba_v6(mfe, mae, prof, tsc, MIN_OPS_IS_REPORTE)
                    f.update({'Ops_IS': int(len(prof)), 'Pips_IS': round(float(np.sum(prof)), 2), 'PF_IS': round(float(r6[7]), 4), 'WR_IS': round(float(r6[6]), 2),
                              'SF_IS': round(float(r6[0]), 4), 'V52_IS': round(float(eval_robustez_numba_v5_lab(mfe.copy(), mae.copy(), prof.copy(), MIN_OPS_IS_REPORTE)[0]), 4)})
                filas.append(f)
            return filas

        # ==================== MÁQUINA C++ VECTOR _ COMPRAS (LONG) OPTUNA ====================
        def objective_long(trial):
            idx_in = _resolver_idx(trial, 'in'); idx_out = _resolver_idx(trial, 'out')
            if idx_in is None or idx_out is None or idx_in == idx_out: raise optuna.exceptions.TrialPruned()

            arm_in = trial.suggest_float('armado_in', RANGO_ARMADO[0], RANGO_ARMADO[1], step=RANGO_ARMADO[2]); chq_in = trial.suggest_float('chasquido_in', RANGO_CHASQUIDO[0], RANGO_CHASQUIDO[1], step=RANGO_CHASQUIDO[2])
            arm_out = trial.suggest_float('armado_out', RANGO_ARMADO[0], RANGO_ARMADO[1], step=RANGO_ARMADO[2]); chq_out = trial.suggest_float('chasquido_out', RANGO_CHASQUIDO[0], RANGO_CHASQUIDO[1], step=RANGO_CHASQUIDO[2])

            if LAB_V7 or LAB_MEDIR: return _lab_obj('L', trial, idx_in, idx_out, arm_in, chq_in, arm_out, chq_out)
            mfe_L, mae_L, prof_L, tscore_L = simular_motor_long_T(
                signos_train[:, idx_in], extremo_train[:, idx_in], sat_inf_train[:, idx_in], acum_train[:, idx_in],
                signos_train[:, idx_out], extremo_train[:, idx_out], sat_sup_train[:, idx_out], acum_train[:, idx_out],
                opens_train, highs_train, lows_train, phantom_train, PIPS_MULT, TRAIN_LEN, arm_in, chq_in, arm_out, chq_out, np.float32(SPREAD_ACTIVO)
            )

            score, _, _, _, _, _, _, _, _, _, n_l, _, _ = _eval_busqueda(mfe_L, mae_L, prof_L, tscore_L, MIN_OPS_IS_REPORTE)
            if score <= 0.0 or n_l < MIN_OPS_IS_REPORTE: raise optuna.exceptions.TrialPruned()
            return score

        nombre_db_L = f"/dev/shm/optuna_{SIMBOLO_A_EVALUAR}_L_F{fold}.db"; db_path_L = f"sqlite:///{nombre_db_L}"; study_name_L = f"L_{SIMBOLO_A_EVALUAR}_{fold}"
        for ext in ["", "-shm", "-wal"]:
            try: os.remove(nombre_db_L + ext)
            except OSError: pass

        with sqlite3.connect(nombre_db_L) as conn: conn.execute("PRAGMA journal_mode=WAL"); conn.execute("PRAGMA synchronous=OFF"); conn.execute("PRAGMA temp_store=MEMORY"); conn.execute("PRAGMA mmap_size=3000000000")
        storage_master_L = RDBStorage(url=db_path_L, engine_kwargs={"connect_args": {"timeout": 60.0}})
        study_L = optuna.create_study(direction='maximize', storage=storage_master_L, study_name=study_name_L, load_if_exists=False, sampler=crear_sampler(seed=42))

        # Replace_Function run_opt_L
        def run_opt_L(worker_id):
            semilla_dinamica = 42 + fold + worker_id 
            try:
                local_storage_L = RDBStorage(url=db_path_L, engine_kwargs={"connect_args": {"timeout": 60.0}})
                local_study = optuna.load_study(study_name=study_name_L, storage=local_storage_L, sampler=crear_sampler(seed=semilla_dinamica))
            except Exception as e:
                logger.error(f"❌ [Worker L {worker_id}] Error al inicializar almacenamiento SQLite: {e}")
                return

            target_completas = max(1, N_SIMULACIONES)
            # 🛡️ [FIX A1] Techo absoluto de seguridad para evitar cuelgues por podas masivas (TrialPruned)
            max_trials_totales = N_SIMULACIONES * 20
            errores_consecutivos = 0
            MAX_ERRORES_CONSECUTIVOS = 5

            while True:
                try:
                    # 🛡️ [FIX A2] Consulta O(1) shallow-copy filtrada por estado: evita deserializar miles de objetos
                    completas = len(local_study.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)))
                    if completas >= target_completas:
                        break

                    # 🛡️ [FIX A1] Verificación periódica del volumen total evaluado
                    totales = len(local_study.get_trials(deepcopy=False))
                    if totales >= max_trials_totales:
                        logger.warning(f"⚠️ [Worker L {worker_id}] Techo máximo de trials ({totales}) alcanzado. Salida ordenada.")
                        break

                    local_study.optimize(objective_long, n_trials=10, gc_after_trial=False)
                    errores_consecutivos = 0
                except Exception as e:
                    # 🛡️ [FIX A3] Aislamiento de fallos transitorios con backoff progresivo
                    errores_consecutivos += 1
                    logger.warning(f"⚠️ [Worker L {worker_id}] Excepción transitoria #{errores_consecutivos}: {e}")
                    if errores_consecutivos >= MAX_ERRORES_CONSECUTIVOS:
                        logger.error(f"❌ [Worker L {worker_id}] Caída permanente tras {errores_consecutivos} fallos consecutivos.")
                        break
                    time.sleep(0.5 * errores_consecutivos)

        ctx = mp.get_context('fork')
        with ctx.Pool(N_JOBS) as pool: pool.map(run_opt_L, range(N_JOBS)) 

        # 🛡️ [FIX A3] Verificación post-pool de completitud
        completas_L = len(study_L.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)))
        if completas_L < N_SIMULACIONES:
            totales_L = len(study_L.get_trials(deepcopy=False))
            msg_warn_L = f"⚠️ [ALERTA LONG | Fold {fold+1}] Enjambre finalizó con {completas_L}/{N_SIMULACIONES} trials completos (Total evaluados: {totales_L})."
            print(f"   {msg_warn_L}")
            logger.warning(msg_warn_L)

        # 🛡️ [FIX A2] get_trials shallow-copy para construcción del ranking final
        completed_trials_L = [t for t in study_L.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)) if t.value is not None and t.value > 0]
        completed_trials_L = sorted(completed_trials_L, key=lambda t: t.value, reverse=True); seen_params_L = set(); rank = 1

        n0_L = len(resultados_optuna)   # [LAB-V9]
        for t in ([] if LAB_V7 else completed_trials_L):
            frozen_p = tuple(sorted((k, round(v, 3) if isinstance(v, float) else v) for k, v in t.params.items()))
            if frozen_p in seen_params_L: continue
            seen_params_L.add(frozen_p)

            b_L = t.params; idx_in = _resolver_idx_desde_params(b_L, 'in'); idx_out = _resolver_idx_desde_params(b_L, 'out')
            if idx_in is None or idx_out is None: continue 

            mfe_L_is, mae_L_is, prof_L_is, tsc_is = simular_motor_long_T(
                signos_train[:, idx_in], extremo_train[:, idx_in], sat_inf_train[:, idx_in], acum_train[:, idx_in],
                signos_train[:, idx_out], extremo_train[:, idx_out], sat_sup_train[:, idx_out], acum_train[:, idx_out],
                opens_train, highs_train, lows_train, phantom_train, PIPS_MULT, TRAIN_LEN, b_L['armado_in'], b_L['chasquido_in'], b_L['armado_out'], b_L['chasquido_out'], np.float32(SPREAD_ACTIVO)
            )

            score_is, _, _, _, _, _, wr_is, pf_is, _, _, n_is, sort_is, mT_is = _eval_busqueda(mfe_L_is, mae_L_is, prof_L_is, tsc_is, MIN_OPS_IS_REPORTE)
            if n_is < MIN_OPS_IS_REPORTE or score_is <= 0.0: continue

            mfe_L_oos, mae_L_oos, prof_L_oos, tsc_oos = simular_motor_long_T(
                signos_test[:, idx_in], extremo_test[:, idx_in], sat_inf_test[:, idx_in], acum_test[:, idx_in],
                signos_test[:, idx_out], extremo_test[:, idx_out], sat_sup_test[:, idx_out], acum_test[:, idx_out],
                opens_test, highs_test, lows_test, phantom_test, PIPS_MULT, TEST_LEN, b_L['armado_in'], b_L['chasquido_in'], b_L['armado_out'], b_L['chasquido_out'], np.float32(SPREAD_ACTIVO)
            )
            score_oos, _, _, _, _, _, wr_oos, pf_oos, max_dd_oos, rf_oos, n_oos, sort_oos, mT_oos = _eval_busqueda(mfe_L_oos, mae_L_oos, prof_L_oos, tsc_oos, MIN_OPS_OOS_REPORTE)

            if score_oos == 0.0:
                pf_oos_str = "RECHAZADO"; wr_oos_str = "RECHAZADO"; max_dd_oos_str = "RECHAZADO"; rf_oos_str = "RECHAZADO"; mT_oos_str = "RECHAZADO"
            else:
                pf_oos_str = f"{pf_oos:.2f}"; wr_oos_str = f"{wr_oos:.1f}%"; max_dd_oos_str = f"{round(max_dd_oos, 1)}"; rf_oos_str = f"{rf_oos:.2f}"; mT_oos_str = f"{round(mT_oos, 2)}"

            resultados_optuna.append({
                'Simbolo': SIMBOLO_A_EVALUAR, 'Core_Ver': FORMULAS_CORE_VERSION,
                'Fold': fold + 1, 'Dir': '🟢 LONG', 'Rank': rank,
                '⚖️ BASE IN': nombres_bases[idx_in], '📊 ACUM IN': nombres_metricas[idx_in], '⚙️ Arm_IN': f"{b_L['armado_in']*100:.1f}%", '⚡ Chq_IN': f"{b_L['chasquido_in']*100:.1f}%", '|': '|',
                '⚖️ BASE OUT': nombres_bases[idx_out], '📊 ACUM OUT': nombres_metricas[idx_out], '⚙️ Arm_OUT': f"{b_L['armado_out']*100:.1f}%", '⚡ Chq_OUT': f"{b_L['chasquido_out']*100:.1f}%", '||': '||',
                'Ops_IS': int(n_is), 'PF_IS': f"{pf_is:.2f}", 'WR_IS': f"{wr_is:.1f}%", '🏅 SCORE_T(Life)IS': round(mT_is, 2),  '🏆 SCORE_TPE_IS': round(score_is, 1), '|||': '|||', 
                'Ops_OOS': int(n_oos), 'PF_OOS': pf_oos_str, 'WR_OOS': wr_oos_str, '🏅 SCORE_T(Life)OOS': mT_oos_str, '⚠️ RF_OOS': rf_oos_str, 'MaxDD_OOS': max_dd_oos_str 
            })
            rank += 1
            if rank > TOP_REPORTE: break

        if LAB_V7: resultados_optuna.extend(_lab_filas_v7(completed_trials_L, 'L', fold, '🟢 LONG', study_name_L, study_L))
        if LAB_V9: _v9_post(n0_L, 'L', fold)   # [LAB-V9]
        if LAB_F3_CENSO and not LAB_MEDIR: censo_f3.extend(_lab_censo(study_L, 'L', fold))   # [CENSO-F3]
        if LAB_MEDIR: lab_resumen_tiempos(study_L, f"LONG {SIMBOLO_A_EVALUAR} fold {fold+1}", N_JOBS)
        del study_L, storage_master_L; gc.collect()
        # 🛡️ [FIX M3] Liberación explícita de archivos SQLite en /dev/shm para prevenir saturación de tmpfs
        for ext in ["", "-shm", "-wal"]:
            try: os.remove(nombre_db_L + ext)
            except OSError: pass

        # ==================== MÁQUINA C++ VECTOR_ : VENTAS (SHORT) OPTUNA ====================
        def objective_short(trial):
            idx_in = _resolver_idx(trial, 'in'); idx_out = _resolver_idx(trial, 'out')
            if idx_in is None or idx_out is None or idx_in == idx_out: raise optuna.exceptions.TrialPruned()

            arm_in = trial.suggest_float('armado_in', RANGO_ARMADO[0], RANGO_ARMADO[1], step=RANGO_ARMADO[2]); chq_in = trial.suggest_float('chasquido_in', RANGO_CHASQUIDO[0], RANGO_CHASQUIDO[1], step=RANGO_CHASQUIDO[2])
            arm_out = trial.suggest_float('armado_out', RANGO_ARMADO[0], RANGO_ARMADO[1], step=RANGO_ARMADO[2]); chq_out = trial.suggest_float('chasquido_out', RANGO_CHASQUIDO[0], RANGO_CHASQUIDO[1], step=RANGO_CHASQUIDO[2])

            if LAB_V7 or LAB_MEDIR: return _lab_obj('S', trial, idx_in, idx_out, arm_in, chq_in, arm_out, chq_out)
            mfe_S, mae_S, prof_S, tsc_S = simular_motor_short_T(
                signos_train[:, idx_in], extremo_train[:, idx_in], sat_sup_train[:, idx_in], acum_train[:, idx_in],
                signos_train[:, idx_out], extremo_train[:, idx_out], sat_inf_train[:, idx_out], acum_train[:, idx_out],
                opens_train, highs_train, lows_train, phantom_train, PIPS_MULT, TRAIN_LEN, arm_in, chq_in, arm_out, chq_out, np.float32(SPREAD_ACTIVO)
            )

            score, _, _, _, _, _, _, _, _, _, n_s, _, med_t = _eval_busqueda(mfe_S, mae_S, prof_S, tsc_S, MIN_OPS_IS_REPORTE)
            if score <= 0.0 or n_s < MIN_OPS_IS_REPORTE : raise optuna.exceptions.TrialPruned()
            return score

        nombre_db_S = f"/dev/shm/optuna_{SIMBOLO_A_EVALUAR}_S_F{fold}.db"; db_path_S = f"sqlite:///{nombre_db_S}"; study_name_S = f"S_{SIMBOLO_A_EVALUAR}_{fold}"
        for ext in ["", "-shm", "-wal"]:
            try: os.remove(nombre_db_S + ext)
            except OSError: pass

        with sqlite3.connect(nombre_db_S) as conn: conn.execute("PRAGMA journal_mode=WAL"); conn.execute("PRAGMA synchronous=OFF"); conn.execute("PRAGMA temp_store=MEMORY"); conn.execute("PRAGMA mmap_size=3000000000")
        storage_master_S = RDBStorage(url=db_path_S, engine_kwargs={"connect_args": {"timeout": 60.0}})
        study_S = optuna.create_study(direction='maximize', storage=storage_master_S, study_name=study_name_S, load_if_exists=False, sampler=crear_sampler(seed=43))

        # @Replace_Function run_opt_S
        def run_opt_S(worker_id):
            semilla_dinamica = 43 + fold + worker_id 
            try:
                local_storage_S = RDBStorage(url=db_path_S, engine_kwargs={"connect_args": {"timeout": 60.0}})
                local_study = optuna.load_study(study_name=study_name_S, storage=local_storage_S, sampler=crear_sampler(seed=semilla_dinamica))
            except Exception as e:
                logger.error(f"❌ [Worker S {worker_id}] Error al inicializar almacenamiento SQLite: {e}")
                return

            target_completas = max(1, N_SIMULACIONES)
            # 🛡️ [FIX A1] Techo absoluto de seguridad para evitar cuelgues por podas masivas (TrialPruned)
            max_trials_totales = N_SIMULACIONES * 20
            errores_consecutivos = 0
            MAX_ERRORES_CONSECUTIVOS = 5

            while True:
                try:
                    # 🛡️ [FIX A2] Consulta O(1) shallow-copy filtrada por estado
                    completas = len(local_study.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)))
                    if completas >= target_completas:
                        break

                    # 🛡️ [FIX A1] Verificación periódica del volumen total evaluado
                    totales = len(local_study.get_trials(deepcopy=False))
                    if totales >= max_trials_totales:
                        logger.warning(f"⚠️ [Worker S {worker_id}] Techo máximo de trials ({totales}) alcanzado. Salida ordenada.")
                        break

                    local_study.optimize(objective_short, n_trials=10, gc_after_trial=False)
                    errores_consecutivos = 0
                except Exception as e:
                    # 🛡️ [FIX A3] Aislamiento de fallos transitorios con backoff progresivo
                    errores_consecutivos += 1
                    logger.warning(f"⚠️ [Worker S {worker_id}] Excepción transitoria #{errores_consecutivos}: {e}")
                    if errores_consecutivos >= MAX_ERRORES_CONSECUTIVOS:
                        logger.error(f"❌ [Worker S {worker_id}] Caída permanente tras {errores_consecutivos} fallos consecutivos.")
                        break
                    time.sleep(0.5 * errores_consecutivos)

        ctx = mp.get_context('fork')
        with ctx.Pool(N_JOBS) as pool: pool.map(run_opt_S, range(N_JOBS))

        # 🛡️ [FIX A3] Verificación post-pool de completitud
        completas_S = len(study_S.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)))
        if completas_S < N_SIMULACIONES:
            totales_S = len(study_S.get_trials(deepcopy=False))
            msg_warn_S = f"⚠️ [ALERTA SHORT | Fold {fold+1}] Enjambre finalizó con {completas_S}/{N_SIMULACIONES} trials completos (Total evaluados: {totales_S})."
            print(f"   {msg_warn_S}")
            logger.warning(msg_warn_S)

        # 🛡️ [FIX A2] get_trials shallow-copy para construcción del ranking final
        completed_trials_S = [t for t in study_S.get_trials(deepcopy=False, states=(TrialState.COMPLETE,)) if t.value is not None and t.value > 0]
        completed_trials_S = sorted(completed_trials_S, key=lambda t: t.value, reverse=True); seen_params_S = set(); rank = 1

        n0_S = len(resultados_optuna)   # [LAB-V9]
        for t in ([] if LAB_V7 else completed_trials_S):
            frozen_p = tuple(sorted((k, round(v, 3) if isinstance(v, float) else v) for k, v in t.params.items()))
            if frozen_p in seen_params_S: continue
            seen_params_S.add(frozen_p)

            b_S = t.params; idx_in = _resolver_idx_desde_params(b_S, 'in'); idx_out = _resolver_idx_desde_params(b_S, 'out')
            if idx_in is None or idx_out is None: continue

            mfe_S_is, mae_S_is, prof_S_is, tsc_is_s = simular_motor_short_T(
                signos_train[:, idx_in], extremo_train[:, idx_in], sat_sup_train[:, idx_in], acum_train[:, idx_in],
                signos_train[:, idx_out], extremo_train[:, idx_out], sat_inf_train[:, idx_out], acum_train[:, idx_out],
                opens_train, highs_train, lows_train, phantom_train, PIPS_MULT, TRAIN_LEN, b_S['armado_in'], b_S['chasquido_in'], b_S['armado_out'], b_S['chasquido_out'], np.float32(SPREAD_ACTIVO)
            )

            score_is, _, _, _, _, _, wr_is, pf_is, _, _, n_is, sort_is, mT_S = _eval_busqueda(mfe_S_is, mae_S_is, prof_S_is, tsc_is_s, MIN_OPS_IS_REPORTE)
            if n_is < MIN_OPS_IS_REPORTE or score_is <= 0.0: continue

            mfe_S_oos, mae_S_oos, prof_S_oos, tsc_oos_s = simular_motor_short_T(
                signos_test[:, idx_in], extremo_test[:, idx_in], sat_sup_test[:, idx_in], acum_test[:, idx_in],
                signos_test[:, idx_out], extremo_test[:, idx_out], sat_inf_test[:, idx_out], acum_test[:, idx_out],
                opens_test, highs_test, lows_test, phantom_test, PIPS_MULT, TEST_LEN, b_S['armado_in'], b_S['chasquido_in'], b_S['armado_out'], b_S['chasquido_out'], np.float32(SPREAD_ACTIVO)
            )
            score_oos, _, _, _, _, _, wr_oos, pf_oos, max_dd_oos, rf_oos, n_oos, sort_oos, mT_oos_S = _eval_busqueda(mfe_S_oos, mae_S_oos, prof_S_oos, tsc_oos_s, MIN_OPS_OOS_REPORTE)

            if score_oos == 0.0:
                pf_oos_str = "RECHAZADO"; wr_oos_str = "RECHAZADO"; max_dd_oos_str = "RECHAZADO"; rf_oos_str = "RECHAZADO"; mT_oos_str = "RECHAZADO"
            else:
                pf_oos_str = f"{pf_oos:.2f}"; wr_oos_str = f"{wr_oos:.1f}%"; max_dd_oos_str = f"{round(max_dd_oos, 1)}"; rf_oos_str = f"{rf_oos:.2f}"; mT_oos_str = f"{round(mT_oos_S, 2)}"

            resultados_optuna.append({
                'Simbolo': SIMBOLO_A_EVALUAR, 'Core_Ver': FORMULAS_CORE_VERSION,
                'Fold': fold + 1, 'Dir': '🔴 SHORT', 'Rank': rank,
                '⚖️ BASE IN': nombres_bases[idx_in], '📊 ACUM IN': nombres_metricas[idx_in], '⚙️ Arm_IN': f"{b_S['armado_in']*100:.1f}%", '⚡ Chq_IN': f"{b_S['chasquido_in']*100:.1f}%", '|': '|',
                '⚖️ BASE OUT': nombres_bases[idx_out], '📊 ACUM OUT': nombres_metricas[idx_out], '⚙️ Arm_OUT': f"{b_S['armado_out']*100:.1f}%", '⚡ Chq_OUT': f"{b_S['chasquido_out']*100:.1f}%", '||': '||',
                'Ops_IS': int(n_is), 'PF_IS': f"{pf_is:.2f}", 'WR_IS': f"{wr_is:.1f}%", '🏅 SCORE_T(Life)IS': round(mT_S, 2), '🏆 SCORE_TPE_IS': round(score_is, 1), '|||': '|||', 
                'Ops_OOS': int(n_oos), 'PF_OOS': pf_oos_str, 'WR_OOS': wr_oos_str, '🏅 SCORE_T(Life)OOS': mT_oos_S, '⚠️ RF_OOS': rf_oos_str, 'MaxDD_OOS': max_dd_oos_str 
            })
            rank += 1
            if rank > TOP_REPORTE: break

        if LAB_V7: resultados_optuna.extend(_lab_filas_v7(completed_trials_S, 'S', fold, '🔴 SHORT', study_name_S, study_S))
        if LAB_V9: _v9_post(n0_S, 'S', fold)   # [LAB-V9]
        if LAB_F3_CENSO and not LAB_MEDIR: censo_f3.extend(_lab_censo(study_S, 'S', fold))   # [CENSO-F3]
        if LAB_MEDIR: lab_resumen_tiempos(study_S, f"SHORT {SIMBOLO_A_EVALUAR} fold {fold+1}", N_JOBS)
        del study_S, storage_master_S; gc.collect()
        # 🛡️ [FIX M3] Liberación explícita de archivos SQLite en /dev/shm para prevenir saturación de tmpfs
        for ext in ["", "-shm", "-wal"]:
            try: os.remove(nombre_db_S + ext)
            except OSError: pass

    df_reporte = pd.DataFrame(resultados_optuna)
    if not df_reporte.empty:
        df_reporte = df_reporte.sort_values(by=['Fold', 'Dir', 'Rank'], ascending=[True, True, True])
        for _k, _v in TAB.sello(N_total).items(): df_reporte[_k] = _v   # [TABLERO] sello de trazabilidad (Fase 4 lo verifica)
        for _k, _v in sello_busqueda().items(): df_reporte[_k] = _v     # [V5.11] presupuesto de búsqueda (trazabilidad)
        if LAB_V52: df_reporte['Metrica_F3'] = 'v52'   # [F3-V52] trazabilidad de la métrica de búsqueda
        # 🛡️ [CONTRATO DE COMPATIBILIDAD FASE 4] Se conserva la convención de
        # nombre 'Reporte_Fase3_WFO_V5.8_{SIMBOLO}.csv' requerida por el pipeline
        # de exportación de Fase 4 (Axioma 2: estabilidad de interfaces inter-fase).
        nombre_archivo = f"Reporte_Fase3_WFO_V5.8_{SIMBOLO_A_EVALUAR}{SUF_CSV_LAB}.csv"   # LAB-V7: sufijo _MV7 en modo v7
        nombre_temp = nombre_archivo + ".tmp"
        if not LAB_MEDIR:   # LAB-V7: el modo de medición no escribe el CSV oficial
            df_reporte.to_csv(nombre_temp, index=False, encoding='utf-8-sig')
            os.replace(nombre_temp, nombre_archivo) # Transacción O(1) a nivel de sistema de archivos
        print(f"✅ V5.9 Árbol Dimensional Extenso Condicional (T-Score_Hpc) P3 completado -> 💾 : {nombre_archivo}")
    else: print(f"⚠️ {SIMBOLO_A_EVALUAR}: Poda completa bajo métrica T-Score Asintótico IA. Densidad IS OOS Insuficiente. ")

    if LAB_V9 and V9_DESCARTES and not LAB_MEDIR:   # [LAB-V9] lo que salió por duplicado o por la validación interna (lectura; Fase 4 no lo lee)
        df_desc = pd.DataFrame(V9_DESCARTES)
        for _k, _v in TAB.sello(N_total).items(): df_desc[_k] = _v
        nombre_desc = f"Reporte_Fase3_WFO_V5.8_{SIMBOLO_A_EVALUAR}{SUF_CSV_LAB}_descartes.csv"
        df_desc.to_csv(nombre_desc + ".tmp", index=False, encoding='utf-8-sig'); os.replace(nombre_desc + ".tmp", nombre_desc)
        print(f"🧪 [LAB-V9] {len(df_desc)} configuraciones fuera del reporte -> {nombre_desc}")
    if censo_f3:   # [CENSO-F3] todas las pruebas de los 4 grupos (fold x dirección); Fase 4 no lo lee
        df_censo = pd.DataFrame(censo_f3)
        for _k, _v in TAB.sello(N_total).items(): df_censo[_k] = _v
        for _k, _v in sello_busqueda().items(): df_censo[_k] = _v
        nombre_censo = f"Censo_Fase3_{SIMBOLO_A_EVALUAR}{SUF_CSV_LAB}.csv.gz"
        df_censo.to_csv(nombre_censo + ".tmp", index=False, compression='gzip'); os.replace(nombre_censo + ".tmp", nombre_censo)
        print(f"🧾 [CENSO-F3] {len(df_censo)} pruebas -> {nombre_censo}")
        del df_censo
    del censo_f3   # [CENSO-F3]
    del df_reporte, resultados_optuna; gc.collect()
    if LAB_MEDIR:
        print(f"\n⏱️ [LAB-V7 MEDIR] medición completada con {SIMBOLO_A_EVALUAR} (fold 1); se detiene."); break

t_global_end = time.perf_counter()
print(f"\n🎉 OPTUNA TPE + MATRIX HIERARCHICAL BRANCH CONDICIONADO FINAL: {t_global_end - t_global_start:.2f} sec.")