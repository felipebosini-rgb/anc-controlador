"""Ensaio comparativo A4. Todas as durações da configuração estão em ms."""

import argparse
import csv
import tracemalloc
from pathlib import Path
from time import process_time_ns

import numpy as np

from .demo_a3 import DIRETOS, ECOS, JANELA_AMOSTRAS
from .percursos import Componente, estimar_percursos, simular_envio
from .sinais import TAXA_HZ
from .tonal import TOL, Canal, Controle, Observador, fasor, portadora, resposta

JANELAS = ((100, 100), (50, 50), (20, 20), (10, 10), (50, 10), (20, 5))
MS = TAXA_HZ // 1000
DIRETO = Componente(*DIRETOS[0][0])
ECO = Componente(*ECOS[0][0])
CENARIOS = {"direto": (DIRETO,), "eco": (DIRETO, ECO)}


def identificar(percurso):
    sonda = np.random.default_rng(42).normal(0, 0.1, 2048)
    gravacao = simular_envio(sonda, (percurso,), JANELA_AMOSTRAS)
    return estimar_percursos(sonda, gravacao)[0]


def reducao(antes, depois):
    return 20 * np.log10(antes / max(abs(depois), np.finfo(float).eps))


def ensaiar(janela, percurso, modelo, fase, *, ruido=0.0, inverter=False):
    obs, passo = janela
    n = passo * MS
    rng = np.random.default_rng(1000 + fase)
    fonte = 0.2 * np.exp(1j * np.deg2rad(fase))

    def captar(base):
        return (fonte * base).real + rng.normal(0, ruido, len(base))

    base = portadora(-100 * MS, 100 * MS)
    fundo = captar(base)
    antes = abs(fasor(fundo, base))
    inicio = -obs * MS
    estimador = Observador(modelo, fundo[inicio:], base[inicio:])
    controle = Controle(resposta(modelo), antes)
    canal = Canal(percurso)
    sinal = -1 if inverter else 1
    inicial = fasor(fundo[inicio:], base[inicio:])
    controle.ajustar(antes, inicial)
    curva = []
    for i in range(10):
        base = portadora(i * n, n)
        emissao = controle.emitir(base)
        mic = captar(base) + sinal * canal.enviar(emissao)
        medido = fasor(mic, base)
        curva.append(reducao(antes, medido))
        residual = estimador.atualizar(mic, emissao, base, controle.comando)
        if i < 9 or abs(medido) > antes + TOL:
            controle.ajustar(medido, residual)
        if controle.falha:
            break

    # Medição de mesma duração após escoar a última transição.
    guarda = len(canal.cauda)
    guarda += -(len(curva) * n + guarda) % (10 * MS)
    base = portadora(len(curva) * n, guarda + len(fundo))
    mic = (fonte * base).real + sinal * canal.enviar(controle.emitir(base))
    mic[guarda:] += np.random.default_rng(2000 + fase).normal(0, ruido, len(fundo))
    final = fasor(mic[guarda:], base[guarda:])
    return controle, antes, final, curva


def indicadores(janela, percurso, modelo, fase):
    controle, antes, final, curva = ensaiar(janela, percurso, modelo, fase)
    falha, _, _, inversa = ensaiar(janela, percurso, modelo, fase, inverter=True)
    ruidoso, ref, resto, _ = ensaiar(janela, percurso, modelo, fase, ruido=0.02)
    convergiu = next((i + 1 for i in range(len(curva)) if min(curva[i:]) >= 10), None)
    return {
        "fase_deg": fase,
        "semente": 1000 + fase,
        "desligado_pico": antes,
        "ligado_pico": abs(final),
        "reducao_db": reducao(antes, final),
        "falha": controle.falha,
        "atualizacoes_10db": convergiu,
        "tempo_10db_ms": convergiu * janela[1] if convergiu else None,
        "min_ultimos_3_db": min(curva[-3:]),
        "inversao": falha.falha,
        "deteccao_ms": len(inversa) * janela[1] if falha.falha else None,
        "reducao_ruido_db": reducao(ref, resto),
        "falha_ruido": ruidoso.falha,
    }


def custo(janela, percurso, modelo):
    inicio = process_time_ns()
    for _ in range(10):
        ensaiar(janela, percurso, modelo, 0)
    cpu = (process_time_ns() - inicio) / 1e7
    tracemalloc.start()
    try:
        ensaiar(janela, percurso, modelo, 0)
        pico = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return {"adaptacao_ms": 10 * janela[1], "cpu_ms_ensaio": cpu, "pico_rastreado_bytes": pico}


def demonstrar(destino, medir=False):
    with Path(destino).open("x", newline="", encoding="utf-8") as arquivo:
        escritor = None
        for nome, percurso in CENARIOS.items():
            modelo = identificar(percurso)
            for janela in JANELAS:
                recursos = custo(janela, percurso, modelo) if medir else {}
                for fase in (0, 90, 225):
                    linha = dict(
                        origem="simulado",
                        cenario=nome,
                        taxa_hz=TAXA_HZ,
                        tom_hz=100,
                        observacao_ms=janela[0],
                        passo_ms=janela[1],
                    )
                    linha.update(indicadores(janela, percurso, modelo, fase))
                    linha.update(recursos)
                    if escritor is None:
                        escritor = csv.DictWriter(arquivo, fieldnames=list(linha))
                        escritor.writeheader()
                    escritor.writerow(linha)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--medir", action="store_true")
    args = parser.parse_args()
    demonstrar(args.csv, args.medir)
