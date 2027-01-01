import csv
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from simulation.captura import QUADROS_POR_BLOCO, capturar
from simulation.sinais import ESCALA_PCM24, TAXA_HZ, analisar, gerar

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def biblioteca(tmp_path_factory):
    caminho = tmp_path_factory.mktemp("captura") / "captura.so"
    subprocess.run(
        [
            "gcc",
            "-std=c11",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-pedantic-errors",
            "-shared",
            "-fPIC",
            "components/captura_simulada.c",
            "-o",
            str(caminho),
        ],
        cwd=ROOT,
        check=True,
    )
    return caminho


def test_gerador_combina_seno_harmonicas_e_ruido_repetivel():
    config = dict(
        quadros=4800,
        frequencia_hz=100.0,
        amplitude=0.5,
        fases_deg=(0.0, 30.0),
        harmonicas=((2, 0.07), (3, 0.03)),
    )
    limpo = gerar(**config)
    theta = 2 * np.pi * 100 * np.arange(4800)[:, None] / TAXA_HZ + np.deg2rad([0.0, 30.0])
    esperado = 0.5 * np.sin(theta) + 0.07 * np.sin(2 * theta) + 0.03 * np.sin(3 * theta)
    np.testing.assert_allclose(limpo, esperado, atol=1e-14)
    ruido = gerar(**config, ruido_rms=0.01, semente=12)
    np.testing.assert_array_equal(ruido, gerar(**config, ruido_rms=0.01, semente=12))
    assert not np.array_equal(ruido, gerar(**config, ruido_rms=0.01, semente=23))
    assert np.std(ruido - limpo) == pytest.approx(0.01, rel=0.03)


def test_espectro_rms_e_fase_conferem_com_as_referencias_analiticas():
    config = dict(
        quadros=4800,
        frequencia_hz=200.0,
        amplitude=0.5,
        fases_deg=(170.0, -170.0, 80.0, 0.0),
        harmonicas=((2, 0.1),),
    )
    resultado = analisar(gerar(**config), 200.0)
    assert resultado.pico_hz == pytest.approx([200.0] * 4)
    assert resultado.rms_dbfs == pytest.approx([10 * np.log10((0.5**2 + 0.1**2) / 2)] * 4)
    assert resultado.fases_deg == pytest.approx([0.0, 20.0, -90.0, -170.0])
    assert resultado.espectro_dbfs[20] == pytest.approx([20 * np.log10(0.5)] * 4)
    assert resultado.espectro_dbfs[40] == pytest.approx([-20.0] * 4)


def test_espectro_nao_duplica_dc_nem_nyquist_e_fase_depende_da_referencia():
    sinal = np.zeros((480, 4))
    sinal[:, 1] = 0.5
    sinal[:, 2] = 0.5 * (-1.0) ** np.arange(480)
    sinal[:, 3] = 0.5 * np.sin(2 * np.pi * np.arange(480) / 480)
    resultado = analisar(sinal, 100.0)
    assert np.all(np.isnan(resultado.fases_deg))
    assert np.all(np.isnan(resultado.pico_hz[:2]))
    assert np.isneginf(resultado.rms_dbfs[0])
    assert np.all(np.isneginf(resultado.espectro_dbfs[:, 0]))
    assert resultado.espectro_dbfs[0, 1] == pytest.approx(20 * np.log10(0.5))
    assert resultado.espectro_dbfs[-1, 2] == pytest.approx(20 * np.log10(0.5))
    assert resultado.pico_hz[2] == pytest.approx(TAXA_HZ / 2)


def test_fase_funciona_fora_dos_bins_e_com_componente_dc():
    sinal = gerar(631, frequencia_hz=173.0, amplitude=0.5, fases_deg=(50.0, -30.0))
    sinal[:, 1] += 0.1
    resultado = analisar(sinal, 173.0)
    assert resultado.fases_deg == pytest.approx([0.0, -80.0])


def test_captura_preserva_quadros_e_canais_de_array_nao_contiguo(biblioteca):
    sinal = np.arange(7 * QUADROS_POR_BLOCO * 8).reshape(-1, 8)[:, ::2] / ESCALA_PCM24
    sinal = np.asfortranarray(sinal)[::-1]
    resultado = capturar(sinal, {0, 3, 6}, biblioteca)
    assert resultado.quadros_perdidos == 3 * QUADROS_POR_BLOCO
    assert resultado.primeiro_quadro == QUADROS_POR_BLOCO
    np.testing.assert_array_equal(
        resultado.trecho, sinal[QUADROS_POR_BLOCO : 3 * QUADROS_POR_BLOCO]
    )


def test_captura_sem_perdas_e_com_todos_os_blocos_perdidos(biblioteca):
    sinal = np.zeros((QUADROS_POR_BLOCO, 4))
    sinal[0] = [-1.5, 1.5, -1 / ESCALA_PCM24, 2 / ESCALA_PCM24]
    captura = capturar(sinal, set(), biblioteca)
    assert captura.quadros_perdidos == 0
    np.testing.assert_array_equal(
        captura.trecho[0], [-1, 1 - 1 / ESCALA_PCM24, -1 / ESCALA_PCM24, 2 / ESCALA_PCM24]
    )
    captura = capturar(sinal, {0}, biblioteca)
    assert captura.quadros_perdidos == QUADROS_POR_BLOCO
    assert captura.trecho.shape == (0, 4)


def test_demonstracao_exporta_apenas_indicadores_identificados(tmp_path, biblioteca):
    saida = tmp_path / "ensaio.csv"
    comando = [
        sys.executable,
        "-m",
        "simulation.demo",
        "--biblioteca",
        str(biblioteca),
        "--saida",
        str(saida),
        "--fuso",
        "America/Sao_Paulo",
    ]
    subprocess.run(comando, cwd=ROOT, check=True)
    with saida.open(newline="", encoding="utf-8") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    assert len(linhas) == 4 * (22 * QUADROS_POR_BLOCO // 2 + 1)
    assert set(linhas[0]) == {
        "origem",
        "data_hora_utc",
        "fuso_instalacao",
        "semente",
        "taxa_hz",
        "bits",
        "quadros_previstos",
        "quadros_perdidos",
        "amostras_perdidas_por_canal",
        "amostras_perdidas_total",
        "primeiro_quadro_analisado",
        "quadros_analisados",
        "frequencia_da_fase_hz",
        "canal",
        "pico_hz",
        "rms_dbfs",
        "fase_relativa_deg",
        "frequencia_hz",
        "amplitude_dbfs",
    }
    assert {linha["origem"] for linha in linhas} == {"simulado"}
    assert {linha["fuso_instalacao"] for linha in linhas} == {"America/Sao_Paulo"}
    (data,) = {linha["data_hora_utc"] for linha in linhas}
    assert data.endswith("Z")
    assert datetime.fromisoformat(data).utcoffset() == timedelta(0)
    canais = [linha for linha in linhas if linha["frequencia_hz"] == "100"]
    assert [linha["canal"] for linha in canais] == ["1", "2", "3", "4"]
    assert [float(linha["fase_relativa_deg"]) for linha in canais] == pytest.approx(
        [0, 30, -45, 90], abs=0.1
    )
    for linha in canais:
        assert linha["pico_hz"] == "100"
        assert linha["quadros_perdidos"] == "1920"
        assert linha["amostras_perdidas_por_canal"] == "1920"
        assert linha["amostras_perdidas_total"] == "7680"
        assert linha["primeiro_quadro_analisado"] == "8160"
        assert float(linha["rms_dbfs"]) == pytest.approx(-8.90, abs=0.02)
    assert set(tmp_path.iterdir()) == {saida}
    anterior = saida.read_bytes()
    assert subprocess.run(comando, cwd=ROOT, capture_output=True).returncode != 0
    assert saida.read_bytes() == anterior
