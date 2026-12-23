"""Funções determinísticas de padronização e agregação de dados SIM e SIH/SUS."""
from __future__ import annotations

import re
from collections.abc import Iterable

import pandas as pd

UF_BY_CODE = {
    "11": ("RO", "Rondônia", "Norte"), "12": ("AC", "Acre", "Norte"),
    "13": ("AM", "Amazonas", "Norte"), "14": ("RR", "Roraima", "Norte"),
    "15": ("PA", "Pará", "Norte"), "16": ("AP", "Amapá", "Norte"),
    "17": ("TO", "Tocantins", "Norte"), "21": ("MA", "Maranhão", "Nordeste"),
    "22": ("PI", "Piauí", "Nordeste"), "23": ("CE", "Ceará", "Nordeste"),
    "24": ("RN", "Rio Grande do Norte", "Nordeste"), "25": ("PB", "Paraíba", "Nordeste"),
    "26": ("PE", "Pernambuco", "Nordeste"), "27": ("AL", "Alagoas", "Nordeste"),
    "28": ("SE", "Sergipe", "Nordeste"), "29": ("BA", "Bahia", "Nordeste"),
    "31": ("MG", "Minas Gerais", "Sudeste"), "32": ("ES", "Espírito Santo", "Sudeste"),
    "33": ("RJ", "Rio de Janeiro", "Sudeste"), "35": ("SP", "São Paulo", "Sudeste"),
    "41": ("PR", "Paraná", "Sul"), "42": ("SC", "Santa Catarina", "Sul"),
    "43": ("RS", "Rio Grande do Sul", "Sul"), "50": ("MS", "Mato Grosso do Sul", "Centro-Oeste"),
    "51": ("MT", "Mato Grosso", "Centro-Oeste"), "52": ("GO", "Goiás", "Centro-Oeste"),
    "53": ("DF", "Distrito Federal", "Centro-Oeste"),
}
OUTPUT_COLUMNS = ["ano", "uf", "capitulo_cid10", "sexo", "quantidade"]


def _normalizar_nome(valor: object) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(valor).upper())


def _coluna(df: pd.DataFrame, aliases: Iterable[str], contexto: str) -> str:
    por_nome = {_normalizar_nome(col): str(col) for col in df.columns}
    for alias in aliases:
        encontrada = por_nome.get(_normalizar_nome(alias))
        if encontrada is not None:
            return encontrada
    esperadas = ", ".join(aliases)
    raise ValueError(
        f"Coluna obrigatória não encontrada em {contexto}. "
        f"Esperado um dos nomes: {esperadas}. Colunas recebidas: {list(df.columns)}"
    )


def _parsear_data_datasus(serie: pd.Series) -> pd.Series:
    texto = serie.astype("string").str.strip()
    data = pd.to_datetime(texto, format="%d%m%Y", errors="coerce")
    pendentes = data.isna()
    if pendentes.any():
        data.loc[pendentes] = pd.to_datetime(
            texto.loc[pendentes], format="%Y%m%d", errors="coerce"
        )
    pendentes = data.isna()
    if pendentes.any():
        data.loc[pendentes] = pd.to_datetime(
            texto.loc[pendentes], errors="coerce", dayfirst=True
        )
    return data


def _uf_por_codigo_municipal(serie: pd.Series) -> pd.Series:
    codigo = serie.astype("string").str.replace(r"\D", "", regex=True).str.zfill(6)
    cod_uf = codigo.str[:2]
    mapa = {codigo: dados[0] for codigo, dados in UF_BY_CODE.items()}
    return cod_uf.map(mapa).fillna("Não informada").astype("string")


def _padronizar_sexo(serie: pd.Series) -> pd.Series:
    codigo = serie.astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
    return codigo.map({"1": "Masculino", "2": "Feminino"}).fillna("Ignorado/não informado")


def classificar_cid10(valor: object) -> str:
    """Classifica um código CID-10 no capítulo correspondente, sem inferir subdiagnóstico."""
    codigo = re.sub(r"[^A-Z0-9]", "", str(valor).upper())
    match = re.match(r"^([A-Z])(\d{2})", codigo)
    if not match:
        return "CID-10 não informado/inválido"
    letra, numero_txt = match.groups()
    numero = int(numero_txt)

    if letra in {"A", "B"}:
        return "I — Algumas doenças infecciosas e parasitárias"
    if letra == "C" or (letra == "D" and numero <= 49):
        return "II — Neoplasias"
    if letra == "D" and 50 <= numero <= 89:
        return "III — Doenças do sangue e dos órgãos hematopoéticos"
    if letra == "E":
        return "IV — Doenças endócrinas, nutricionais e metabólicas"
    if letra == "F":
        return "V — Transtornos mentais e comportamentais"
    if letra == "G":
        return "VI — Doenças do sistema nervoso"
    if letra == "H" and numero <= 59:
        return "VII — Doenças do olho e anexos"
    if letra == "H" and 60 <= numero <= 95:
        return "VIII — Doenças do ouvido e da apófise mastoide"
    if letra == "I":
        return "IX — Doenças do aparelho circulatório"
    if letra == "J":
        return "X — Doenças do aparelho respiratório"
    if letra == "K":
        return "XI — Doenças do aparelho digestivo"
    if letra == "L":
        return "XII — Doenças da pele e do tecido subcutâneo"
    if letra == "M":
        return "XIII — Doenças do sistema osteomuscular e tecido conjuntivo"
    if letra == "N":
        return "XIV — Doenças do aparelho geniturinário"
    if letra == "O":
        return "XV — Gravidez, parto e puerpério"
    if letra == "P":
        return "XVI — Afecções originadas no período perinatal"
    if letra == "Q":
        return "XVII — Malformações congênitas e anomalias cromossômicas"
    if letra == "R":
        return "XVIII — Sintomas, sinais e achados anormais"
    if letra in {"S", "T"}:
        return "XIX — Lesões, envenenamentos e outras consequências de causas externas"
    if letra in {"V", "W", "X", "Y"}:
        return "XX — Causas externas de morbidade e mortalidade"
    if letra == "Z":
        return "XXI — Fatores que influenciam o estado de saúde e contato com serviços"
    if letra == "U":
        return "XXII — Códigos para propósitos especiais"
    return "CID-10 não informado/inválido"


def _agrupar(
    ano: pd.Series, uf: pd.Series, cid: pd.Series, sexo: pd.Series
) -> pd.DataFrame:
    base = pd.DataFrame({
        "ano": pd.to_numeric(ano, errors="coerce"),
        "uf": uf,
        "capitulo_cid10": cid.map(classificar_cid10),
        "sexo": _padronizar_sexo(sexo),
    })
    base = base.dropna(subset=["ano", "uf"])
    base["ano"] = base["ano"].astype("int16")
    ufs_validas = {dados[0] for dados in UF_BY_CODE.values()} | {"Não informada"}
    base = base[base["uf"].isin(ufs_validas)]
    resultado = (
        base.groupby(OUTPUT_COLUMNS[:-1], dropna=False)
        .size()
        .rename("quantidade")
        .reset_index()
        .sort_values(OUTPUT_COLUMNS[:-1], kind="stable")
        .reset_index(drop=True)
    )
    resultado["quantidade"] = resultado["quantidade"].astype("int64")
    return resultado[OUTPUT_COLUMNS]


def transformar_sim(df: pd.DataFrame) -> pd.DataFrame:
    """Produz óbitos não fetais por ano do óbito, UF de residência, CID-10 e sexo."""
    if df.empty:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)
    data_col = _coluna(df, ["DTOBITO", "DT_OBITO"], "SIM")
    municipio_col = _coluna(df, ["CODMUNRES", "CODMUN_RES"], "SIM")
    causa_col = _coluna(df, ["CAUSABAS", "CAUSA_BAS"], "SIM")
    sexo_col = _coluna(df, ["SEXO"], "SIM")
    tipo_col = _coluna(df, ["TIPOBITO", "TIPO_OBITO"], "SIM")

    tipo = df[tipo_col].astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
    nao_fetal = df.loc[tipo.eq("2")].copy()
    datas = _parsear_data_datasus(nao_fetal[data_col])
    if datas.isna().any():
        quantidade = int(datas.isna().sum())
        raise ValueError(
            f"SIM contém {quantidade} registro(s) não fetal(is) sem data de óbito válida."
        )
    anos = datas.dt.year
    ufs = _uf_por_codigo_municipal(nao_fetal[municipio_col])
    return _agrupar(anos, ufs, nao_fetal[causa_col], nao_fetal[sexo_col])


def transformar_sih(df: pd.DataFrame) -> pd.DataFrame:
    """Produz registros de AIH por ano de competência, UF de residência, CID-10 e sexo."""
    if df.empty:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)
    municipio_col = _coluna(df, ["MUNIC_RES", "CODMUNRES"], "SIH/SUS")
    causa_col = _coluna(df, ["DIAG_PRINC", "DIAGPRINC"], "SIH/SUS")
    sexo_col = _coluna(df, ["SEXO"], "SIH/SUS")

    try:
        # A competência de processamento é a referência temporal do arquivo SIH/RD.
        ano_col = _coluna(df, ["ANO_CMPT", "ANOCMPT"], "SIH/SUS")
        anos = pd.to_numeric(df[ano_col], errors="coerce")
    except ValueError:
        data_col = _coluna(df, ["DT_INTER", "DTINTERN"], "SIH/SUS")
        anos = _parsear_data_datasus(df[data_col]).dt.year

    if anos.isna().any():
        quantidade = int(anos.isna().sum())
        raise ValueError(
            f"SIH/SUS contém {quantidade} registro(s) sem ano de referência válido."
        )
    ufs = _uf_por_codigo_municipal(df[municipio_col])
    return _agrupar(anos, ufs, df[causa_col], df[sexo_col])
