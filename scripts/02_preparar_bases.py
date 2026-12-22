#!/usr/bin/env python3
"""Consolida os arquivos brutos em tabelas agregadas prontas para o Power BI."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from saude_publica.transform import UF_BY_CODE, transformar_sih, transformar_sim  # noqa: E402


def ler_parquets(pasta: Path) -> list[pd.DataFrame]:
    arquivos = sorted(pasta.rglob("*.parquet"))
    return [pd.read_parquet(arquivo) for arquivo in arquivos]


def consolidar(pasta: Path, funcao) -> pd.DataFrame:
    arquivos = ler_parquets(pasta)
    if not arquivos:
        raise FileNotFoundError(
            f"Nenhum arquivo Parquet encontrado em {pasta}. "
            "Execute primeiro 01_coletar_dados.py."
        )
    tabelas = [funcao(df) for df in arquivos]
    resultado = pd.concat(tabelas, ignore_index=True)
    chaves = ["ano", "uf", "capitulo_cid10", "sexo"]
    resultado = resultado.groupby(chaves, as_index=False, dropna=False)["quantidade"].sum()
    return resultado.sort_values(chaves).reset_index(drop=True)


def validar_tabela(df: pd.DataFrame, nome: str) -> None:
    if df.empty:
        raise ValueError(
            f"{nome}: a agregação resultou em uma tabela vazia; "
            "verifique a coleta e o esquema da origem."
        )
    chaves = ["ano", "uf", "capitulo_cid10", "sexo"]
    obrigatorias = set(chaves + ["quantidade"])
    if not obrigatorias.issubset(df.columns):
        raise ValueError(
            f"{nome}: faltam colunas {sorted(obrigatorias.difference(df.columns))}."
        )
    if df.duplicated(chaves).any():
        raise ValueError(f"{nome}: há combinações duplicadas na granularidade definida.")
    if df["quantidade"].isna().any() or (df["quantidade"] < 0).any():
        raise ValueError(f"{nome}: quantidade nula ou negativa.")
    ufs_validas = [info[0] for info in UF_BY_CODE.values()] + ["Não informada"]
    if not df["uf"].isin(ufs_validas).all():
        raise ValueError(f"{nome}: há códigos de UF não reconhecidos na tabela final.")


def main() -> None:
    sim_dir = ROOT / "data" / "raw" / "SIM"
    sih_dir = ROOT / "data" / "raw" / "SIH"
    destino = ROOT / "data" / "processed"
    destino.mkdir(parents=True, exist_ok=True)

    obitos = consolidar(sim_dir, transformar_sim)
    aih = consolidar(sih_dir, transformar_sih)
    validar_tabela(obitos, "SIM")
    validar_tabela(aih, "SIH/SUS")

    populacao_path = ROOT / "data" / "reference" / "populacao_ibge_sidra_6579.csv"
    if not populacao_path.exists():
        raise FileNotFoundError(
            "Tabela populacional ausente. Execute 01_coletar_dados.py para consultar o IBGE/SIDRA."
        )
    populacao = pd.read_csv(populacao_path)
    if populacao.duplicated(["ano", "uf"]).any() or (populacao["populacao"] <= 0).any():
        raise ValueError("Tabela populacional com chaves duplicadas ou população não positiva.")

    dimensao_uf = pd.DataFrame(
        [
            {"uf": dados[0], "unidade_federativa": dados[1], "regiao": dados[2]}
            for _, dados in sorted(UF_BY_CODE.items())
        ]
        + [{"uf": "Não informada", "unidade_federativa": "Não informada", "regiao": "Não classificada"}]
    )
    arquivos_saida = {
        "obitos_uf_ano_cid_sexo.csv": obitos,
        "internacoes_uf_ano_cid_sexo.csv": aih,
        "populacao_uf_ano.csv": populacao,
        "dimensao_uf.csv": dimensao_uf,
    }
    for nome, df in arquivos_saida.items():
        df.to_csv(destino / nome, index=False, encoding="utf-8")

    anos_com_populacao = sorted(populacao["ano"].unique().tolist())
    relatorio = {
        "status": "validado",
        "granularidade": "ano × UF de residência × capítulo CID-10 × sexo",
        "sim": {
            "linhas_agregadas": int(len(obitos)),
            "registros_contabilizados": int(obitos["quantidade"].sum()),
        },
        "sih_sus": {
            "linhas_agregadas": int(len(aih)),
            "registros_aih_contabilizados": int(aih["quantidade"].sum()),
        },
        "populacao": {
            "linhas": int(len(populacao)),
            "anos_disponiveis": anos_com_populacao,
        },
        "observacao": (
            "As taxas por população só devem ser exibidas nos anos "
            "com denominador IBGE disponível."
        ),
    }
    (destino / "relatorio_qualidade.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
