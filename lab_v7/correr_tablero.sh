#!/usr/bin/env bash
# ==============================================================================
# NEXUS LAB-V7 — CORREDOR POR TABLERO. Uso: bash correr_tablero.sh [f3|f4|todo] [ruta/tablero.env]
#   f3   = solo Fase 3 lab (la pesada)   |  f4 = Fase 4 lab + 4.5 A + 4.5 B   |  todo = f3 y luego f4
# Bitácora V0.1 (2026-11-06): creación. Orden del CRO: tablero único de control para la VM.
# Bitácora V0.5 (2026-11-28, lab-v9): interruptores NEXUS_LAB_AZAR (0|1, Fase 3 y 4), NEXUS_LAB_VALIDACION (0 o f ≤ 0.5) y NEXUS_LAB_DEDUP (0 o u ≤ 1)
#   de Fase 3, NEXUS_LAB_PUERTA_V (0|1) de Fase 4 y NEXUS_LAB_F3_SUFIJO (CSV de Fase 3 que lee Fase 4). En modo todo, si F3_SUFIJO no viene en el
#   tablero, se deduce de los interruptores de Fase 3 (v9_azar.sufijo_f3) para que Fase 4 lea lo que Fase 3 acaba de escribir. Defectos = lab-v8.
# Bitácora V0.4 (2026-11-13, lab-v8): METRICA y F3 aceptan v52 en todos los modos; con v52 se corre solo Fase 4 (4.5 no adaptada). NEXUS_LAB_F3_CENSO (0|1).
# Bitácora V0.3 (2026-11-10, lab-v8): interruptores NEXUS_LAB_CENSO (0|1) y NEXUS_LAB_VISTA_TOP (informes de Fase 4). Defectos = sin archivos nuevos.
# Bitácora V0.2 (2026-11-07, lab-v8): interruptores NEXUS_LAB_T (T|V3) y NEXUS_LAB_VIDA (3.0|3.1); CIERRE acepta dV3. Defectos = lab-v7.
# Corre desde la carpeta de trabajo que contiene los parquets de Fase 1&2.
# ==============================================================================
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODO="${1:-todo}"; TABLERO="${2:-$RAIZ/lab_v7/tablero_lab.env}"
[ -f "$TABLERO" ] || { echo "No existe el tablero: $TABLERO"; exit 2; }
set -a; . "$TABLERO"; set +a
export PYTHONPATH="$RAIZ:$RAIZ/lab_v7:${PYTHONPATH:-}"
case "$NEXUS_LAB_METRICA" in final|v7|v52) ;; *) echo "METRICA inválida"; exit 2;; esac
SOLO_F4=0; if [ "$NEXUS_LAB_METRICA" = v52 ] || [ "${NEXUS_LAB_F3:-main}" = v52 ]; then SOLO_F4=1; fi   # [JUEZ-V52] Fase 4.5 no está adaptada a v52
case "$NEXUS_LAB_F3" in main|v7|v52) ;; *) echo "F3 inválido"; exit 2;; esac
case "$NEXUS_LAB_CIERRE" in T_terminal|dT_cont|G_pips|V3|dV3) ;; *) echo "CIERRE inválido"; exit 2;; esac
NEXUS_LAB_T="${NEXUS_LAB_T:-T}"; NEXUS_LAB_VIDA="${NEXUS_LAB_VIDA:-3.0}"; export NEXUS_LAB_T NEXUS_LAB_VIDA   # [LAB-V8] defectos = lab-v7
case "$NEXUS_LAB_T" in T|V3) ;; *) echo "T inválido"; exit 2;; esac
case "$NEXUS_LAB_VIDA" in 3.0|3.1) ;; *) echo "VIDA inválida"; exit 2;; esac
case "$NEXUS_LAB_TAMANO" in off|A|B) ;; *) echo "TAMANO inválido"; exit 2;; esac
NEXUS_LAB_CENSO="${NEXUS_LAB_CENSO:-0}"; NEXUS_LAB_VISTA_TOP="${NEXUS_LAB_VISTA_TOP:-50}"; export NEXUS_LAB_CENSO NEXUS_LAB_VISTA_TOP   # [LAB-V8 informes] defecto = sin archivos nuevos
case "$NEXUS_LAB_CENSO" in 0|1) ;; *) echo "CENSO inválido"; exit 2;; esac
case "$NEXUS_LAB_VISTA_TOP" in ''|*[!0-9]*) echo "VISTA_TOP inválido"; exit 2;; esac
case "$NEXUS_LAB_NULO" in 0|1) ;; *) echo "NULO inválido"; exit 2;; esac
NEXUS_LAB_F3_CENSO="${NEXUS_LAB_F3_CENSO:-0}"; export NEXUS_LAB_F3_CENSO   # [CENSO-F3] defecto = sin censo
case "$NEXUS_LAB_F3_CENSO" in 0|1) ;; *) echo "F3_CENSO inválido"; exit 2;; esac
NEXUS_LAB_AZAR="${NEXUS_LAB_AZAR:-0}"; NEXUS_LAB_PUERTA_V="${NEXUS_LAB_PUERTA_V:-0}"; NEXUS_LAB_VALIDACION="${NEXUS_LAB_VALIDACION:-0}"; NEXUS_LAB_DEDUP="${NEXUS_LAB_DEDUP:-0}"   # [LAB-V9] defectos = lab-v8
case "$NEXUS_LAB_AZAR" in 0|1) ;; *) echo "AZAR inválido"; exit 2;; esac
case "$NEXUS_LAB_PUERTA_V" in 0|1) ;; *) echo "PUERTA_V inválida"; exit 2;; esac
case "$NEXUS_LAB_VALIDACION" in 0|0.[0-9]|0.[0-9][0-9]) ;; *) echo "VALIDACION inválida (0 o decimal ≤ 0.5)"; exit 2;; esac
case "$NEXUS_LAB_DEDUP" in 0|1|0.[0-9]|0.[0-9][0-9]) ;; *) echo "DEDUP inválido (0 o decimal ≤ 1)"; exit 2;; esac
if [ -z "${NEXUS_LAB_F3_SUFIJO:-}" ] && [ "$MODO" = todo ]; then
  NEXUS_LAB_F3_SUFIJO="$(python -c "import os, v9_azar as A; print(A.sufijo_f3(os.environ['NEXUS_LAB_AZAR'] == '1', float(os.environ['NEXUS_LAB_VALIDACION']), float(os.environ['NEXUS_LAB_DEDUP'])))")"
fi
NEXUS_LAB_F3_SUFIJO="${NEXUS_LAB_F3_SUFIJO:-}"; export NEXUS_LAB_AZAR NEXUS_LAB_PUERTA_V NEXUS_LAB_VALIDACION NEXUS_LAB_DEDUP NEXUS_LAB_F3_SUFIJO
if [ -n "${NEXUS_LAB_N_SIM:-}" ] && [ -n "${NEXUS_LAB_STARTUP:-}" ] && [ "$NEXUS_LAB_STARTUP" -ge "$NEXUS_LAB_N_SIM" ]; then echo "STARTUP debe ser menor que N_SIM"; exit 2; fi
python -c "import nexus_tablero as T; print('GEOMETRÍA:', T.N_FOLDS, 'folds | ratio', T.RATIO_TRAIN_TEST, '| reserva', T.RESERVA_FINAL, '| FIFO', T.MEMORIA_FIFO, '| hash', T.hash_params())"
if [ "$NEXUS_LAB_NULO" = 1 ] && [ "$NEXUS_LAB_TAMANO" != off ]; then echo "NULO=1 con TAMANO≠off no es exportable"; exit 2; fi
echo "TABLERO: simbolos=${NEXUS_LAB_SIMBOLOS:-TODOS} n_sim=${NEXUS_LAB_N_SIM:-20000} startup=${NEXUS_LAB_STARTUP:-5000} metrica=$NEXUS_LAB_METRICA f3=$NEXUS_LAB_F3 cierre=$NEXUS_LAB_CIERRE t=$NEXUS_LAB_T vida=$NEXUS_LAB_VIDA tamano=$NEXUS_LAB_TAMANO nulo=$NEXUS_LAB_NULO censo=$NEXUS_LAB_CENSO f3_censo=$NEXUS_LAB_F3_CENSO vista=$NEXUS_LAB_VISTA_TOP medir=$NEXUS_LAB_F3_MEDIR v9[azar=$NEXUS_LAB_AZAR validacion=$NEXUS_LAB_VALIDACION dedup=$NEXUS_LAB_DEDUP puerta_v=$NEXUS_LAB_PUERTA_V f3_sufijo=${NEXUS_LAB_F3_SUFIJO:-ninguno}] | $(pwd)"
if [ "$MODO" = f3 ] || [ "$MODO" = todo ]; then python "$RAIZ/lab_v7/Fase_3_lab.py"; fi
if [ "$MODO" = f3 ] || { [ "$MODO" = todo ] && [ "$NEXUS_LAB_F3_MEDIR" != 0 ]; }; then exit 0; fi
if [ "$MODO" = f4 ] || [ "$MODO" = todo ]; then
  python "$RAIZ/lab_v7/Fase_4_lab.py"
  if [ "$SOLO_F4" = 1 ]; then echo "[JUEZ-V52] METRICA o F3 = v52: Fase 4.5 A/B no están adaptadas; se corre solo Fase 4."; exit 0; fi
  python "$RAIZ/lab_v7/Fase_4_5_lab_A.py"; python "$RAIZ/lab_v7/Fase_4_5_lab_B.py"
fi
