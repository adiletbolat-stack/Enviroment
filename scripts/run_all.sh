#!/usr/bin/env bash
# HISTORICAL SYNTHETIC PIPELINE. This script defaults to the earlier synthetic
# marker research and is not the AI Loss E2 empirical entry point.
# Historical reproducible execution includes:
# 1. Unit tests
# 2. Data loading, validation, and quality filtering
# 3. Statistical analysis and hypothesis testing (RQ2 & RQ3)
# 4. Benchmarking verification
set -euo pipefail

# E2 is an isolated secondary-analysis profile. Its fixture/benchmark path does
# not call the historical synthetic marker pipeline or its paper generator.
if [ -z "${PYTHON:-}" ]; then
    if [ -x ".venv/Scripts/python.exe" ]; then
        PYTHON=".venv/Scripts/python.exe"
    elif [ -x ".venv/bin/python" ]; then
        PYTHON=".venv/bin/python"
    else
        PYTHON="python"
    fi
fi

PROFILE="synthetic"
MODE=""
E2_ARGS=()
if [ "${1:-}" = "--profile" ]; then
    PROFILE="${2:-}"
    if [ -z "$PROFILE" ]; then echo "--profile requires a value" >&2; exit 2; fi
    shift 2
fi
if [ "$PROFILE" = "ai_loss_e2" ]; then
    while [ "$#" -gt 0 ]; do
        case "$1" in
            --mode) MODE="${2:-}"; E2_ARGS+=(--mode "$MODE"); shift 2 ;;
            --input|--manifest|--output|--participants|--replicates|--measured-runs|--warmup-runs|--fixture-n|--bootstrap-reps|--seed)
                if [ "$#" -lt 2 ]; then echo "$1 requires a value" >&2; exit 2; fi
                E2_ARGS+=("$1" "$2"); shift 2 ;;
            *) echo "Unsupported ai_loss_e2 argument: $1" >&2; exit 2 ;;
        esac
    done
    if [ -z "$MODE" ]; then echo "ai_loss_e2 requires --mode inspect|validate|prepare|analyze|sensitivity|fixture|benchmark|empirical" >&2; exit 2; fi
    exec "$PYTHON" -m src.ai_loss_e2_cli "${E2_ARGS[@]}"
elif [ "$PROFILE" != "synthetic" ]; then
    echo "Unsupported profile: $PROFILE" >&2
    exit 2
fi

INPUT_ARG="${1:-}"
if [ "$INPUT_ARG" = "--sample" ] || [ ! -f "data/synthetic/main_dataset.csv" ]; then
    INTERIM_OUT="data/interim/sample/analysis_set.csv"
    TABLES_OUT="results/sample/tables"
    FIGURES_OUT="results/sample/figures"
    BENCHMARK_OUT="results/sample/benchmark"
else
    INTERIM_OUT="data/interim/analysis_set.csv"
    TABLES_OUT="results/tables"
    FIGURES_OUT="results/figures"
    BENCHMARK_OUT="results/benchmark"
fi

echo "=== [1/4] Running pytest unit tests ==="
"$PYTHON" -m pytest -q

echo "=== [2/4] Running dataset loading and preprocessing ==="
if [ "$INPUT_ARG" = "--sample" ] || [ ! -f "data/synthetic/main_dataset.csv" ]; then
    echo "Using sample dataset (data/sample/sample.csv)..."
    "$PYTHON" src/load_dataset.py --config configs/study.yaml --sample --output "$INTERIM_OUT"
else
    echo "Using full synthetic dataset (data/synthetic/main_dataset.csv)..."
    "$PYTHON" src/load_dataset.py --config configs/study.yaml --output "$INTERIM_OUT"
fi

echo "=== [3/4] Running hypothesis tests (RQ2 & RQ3) ==="
"$PYTHON" src/stats.py --config configs/study.yaml --input "$INTERIM_OUT" --tables-dir "$TABLES_OUT" --figures-dir "$FIGURES_OUT"

echo "=== [4/4] Running benchmark verification ==="
"$PYTHON" src/benchmark.py --config configs/config.yaml --n-runs 120 --out-dir "$BENCHMARK_OUT"

echo "=== Pipeline completed successfully! ==="
