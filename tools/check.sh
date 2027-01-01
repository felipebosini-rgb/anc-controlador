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
strict=(-std=c11 -pedantic-errors -Wconversion -Wshadow -Wdouble-promotion -Wstrict-prototypes)
san=(-g -O1 -fno-omit-frame-pointer -fno-sanitize-recover=all -no-pie)
components=()
for file in "${native[@]}"; do
    if [[ "$file" == components/*.c ]]; then
        components+=("$file")
    fi
    case "$file" in
        firmware/*.cpp|firmware/*.cc|firmware/*.cxx|components/*.cpp|components/*.cc|components/*.cxx)
            echo "Firmware próprio exige C11: $file" >&2
            exit 1 ;;
        *.c) gcc "${strict[@]}" "${flags[@]}" -fanalyzer -c "$file" -o /dev/null ;;
        *.cpp|*.cc|*.cxx) g++ -std=c++17 "${flags[@]}" -fsyntax-only "$file" ;;
    esac
done
mkdir -p build
for sanitizer in address undefined; do
    echo "Sanitizer: $sanitizer"
    gcc -std=c11 "${san[@]}" -fsanitize="$sanitizer" -c "$UNITY_DIR/unity.c" -o build/unity.o
    for file in tests/native/test_*.c; do
        gcc "${strict[@]}" "${flags[@]}" "${san[@]}" -fsanitize="$sanitizer" \
            "$file" "${components[@]}" build/unity.o -o build/test_native
        ./build/test_native
    done
done
python -m pytest -q
