"""Geração determinística e análise de sinais para A1 e A2 no computador."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

TAXA_HZ = 48_000
ESCALA_PCM24 = 1 << 23


def gerar(
    quadros: int,
    *,
    frequencia_hz: float,
    amplitude: float,
    fases_deg: tuple[float, ...],
    harmonicas: tuple[tuple[int, float], ...] = (),
    ruido_rms: float = 0.0,
    semente: int = 0,
) -> NDArray[np.float64]:
    """Cria um sinal por canal. Amplitudes e ruído usam frações da escala cheia."""
    if quadros <= 0 or not 0 < frequencia_hz < TAXA_HZ / 2:
        raise ValueError("Informe uma duração positiva e uma frequência abaixo de Nyquist.")
    if not fases_deg or not np.all(np.isfinite(fases_deg)):
        raise ValueError("Informe fases finitas para os canais.")
    if not 0 <= amplitude <= 1 or not np.isfinite(ruido_rms) or ruido_rms < 0:
        raise ValueError("Amplitude ou RMS do ruído inválido.")

    fase = 2 * np.pi * frequencia_hz * np.arange(quadros) / TAXA_HZ
    fase = fase[:, None] + np.deg2rad(fases_deg)
    sinal = amplitude * np.sin(fase)
    for ordem, pico in harmonicas:
        if not isinstance(ordem, int) or not 2 <= ordem < TAXA_HZ / (2 * frequencia_hz):
            raise ValueError("Use ordens inteiras a partir de dois e abaixo de Nyquist.")
        if not 0 <= pico <= 1:
            raise ValueError("Amplitude de harmônica inválida.")
        sinal += pico * np.sin(ordem * fase)
    sinal += np.random.default_rng(semente).normal(0, ruido_rms, sinal.shape)
    return sinal


@dataclass(frozen=True)
class Analise:
    frequencias_hz: NDArray[np.float64]
    espectro_dbfs: NDArray[np.float64]
    rms_dbfs: NDArray[np.float64]
    pico_hz: NDArray[np.float64]
    fases_deg: NDArray[np.float64]


def analisar(sinal: NDArray[np.float64], frequencia_fase_hz: float) -> Analise:
    """Analisa uma sequência contínua com um canal por coluna."""
    if sinal.ndim != 2 or sinal.shape[0] < 3 or not sinal.shape[1]:
        raise ValueError("Informe pelo menos três quadros e um canal.")
    if not np.all(np.isfinite(sinal)) or not 0 < frequencia_fase_hz < TAXA_HZ / 2:
        raise ValueError("O sinal deve ser finito e a frequência de fase deve estar na faixa.")

    quadros = sinal.shape[0]
    frequencias_hz = np.fft.rfftfreq(quadros, 1 / TAXA_HZ)
    amplitudes = np.abs(np.fft.rfft(sinal, axis=0)) / quadros
    amplitudes[1 : (quadros + 1) // 2] *= 2
    picos = frequencias_hz[1 + np.argmax(amplitudes[1:], axis=0)]
    picos[np.max(amplitudes[1:], axis=0) < 0.5 / ESCALA_PCM24] = np.nan
    rms = np.sqrt(np.mean(np.square(sinal), axis=0))
    with np.errstate(divide="ignore"):
        return Analise(
            frequencias_hz=frequencias_hz,
            espectro_dbfs=20 * np.log10(amplitudes),
            rms_dbfs=20 * np.log10(rms),
            pico_hz=picos,
            fases_deg=_fase_relativa(sinal, frequencia_fase_hz),
        )


def _fase_relativa(sinal: NDArray[np.float64], frequencia_hz: float) -> NDArray[np.float64]:
    """Ajusta seno, cosseno e nível DC, com o canal 1 como referência."""
    theta = 2 * np.pi * frequencia_hz * np.arange(sinal.shape[0]) / TAXA_HZ
    base = np.column_stack((np.sin(theta), np.cos(theta), np.ones_like(theta)))
    seno, cosseno, _ = np.linalg.lstsq(base, sinal, rcond=None)[0]
    fases = np.rad2deg(np.arctan2(cosseno, seno))
    valido = np.hypot(seno, cosseno) >= 0.5 / ESCALA_PCM24
    relativas = (fases - fases[0] + 180) % 360 - 180
    return np.where(valido & valido[0], relativas, np.nan)
