"""Demonstra a recuperação do percurso direto e do eco com dois alto-falantes."""

import argparse
import csv
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import numpy as np

from .percursos import Componente, estimar_percursos, simular_envio
from .sinais import TAXA_HZ

AMOSTRAS_SONDA = 2048
JANELA_AMOSTRAS = 512
DIRETOS = (
    ((38, 0.62), (69, 0.40), (104, 0.32), (143, 0.25)),
    ((115, 0.31), (82, 0.48), (52, 0.57), (91, 0.36)),
)
ECOS = (
    ((96, 0.21), (151, -0.18), (193, 0.44), (207, 0.12)),
    ((171, 0.20), (168, 0.23), (99, -0.16), (135, 0.11)),
)
CAMPOS = (
    "origem",
    "data_hora_utc",
    "fuso_instalacao",
    "semente",
    "taxa_hz",
    "cenario",
    "alto_falante",
    "microfone",
    "componente",
    "atraso_referencia_amostras",
    "atraso_estimado_amostras",
    "atraso_estimado_ms",
    "erro_atraso_amostras",
    "ganho_referencia_linear",
    "ganho_estimado_linear",
    "erro_ganho_linear",
)


def _indicadores(semente: int):
    sonda = np.random.default_rng(semente).normal(0, 0.1, AMOSTRAS_SONDA)
    for cenario in ("sem_eco", "com_eco"):
        for alto_falante, (diretos, ecos) in enumerate(zip(DIRETOS, ECOS, strict=True), start=1):
            percursos = tuple(
                (Componente(*direto), Componente(*eco))
                if cenario == "com_eco"
                else (Componente(*direto),)
                for direto, eco in zip(diretos, ecos, strict=True)
            )
            gravacoes = simular_envio(sonda, percursos, JANELA_AMOSTRAS)
            estimativas = estimar_percursos(sonda, gravacoes)
            for microfone, (referencias, encontrados) in enumerate(
                zip(percursos, estimativas, strict=True), start=1
            ):
                for indice, (referencia, estimado) in enumerate(
                    zip(referencias, encontrados, strict=True)
                ):
                    yield {
                        "cenario": cenario,
                        "alto_falante": alto_falante,
                        "microfone": microfone,
                        "componente": "direto" if indice == 0 else "eco",
                        "atraso_referencia_amostras": referencia.atraso_amostras,
                        "atraso_estimado_amostras": estimado.atraso_amostras,
                        "atraso_estimado_ms": estimado.atraso_amostras * 1000 / TAXA_HZ,
                        "erro_atraso_amostras": estimado.atraso_amostras
                        - referencia.atraso_amostras,
                        "ganho_referencia_linear": referencia.ganho_linear,
                        "ganho_estimado_linear": estimado.ganho_linear,
                        "erro_ganho_linear": estimado.ganho_linear - referencia.ganho_linear,
                    }


def demonstrar(saida: Path, fuso: ZoneInfo, semente: int) -> None:
    metadados = {
        "origem": "simulado",
        "data_hora_utc": datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "fuso_instalacao": fuso.key,
        "semente": semente,
        "taxa_hz": TAXA_HZ,
    }
    linhas = [{**metadados, **indicadores} for indicadores in _indicadores(semente)]
    with saida.open("x", encoding="utf-8", newline="") as arquivo:
        csv_saida = csv.DictWriter(arquivo, fieldnames=CAMPOS)
        csv_saida.writeheader()
        csv_saida.writerows(linhas)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, required=True, help="caminho de um CSV novo")
    parser.add_argument("--fuso", required=True, help="fuso IANA da instalação simulada")
    parser.add_argument("--semente", type=int, default=42)
    args = parser.parse_args()
    try:
        demonstrar(args.saida, ZoneInfo(args.fuso), args.semente)
    except (OSError, ValueError, ZoneInfoNotFoundError) as erro:
        parser.error(str(erro))


if __name__ == "__main__":
    main()
