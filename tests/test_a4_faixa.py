"""Estende a prova ideal da A4 à faixa tonal com a janela existente de 100/100 ms.

A frequência é substituída só no teste, pois a demonstração publicada é de 100 Hz.
Cada bloco de 100 ms contém um número inteiro de ciclos nos tons selecionados.
A guarda do ensaio escoa a cauda antes da leitura final. Mesmo que seu início não
coincida com o início de um ciclo, a projeção usa a referência do mesmo intervalo.
"""

import cmath
import math

import pytest

from simulation import tonal
from simulation.demo_a4 import CENARIOS, ensaiar, identificar
from simulation.sinais import TAXA_HZ

JANELA = (100, 100)


@pytest.fixture(params=(40, 60, 80, 100, 120, 150, 200))
def frequencia(request, monkeypatch):
    frequencia_hz = request.param
    monkeypatch.setattr(tonal, "OMEGA", 2 * math.pi * frequencia_hz / TAXA_HZ)
    return frequencia_hz


@pytest.mark.parametrize("nome", ("direto", "eco"))
@pytest.mark.parametrize("fase", (0, 90, 225))
def test_faixa_tonal_confere_com_solucao_fechada(frequencia, nome, fase):
    percurso = CENARIOS[nome]
    controle, antes, final, curva = ensaiar(JANELA, percurso, identificar(percurso), fase)

    # Referência escalar dos ganhos e atrasos injetados, independente da calibração.
    h = sum(
        cmath.rect(
            componente.ganho_linear, -math.tau * frequencia * componente.atraso_amostras / TAXA_HZ
        )
        for componente in percurso
    )
    fonte = cmath.rect(0.2, math.radians(fase))
    assert not controle.falha and not controle.saturou
    assert antes == pytest.approx(abs(fonte), abs=1e-12)
    assert len(curva) == 10
    assert min(curva[-3:]) >= 10
    assert 20 * math.log10(antes / abs(final)) >= 10
    assert controle.comando == pytest.approx(-(1 - 2**-10) * fonte / h, abs=1e-12)
    assert final == pytest.approx(fonte * 2**-10, abs=1e-12)


@pytest.mark.parametrize("nome", ("direto", "eco"))
@pytest.mark.parametrize("fase", (0, 90, 225))
def test_faixa_tonal_suspende_com_polaridade_invertida(frequencia, nome, fase):
    percurso = CENARIOS[nome]
    controle, antes, final, curva = ensaiar(
        JANELA, percurso, identificar(percurso), fase, inverter=True
    )

    assert len(curva) == 1 and curva[0] < 0
    assert controle.falha == "reforco"
    assert controle.comando == 0j
    assert abs(final) == pytest.approx(antes, abs=1e-12)
