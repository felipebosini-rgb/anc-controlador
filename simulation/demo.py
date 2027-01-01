"""Demonstra A1, A2 e a captura sincronizada de quatro canais no computador."""

import argparse
import csv
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import numpy as np

from .captura import CANAIS, QUADROS_POR_BLOCO, capturar
from .sinais import TAXA_HZ, analisar, gerar

FREQUENCIA_HZ = 100.0
QUADROS = 40 * QUADROS_POR_BLOCO
PERDAS = {0, 15, 16, 39}


def _valor_csv(valor: float) -> str:
    return "" if np.isnan(valor) else f"{valor:.9g}"


def demonstrar(saida: Path, biblioteca: Path, fuso: ZoneInfo, semente: int) -> None:
    sinal = gerar(
        QUADROS,
        frequencia_hz=FREQUENCIA_HZ,
        amplitude=0.5,
        fases_deg=(0.0, 30.0, -45.0, 90.0),
        harmonicas=((2, 0.08), (3, 0.03)),
        ruido_rms=0.002,
        semente=semente,
    )
    captura = capturar(sinal, PERDAS, biblioteca)
    analise = analisar(captura.trecho, FREQUENCIA_HZ)
    metadados = {
        "origem": "simulado",
        "data_hora_utc": datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "fuso_instalacao": fuso.key,
        "semente": semente,
        "taxa_hz": TAXA_HZ,
        "bits": 24,
        "quadros_previstos": QUADROS,
        "quadros_perdidos": captura.quadros_perdidos,
        "amostras_perdidas_por_canal": captura.quadros_perdidos,
        "amostras_perdidas_total": captura.quadros_perdidos * CANAIS,
        "primeiro_quadro_analisado": captura.primeiro_quadro,
        "quadros_analisados": len(captura.trecho),
        "frequencia_da_fase_hz": FREQUENCIA_HZ,
    }

    campos = [
        *metadados,
        "canal",
        "pico_hz",
        "rms_dbfs",
        "fase_relativa_deg",
        "frequencia_hz",
        "amplitude_dbfs",
    ]
    with saida.open("x", encoding="utf-8", newline="") as arquivo:
        csv_saida = csv.DictWriter(arquivo, fieldnames=campos)
        csv_saida.writeheader()
        for canal in range(CANAIS):
            resumo = {
                **metadados,
                "canal": canal + 1,
                "pico_hz": _valor_csv(analise.pico_hz[canal]),
                "rms_dbfs": _valor_csv(analise.rms_dbfs[canal]),
                "fase_relativa_deg": _valor_csv(analise.fases_deg[canal]),
            }
            for frequencia, amplitude in zip(
                analise.frequencias_hz, analise.espectro_dbfs[:, canal], strict=True
            ):
                csv_saida.writerow(
                    {
                        **resumo,
                        "frequencia_hz": _valor_csv(frequencia),
                        "amplitude_dbfs": _valor_csv(amplitude),
                    }
                )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--biblioteca", type=Path, default=Path("build/captura_simulada.so"))
    parser.add_argument("--saida", type=Path, required=True, help="caminho de um CSV novo")
    parser.add_argument("--fuso", required=True, help="fuso IANA da instalação simulada")
    parser.add_argument("--semente", type=int, default=42)
    args = parser.parse_args()
    try:
        demonstrar(args.saida, args.biblioteca, ZoneInfo(args.fuso), args.semente)
    except (OSError, ValueError, ZoneInfoNotFoundError) as erro:
        parser.error(str(erro))


if __name__ == "__main__":
    main()
