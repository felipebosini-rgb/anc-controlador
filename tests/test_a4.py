"""Referência escalar independente do estimador e do gerador da A4."""

import cmath
import csv
import math

import numpy as np
import pytest

from simulation.demo_a4 import CENARIOS, JANELAS, demonstrar, ensaiar, identificar
from simulation.tonal import LIMITE, Canal, Controle, portadora


@pytest.mark.parametrize("janela", JANELAS)
@pytest.mark.parametrize("nome", CENARIOS)
def test_tres_pares_e_solucao_fechada(janela, nome):
    percurso = CENARIOS[nome]
    modelo = identificar(percurso)
    h = 0.62 * cmath.exp(-2j * math.pi * 38 / 480)
    if nome == "eco":
        h += 0.21 * cmath.exp(-2j * math.pi * 96 / 480)
    for fase in (0, 90, 225):
        c, antes, final, curva = ensaiar(janela, percurso, modelo, fase)
        d = cmath.rect(0.2, math.radians(fase))
        assert not c.falha and not c.saturou
        assert antes == pytest.approx(0.2)
        assert len(curva) == 10 and min(curva[-3:]) >= 10
        assert 20 * math.log10(antes / abs(final)) >= 10
        assert c.comando == pytest.approx(-(1 - 2**-10) * d / h, abs=1e-12)
        assert final == pytest.approx(d / 1024, abs=1e-12)


@pytest.mark.parametrize("janela", JANELAS)
@pytest.mark.parametrize("percurso", CENARIOS.values())
def test_inversao_apos_identificacao(janela, percurso):
    for fase in (0, 90, 225):
        c, antes, final, curva = ensaiar(
            janela, percurso, identificar(percurso), fase, inverter=True
        )
        assert len(curva) == 1 and curva[0] < 0
        assert c.falha == "reforco" and c.comando == 0
        assert abs(final) == pytest.approx(antes)


def test_limiar_ganho_e_referencia():
    c = Controle(1, 0.2)
    c.ajustar(0.2, 0.2)
    assert c.comando == -0.1
    c.ajustar(0.1, 0.1, referencia=False)
    assert c.falha == "referencia"
    c.ajustar(0.2, 0.2)
    assert c.comando == 0
    for h in (0, 1e-12, float("nan")):
        c = Controle(h, 0.2)
        c.ajustar(0.2, 0.2)
        assert c.falha == "ganho" and c.comando == 0
    c = Controle(1, 0.2)
    c.ajustar(0.20000001, 0.2)
    assert c.falha == "reforco"


def test_limitador_e_cauda_apos_corte():
    c = Controle(0.01, 0.2)
    c.ajustar(0.2, 0.2)
    base = portadora(0, 480)
    sinal = c.emitir(base)
    assert c.saturou and max(abs(sinal)) == LIMITE
    canal = Canal(CENARIOS["eco"])
    canal.enviar(sinal)
    c.ajustar(0.3, 0.3)
    cauda = canal.enviar(c.emitir(base))
    assert np.any(cauda[:96]) and not np.any(cauda[96:])


def test_ruido_nao_dispara_antes_da_primeira_emissao():
    p = CENARIOS["eco"]
    c, _, _, curva = ensaiar((20, 5), p, identificar(p), 225, ruido=0.02)
    assert not c.falha and curva[0] > 0


def test_csv_repetivel(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    demonstrar(a)
    demonstrar(b)
    assert a.read_bytes() == b.read_bytes()
    with a.open() as f:
        linhas = list(csv.DictReader(f))
    assert len(linhas) == 36
    assert all(linha["origem"] == "simulado" and linha["inversao"] == "reforco" for linha in linhas)
    assert all(1 <= int(linha["atualizacoes_10db"]) <= 10 for linha in linhas)
    assert not {"pcm", "audio", "amostras"} & linhas[0].keys()
    with pytest.raises(FileExistsError):
        demonstrar(a)


def test_mesmo_ruido_de_avaliacao_em_todas_as_janelas():
    p = CENARIOS["eco"]
    h = 0.62 * cmath.exp(-2j * math.pi * 38 / 480) + 0.21 * cmath.exp(-2j * math.pi * 96 / 480)
    erros = []
    for janela in JANELAS:
        c, _, final, _ = ensaiar(janela, p, identificar(p), 0, ruido=0.02)
        erros.append(final - (0.2 + h * c.comando))
    assert max(abs(e - erros[0]) for e in erros) < 1e-12
