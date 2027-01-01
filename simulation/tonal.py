"""Controle síncrono de um tom de 100 Hz a 48 kHz. Somente simulação."""

from dataclasses import dataclass

import numpy as np

from .percursos import simular_envio
from .sinais import TAXA_HZ

OMEGA = 2 * np.pi * 100 / TAXA_HZ
LIMITE = 0.8
TOL = 1e-10


def portadora(inicio, tamanho):
    return np.exp(1j * OMEGA * np.arange(inicio, inicio + tamanho))


def fasor(sinal, base):
    """Projeção exata para blocos de múltiplos de meio período, sem DC."""
    return 2 * np.vdot(base, sinal) / len(base)


def resposta(percurso):
    return sum(c.ganho_linear * np.exp(-1j * OMEGA * c.atraso_amostras) for c in percurso)


@dataclass
class Controle:
    modelo: complex
    desligado: float
    comando: complex = 0j
    falha: str = ""
    saturou: bool = False

    def suspender(self, motivo):
        self.comando = 0j
        self.falha = motivo

    def ajustar(self, medido, residual, *, referencia=True):
        if self.falha:
            return
        if not referencia:
            return self.suspender("referencia")
        if not np.isfinite(self.modelo) or abs(self.modelo) < 1e-6:
            return self.suspender("ganho")
        if not np.isfinite([medido, residual, self.desligado]).all():
            return self.suspender("invalido")
        if abs(medido) > self.desligado + TOL:
            return self.suspender("reforco")
        novo = self.comando - 0.5 * residual / self.modelo
        if abs(novo) > LIMITE:
            novo *= LIMITE / abs(novo)
            self.saturou = True
        self.comando = novo

    def emitir(self, base):
        return np.clip((self.comando * base).real, -LIMITE, LIMITE)


class Canal:
    """Soma a cauda da convolução anterior, inclusive após a suspensão."""

    def __init__(self, percurso):
        self.percurso = percurso
        self.cauda = np.zeros(max(c.atraso_amostras for c in percurso))

    def enviar(self, sinal):
        n = len(self.cauda)
        saida = simular_envio(sinal, (self.percurso,), n + 1)[:, 0]
        saida[:n] += self.cauda
        self.cauda = saida[len(sinal) :].copy()
        return saida[: len(sinal)]


class Observador:
    """Reconstitui o residual em regime para o comando atual."""

    def __init__(self, modelo, fundo, base):
        self.canal = Canal(modelo)
        self.h = resposta(modelo)
        self.historico = fundo.copy()
        self.base = base

    def atualizar(self, microfone, emissao, base, comando):
        # Retira apenas a contribuição prevista, sem consultar o percurso real.
        inovacao = microfone - self.canal.enviar(emissao)
        n = len(emissao)
        self.historico = np.concatenate((self.historico[n:], inovacao))
        self.base = np.concatenate((self.base[n:], base))
        return fasor(self.historico, self.base) + self.h * comando
