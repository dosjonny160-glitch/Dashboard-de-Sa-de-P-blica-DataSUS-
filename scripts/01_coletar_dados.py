#!/usr/bin/env python3
"""Coleta microdados oficiais do SIM e SIH/SUS e denominadores do IBGE."""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from saude_publica.populacao import salvar_populacao  # noqa: E402
from saude_publica.transform import UF_BY_CODE  # noqa: E402

LOGGER = logging.getLogger("coleta_datasus")


def executar_com_retry(operacao, sistema: str, uf: str, ano: int, tentativas: int = 4):
    """Repete downloads oficiais interrompidos; os Parquets concluídos permitem retomar."""
    ultimo_erro = None
    for tentativa in range(1, tentativas + 1):
        try:
            return operacao()
        except Exception as exc:
            ultimo_erro = exc
            if tentativa == tentativas:
                break
            espera = min(20, 3 * (2 ** (tentativa - 1)))
            LOGGER.warning(
                "Falha transitória %s/%s/%s (tentativa %s/%s): %s. Nova tentativa em %ss.",
                sistema, uf, ano, tentativa, tentativas, exc, espera,
            )
            time.sleep(espera)
    raise RuntimeError(
        f"Download oficial falhou após {tentativas} tentativas ({sistema}, {uf}, {ano})."
    ) from ultimo_erro


def salvar_parquet(dados: pd.DataFrame, destino: Path) -> None:
    if not isinstance(dados, pd.DataFrame):
        raise TypeError(f"A origem retornou {type(dados).__name__}, não um pandas.DataFrame.")
    if dados.empty:
        raise ValueError("A origem retornou um DataFrame vazio; o arquivo não será tratado como coleta válida.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_name(f".{destino.stem}.tmp{destino.suffix}")
    try:
        dados.to_parquet(temporario, index=False)
        temporario.replace(destino)
    except Exception:
        temporario.unlink(missing_ok=True)
        raise


def coletar(args: argparse.Namespace) -> int:
    try:
        import pysus
    except ImportError as exc:
        raise SystemExit("PySUS não está instalado. Execute: pip install -r requirements.txt") from exc

    ufs = args.ufs or [info[0] for info in UF_BY_CODE.values()]
    anos = args.anos or list(range(2019, 2025))
    manifest = {
        "fonte": "DATASUS via PySUS (origem oficial)",
        "inicio_utc": datetime.now(timezone.utc).isoformat(),
        "arquivos": [],
        "falhas": [],
    }

    for sistema in ("SIM", "SIH"):
        if args.sistema != "ambos" and args.sistema.upper() != sistema:
            continue
        for ano in anos:
            for uf in ufs:
                destino = ROOT / "data" / "raw" / sistema / f"ano={ano}" / f"uf={uf}.parquet"
                if destino.exists() and not args.sobrescrever:
                    LOGGER.info("Já existe; ignorando: %s", destino.relative_to(ROOT))
                    continue
                try:
                    LOGGER.info("Coletando %s | %s | %s", sistema, uf, ano)
                    if sistema == "SIM":
                        dados = executar_com_retry(
                            lambda: pysus.ftp.sim(
                                state=uf,
                                year=ano,
                                source="origin",
                                as_dataframe=True,
                            ),
                            sistema, uf, ano,
                        )
                    else:
                        dados = executar_com_retry(
                            lambda: pysus.ftp.sih(
                                state=uf,
                                year=ano,
                                month=list(range(1, 13)),
                                source="origin",
                                as_dataframe=True,
                            ),
                            sistema, uf, ano,
                        )
                    salvar_parquet(dados, destino)
                    manifest["arquivos"].append({
                        "sistema": sistema,
                        "uf": uf,
                        "ano": ano,
                        "linhas": int(len(dados)),
                        "arquivo": str(destino.relative_to(ROOT)),
                    })
                except Exception as exc:  # registra falha e prossegue com as demais UFs
                    LOGGER.exception("Falha na coleta %s %s %s", sistema, uf, ano)
                    manifest["falhas"].append({
                        "sistema": sistema,
                        "uf": uf,
                        "ano": ano,
                        "erro": str(exc),
                    })

    if args.sistema in ("ambos", "populacao"):
        try:
            destino_pop = ROOT / "data" / "reference" / "populacao_ibge_sidra_6579.csv"
            salvar_populacao(destino_pop)
            manifest["populacao"] = str(destino_pop.relative_to(ROOT))
        except Exception as exc:
            LOGGER.exception("Falha na coleta da população IBGE/SIDRA")
            manifest["falhas"].append({"sistema": "IBGE/SIDRA", "erro": str(exc)})

    manifest["fim_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["concluido_sem_falhas"] = not manifest["falhas"]
    caminho_manifest = ROOT / "data" / "raw" / "manifesto_coleta.json"
    caminho_manifest.parent.mkdir(parents=True, exist_ok=True)
    caminho_manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    LOGGER.info(
        "Arquivos coletados: %s | Falhas: %s",
        len(manifest["arquivos"]),
        len(manifest["falhas"]),
    )
    if manifest["falhas"]:
        LOGGER.error(
            "Coleta parcial. Consulte %s e execute novamente para completar as partições.",
            caminho_manifest,
        )
        return 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--anos", nargs="+", type=int,
        help="Anos de competência/óbito. Padrão: 2019 a 2024.",
    )
    parser.add_argument(
        "--ufs", nargs="+", choices=[info[0] for info in UF_BY_CODE.values()],
        help="UFs; padrão: Brasil completo.",
    )
    parser.add_argument(
        "--sistema", choices=["ambos", "SIM", "SIH", "populacao"], default="ambos"
    )
    parser.add_argument(
        "--sobrescrever", action="store_true",
        help="Substitui arquivos brutos já coletados.",
    )
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s"
    )
    raise SystemExit(coletar(args))


if __name__ == "__main__":
    main()
