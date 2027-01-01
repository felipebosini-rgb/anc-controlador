"""Ponte em memória entre o laboratório Python e a leitura PCM24 em C11."""

import ctypes as c
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from .sinais import ESCALA_PCM24

CANAIS = 4
QUADROS_POR_BLOCO = 480


class _Estado(c.Structure):
    _fields_ = [
        ("blocos_previstos", c.c_uint32),
        ("proximo_bloco", c.c_uint32),
        ("blocos_perdidos", c.c_uint32),
    ]


def _biblioteca(caminho: Path) -> c.CDLL:
    lib = c.CDLL(str(caminho.resolve()))
    estado = c.POINTER(_Estado)
    lib.anc_captura_iniciar.argtypes = [estado, c.c_uint32]
    lib.anc_captura_iniciar.restype = None
    lib.anc_captura_ler.argtypes = [
        estado,
        c.c_uint32,
        c.POINTER(c.c_uint8),
        c.c_size_t,
        c.POINTER(c.c_int32),
        c.c_size_t,
    ]
    lib.anc_captura_ler.restype = c.c_bool
    lib.anc_captura_encerrar.argtypes = [estado]
    lib.anc_captura_encerrar.restype = None
    lib.anc_captura_quadros_perdidos.argtypes = [estado]
    lib.anc_captura_quadros_perdidos.restype = c.c_uint64
    return lib


def _empacotar(sinal: NDArray[np.float64]) -> NDArray[np.uint8]:
    inteiros = (
        np.rint(np.clip(sinal, -1, 1) * ESCALA_PCM24)
        .clip(-ESCALA_PCM24, ESCALA_PCM24 - 1)
        .astype(np.int32)
    )
    return np.ascontiguousarray(inteiros[..., None] >> np.array([0, 8, 16]), dtype=np.uint8)


@dataclass(frozen=True)
class Captura:
    trecho: NDArray[np.float64]
    primeiro_quadro: int
    quadros_perdidos: int


def capturar(sinal: NDArray[np.float64], perdas: set[int], biblioteca: Path) -> Captura:
    """Omite os blocos escolhidos e recupera o trecho contínuo mais longo."""
    if sinal.ndim != 2 or sinal.shape[1] != CANAIS or not np.all(np.isfinite(sinal)):
        raise ValueError("A captura exige quatro canais com amostras finitas.")
    blocos, resto = divmod(sinal.shape[0], QUADROS_POR_BLOCO)
    if resto or not 0 < blocos <= 2**32 - 1:
        raise ValueError("A captura exige blocos completos de 480 quadros.")
    if any(not 0 <= indice < blocos for indice in perdas):
        raise ValueError("Os índices das perdas devem estar dentro da captura.")

    lib = _biblioteca(biblioteca)
    estado = _Estado()
    lib.anc_captura_iniciar(c.byref(estado), blocos)
    melhor, inicio = [], 0
    atual = []
    for indice, bloco in enumerate(sinal.reshape(blocos, QUADROS_POR_BLOCO, CANAIS)):
        if indice in perdas:
            atual = []
            continue
        pcm = _empacotar(bloco)
        amostras = np.empty(bloco.shape, dtype=np.int32)
        aceito = lib.anc_captura_ler(
            c.byref(estado),
            indice,
            pcm.ctypes.data_as(c.POINTER(c.c_uint8)),
            pcm.nbytes,
            amostras.ctypes.data_as(c.POINTER(c.c_int32)),
            amostras.size,
        )
        if not aceito:
            raise ValueError(f"Bloco {indice} recusado pela captura C11.")
        atual.append(amostras)
        if len(atual) > len(melhor):
            melhor, inicio = atual, indice + 1 - len(atual)
    lib.anc_captura_encerrar(c.byref(estado))
    trecho = np.concatenate(melhor) / ESCALA_PCM24 if melhor else sinal[:0]
    return Captura(
        trecho, inicio * QUADROS_POR_BLOCO, lib.anc_captura_quadros_perdidos(c.byref(estado))
    )
