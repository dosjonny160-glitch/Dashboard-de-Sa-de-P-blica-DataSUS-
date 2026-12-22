"""Consulta à API SIDRA do IBGE para obter denominadores populacionais por UF."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import requests

from .transform import UF_BY_CODE

SIDRA_URL = (
    "https://apisidra.ibge.gov.br/values/t/6579/n3/all/v/9324/p/"
    "2019|2020|2021|2024"
)
ANOS_POPULACAO_DISPONIVEIS = (2019, 2020, 2021, 2024)


def obter_populacao_uf(timeout: int = 120) -> pd.DataFrame:
    """Retorna população residente estimada do IBGE, tabela SIDRA 6579/variável 9324."""
    resposta = requests.get(SIDRA_URL, timeout=timeout)
    resposta.raise_for_status()
    payload = resposta.json()
    if not isinstance(payload, list) or len(payload) < 2:
        raise ValueError("A API SIDRA não retornou linhas de dados no formato esperado.")

    colunas = payload[0]
    dados = pd.DataFrame(payload[1:], columns=colunas)
    obrigatorias = {"D1C", "D1N", "D3C", "V"}
    ausentes = obrigatorias.difference(dados.columns)
    if ausentes:
        raise ValueError(f"Resposta SIDRA sem campos esperados: {sorted(ausentes)}")

    dados = dados.rename(
        columns={
            "D1C": "codigo_uf_ibge",
            "D1N": "nome_uf",
            "D3C": "ano",
            "V": "populacao",
        }
    )
    dados["codigo_uf_ibge"] = dados["codigo_uf_ibge"].astype(str).str.zfill(2)
    dados["ano"] = pd.to_numeric(dados["ano"], errors="coerce")
    dados["populacao"] = pd.to_numeric(
        dados["populacao"].astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False),
        errors="coerce",
    )
    dados["uf"] = dados["codigo_uf_ibge"].map(
        {codigo: info[0] for codigo, info in UF_BY_CODE.items()}
    )
    resultado = dados.dropna(subset=["ano", "populacao", "uf"])[
        ["ano", "uf", "nome_uf", "populacao"]
    ].copy()
    resultado["ano"] = resultado["ano"].astype("int16")
    resultado["populacao"] = resultado["populacao"].astype("int64")
    resultado = resultado[resultado["ano"].isin(ANOS_POPULACAO_DISPONIVEIS)]

    esperado = len(UF_BY_CODE) * len(ANOS_POPULACAO_DISPONIVEIS)
    if len(resultado) != esperado:
        raise ValueError(
            f"Cobertura populacional incompleta: {len(resultado)} linhas; esperado {esperado} "
            f"(27 UFs × {len(ANOS_POPULACAO_DISPONIVEIS)} anos). Não calcule taxas com base incompleta."
        )
    if resultado.duplicated(["ano", "uf"]).any() or (resultado["populacao"] <= 0).any():
        raise ValueError("A tabela populacional contém chaves duplicadas ou valores não positivos.")
    resultado["fonte"] = "IBGE — SIDRA, tabela 6579, variável 9324"
    return resultado.sort_values(["ano", "uf"]).reset_index(drop=True)


def salvar_populacao(destino: Path) -> pd.DataFrame:
    dados = obter_populacao_uf()
    destino.parent.mkdir(parents=True, exist_ok=True)
    dados.to_csv(destino, index=False, encoding="utf-8")
    return dados
