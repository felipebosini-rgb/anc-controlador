import csv
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from simulation.percursos import Componente, estimar_percursos, simular_envio


def test_simulacao_aplica_ganho_atraso_e_eco_nas_colunas_dos_microfones():
    sonda = np.array([0.5, 0.25])
    percursos = ((Componente(0, 1.0), Componente(3, -0.5)), (Componente(2, 2.0),))
    esperado = [[0.5, 0], [0.25, 0], [0, 1], [-0.25, 0.5], [-0.125, 0]]
    np.testing.assert_array_equal(simular_envio(sonda, percursos, 4), esperado)


@pytest.mark.parametrize("com_eco", [False, True])
def test_identificacao_recupera_todos_os_percursos_sem_acesso_as_referencias(com_eco):
    sonda = np.random.default_rng(97).normal(size=128)
    gravacoes = np.zeros((len(sonda) + 45, 4))
    for alto_falante in range(2):
        gravacoes.fill(0)
        atrasos = np.array([0, 3, 9, 20]) + alto_falante
        ganhos = np.array([0.15, -0.2, 0.3, 0.4]) + alto_falante / 100
        for mic, (atraso, ganho) in enumerate(zip(atrasos, ganhos, strict=True)):
            gravacoes[atraso : atraso + len(sonda), mic] = ganho * sonda
            if com_eco:
                inicio_eco = atraso + 24
                gravacoes[inicio_eco : inicio_eco + len(sonda), mic] -= (2 * ganho) * sonda

        estimados = estimar_percursos(sonda, gravacoes)
        assert len(estimados) == 4
        for mic, componentes in enumerate(estimados):
            atrasos_esperados = [atrasos[mic], atrasos[mic] + 24] if com_eco else [atrasos[mic]]
            ganhos_esperados = [ganhos[mic], -2 * ganhos[mic]] if com_eco else [ganhos[mic]]
            assert [item.atraso_amostras for item in componentes] == atrasos_esperados
            assert [item.ganho_linear for item in componentes] == pytest.approx(
                ganhos_esperados, abs=1e-12
            )


def test_ausencia_de_resposta_e_sonda_sem_banda_util():
    sonda = np.random.default_rng(3).normal(size=64)
    gravacoes = np.zeros((96, 2))
    assert estimar_percursos(sonda, gravacoes) == ((), ())
    with pytest.raises(ValueError, match="excita"):
        estimar_percursos(np.ones(96), gravacoes)


def test_demo_a3_relata_os_oito_percursos_e_um_eco_mais_forte(tmp_path):
    raiz = Path(__file__).resolve().parents[1]
    saida = tmp_path / "percursos.csv"
    comando = [
        sys.executable,
        "-m",
        "simulation.demo_a3",
        "--saida",
        str(saida),
        "--fuso",
        "America/Sao_Paulo",
    ]
    subprocess.run(comando, cwd=raiz, check=True)
    with saida.open(encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    assert {linha["origem"] for linha in linhas} == {"simulado"}
    assert {linha["taxa_hz"] for linha in linhas} == {"48000"}
    assert {linha["fuso_instalacao"] for linha in linhas} == {"America/Sao_Paulo"}
    (data,) = {linha["data_hora_utc"] for linha in linhas}
    assert data.endswith("Z")
    assert datetime.fromisoformat(data).utcoffset() == timedelta(0)

    assert len(linhas) == 24
    chaves_esperadas = {
        (cenario, str(af), str(mic), componente)
        for cenario, componente in [
            ("sem_eco", "direto"),
            ("com_eco", "direto"),
            ("com_eco", "eco"),
        ]
        for af in range(1, 3)
        for mic in range(1, 5)
    }
    assert {
        (linha["cenario"], linha["alto_falante"], linha["microfone"], linha["componente"])
        for linha in linhas
    } == chaves_esperadas
    for linha in linhas:
        assert linha["atraso_estimado_amostras"] == linha["atraso_referencia_amostras"]
        assert float(linha["atraso_estimado_ms"]) == pytest.approx(
            int(linha["atraso_estimado_amostras"]) / 48
        )
        assert float(linha["ganho_estimado_linear"]) == pytest.approx(
            float(linha["ganho_referencia_linear"]), abs=1e-12
        )
    direto, eco = [
        linha
        for linha in linhas
        if (linha["cenario"], linha["alto_falante"], linha["microfone"]) == ("com_eco", "1", "3")
    ]
    assert float(direto["ganho_estimado_linear"]) < float(eco["ganho_estimado_linear"])
    assert int(direto["atraso_estimado_amostras"]) < int(eco["atraso_estimado_amostras"])
    assert set(tmp_path.iterdir()) == {saida}
