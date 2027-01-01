"""Exercise the real entry point in a separate, disposable Git index."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tools.limits import violations

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("suffix", [".py", ".cpp", ".c", ".h"])
def test_line_limits(tmp_path, suffix):
    path = tmp_path / ("probe" + suffix)
    for size in (400, 401):
        path.write_text("\n" * size)
        assert bool(list(violations(path))) == (size > 400)
    for size in (60, 61):
        header, tail = ("def f():", "    pass") if suffix == ".py" else ("void f(void) {", "}")
        path.write_text(header + "\n" * (size - 1) + tail + "\n")
        assert bool(list(violations(path))) == (size > 60)


@pytest.mark.parametrize(
    ("name", "data", "message"),
    [
        ("probe.py", "x=1\n", "Would reformat"),
        ("probe.py", "import sys\n", "F401"),
        ("probe.py", "# sample\n" * 401, "máximo 400"),
        ("probe.py", "def f():\n" + "    pass\n" * 60, "máximo 60"),
        ("probe.c", "int  x;\n", "clang-format"),
        ("probe.c", "void f(void) { int unused; }\n", "unused-variable"),
        ("probe.cpp", "void f() { int unused; }\n", "unused-variable"),
        ("probe.txt", "password = '" + "synthetic_probe_123" + "'\n", "Secret"),
        ("tests/test_probe.py", "def test_probe():\n    assert False\n", "B011"),
        ("tests/test_probe.py", "def test_probe():\n    assert 2 + 2 == 5\n", "1 failed"),
        ("tests/native/test_probe.c", None, "1 Failures"),
    ],
)
def test_pipeline_rejects(tmp_path, name, data, message):
    env = {**os.environ, "UNITY_DIR": str(Path(os.environ["UNITY_DIR"]).resolve())}
    for key in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"):
        env.pop(key, None)
    for item in ("tools", "tests/native", ".clang-format", "pyproject.toml"):
        src = ROOT / item
        if src.is_dir():
            shutil.copytree(src, tmp_path / item, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(src, tmp_path)
    if data is None:
        data = (ROOT / "tests/native/test_host.c").read_text().replace("8, CHAR_BIT", "7, CHAR_BIT")
    (tmp_path / name).write_text(data)
    for args in (["git", "init", "-q"], ["git", "add", "-f", "."]):
        subprocess.run(args, cwd=tmp_path, env=env, check=True)
    result = subprocess.run(
        ["bash", "tools/check.sh"], cwd=tmp_path, env=env, capture_output=True, text=True
    )
    assert result.returncode != 0
    assert message in result.stdout + result.stderr, result.stdout + result.stderr
