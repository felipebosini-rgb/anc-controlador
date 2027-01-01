"""Modelo causal e identificação dos percursos acústicos da etapa A3."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class Componente:
    atraso_amostras: int
    ganho_linear: float


def simular_envio(
    sonda: NDArray[np.float64],
    percursos: tuple[tuple[Componente, ...], ...],
    janela_amostras: int,
) -> NDArray[np.float64]:
    """Simula as gravações sincronizadas para um alto-falante ativo."""
    if sonda.ndim != 1 or not sonda.size or not np.all(np.isfinite(sonda)):
        raise ValueError("A sonda deve ser um vetor finito e não vazio.")
    if janela_amostras < 1 or not percursos:
        raise ValueError("Informe uma janela positiva e pelo menos um microfone.")

    gravacoes = []
    for percurso in percursos:
        resposta = np.zeros(janela_amostras)
        for componente in percurso:
            atraso = componente.atraso_amostras
            if not 0 <= atraso < janela_amostras or not np.isfinite(componente.ganho_linear):
                raise ValueError("Atraso fora da janela ou ganho não finito.")
            resposta[atraso] += componente.ganho_linear
        gravacoes.append(np.convolve(sonda, resposta))
    return np.column_stack(gravacoes)


def estimar_percursos(
    sonda: NDArray[np.float64],
    gravacoes: NDArray[np.float64],
    *,
    ganho_minimo: float = 1e-6,
) -> tuple[tuple[Componente, ...], ...]:
    """Estima componentes por microfone em ordem de chegada a partir dos sinais."""
    if sonda.ndim != 1 or not sonda.size or not np.all(np.isfinite(sonda)):
        raise ValueError("A sonda deve ser um vetor finito e não vazio.")
    if gravacoes.ndim != 2 or not gravacoes.shape[1] or gravacoes.shape[0] < sonda.size:
        raise ValueError("Informe a gravação completa de pelo menos um microfone.")
    if not np.all(np.isfinite(gravacoes)) or not np.isfinite(ganho_minimo) or ganho_minimo <= 0:
        raise ValueError("A gravação deve ser finita e o ganho mínimo deve ser positivo.")

    amostras = gravacoes.shape[0]
    espectro_sonda = np.fft.rfft(sonda, n=amostras)
    amplitudes = np.abs(espectro_sonda)
    if amplitudes.min() <= max(1e-10 * amplitudes.max(), np.finfo(float).tiny):
        raise ValueError("A sonda não excita suficientemente todas as frequências da janela.")
    espectro_gravacoes = np.fft.rfft(gravacoes, axis=0)
    respostas = np.fft.irfft(espectro_gravacoes / espectro_sonda[:, None], n=amostras, axis=0)
    janela = amostras - sonda.size + 1
    return tuple(
        tuple(
            Componente(int(atraso), float(resposta[atraso]))
            for atraso in np.flatnonzero(np.abs(resposta) >= ganho_minimo)
        )
        for resposta in respostas[:janela].T
    )
