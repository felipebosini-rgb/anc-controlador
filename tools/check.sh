#!/usr/bin/env bash
set -euo pipefail
tracked=$(mktemp)
trap 'rm -f "$tracked"' EXIT
git ls-files -z > "$tracked"
mapfile -d '' sources < <(grep -zE '\.(py|c|cc|cpp|cxx|h|hpp|hh|hxx)$' "$tracked")
mapfile -d '' native < <(grep -zE '\.(c|cc|cpp|cxx|h|hpp|hh|hxx)$' "$tracked")
xargs -0 -r python -m detect_secrets.pre_commit_hook --no-verify -- < "$tracked"
python tools/limits.py "${sources[@]}"
ruff format --check .
ruff check .
clang-format --dry-run --Werror "${native[@]}"
: "${UNITY_DIR:?Defina UNITY_DIR com os fontes do Unity 2.6.1}"
(cd "$UNITY_DIR" && sha256sum -c -) < tools/unity.sha256
flags=(-Wall -Wextra -Werror -I"$UNITY_DIR" -Icomponents -Ifirmware)
for file in "${native[@]}"; do
    case "$file" in
        *.c) gcc -std=c11 "${flags[@]}" -fsyntax-only "$file" ;;
        *.cpp|*.cc|*.cxx) g++ -std=c++17 "${flags[@]}" -fsyntax-only "$file" ;;
    esac
done
mkdir -p build
for file in tests/native/test_*.c; do
    gcc -std=c11 "${flags[@]}" "$file" "$UNITY_DIR/unity.c" -o build/test_native
    ./build/test_native
done
python -m pytest -q
