import pandas as pd
import pytest

from saude_publica.transform import classificar_cid10, transformar_sih, transformar_sim


def test_classificar_cid10_cobre_capitulos_relevantes():
    assert classificar_cid10("I10") == "IX — Doenças do aparelho circulatório"
    assert classificar_cid10("C50.9") == "II — Neoplasias"
    assert classificar_cid10("J18.9") == "X — Doenças do aparelho respiratório"
    assert classificar_cid10("V89") == "XX — Causas externas de morbidade e mortalidade"
    assert classificar_cid10(None) == "CID-10 não informado/inválido"


def test_transformar_sim_considera_obitos_nao_fetais_e_residencia():
    bruto = pd.DataFrame({
        "DTOBITO": ["01012019", "02012019", "03012019"],
        "CODMUNRES": ["230440", "230440", "355030"],
        "CAUSABAS": ["I10", "C509", "J189"],
        "SEXO": [1, 2, 1],
        "TIPOBITO": [2, 2, 1],
    })
    tratado = transformar_sim(bruto)
    assert tratado["quantidade"].sum() == 2
    assert set(tratado["uf"]) == {"CE"}
    assert set(tratado["ano"]) == {2019}
    assert set(tratado["sexo"]) == {"Masculino", "Feminino"}


def test_transformar_sih_usa_competencia_e_municipio_de_residencia():
    bruto = pd.DataFrame({
        "ANO_CMPT": [2020, 2020],
        "DT_INTER": ["01012019", "02012019"],
        "MUNIC_RES": ["2304400", "2304400"],
        "DIAG_PRINC": ["I10", "J189"],
        "SEXO": [1, 2],
    })
    tratado = transformar_sih(bruto)
    assert tratado["quantidade"].sum() == 2
    assert set(tratado["uf"]) == {"CE"}
    assert set(tratado["ano"]) == {2020}


def test_transformar_sih_fallback_para_data_quando_competencia_nao_existe():
    bruto = pd.DataFrame({
        "DT_INTER": ["01012021"], "MUNIC_RES": ["355030"],
        "DIAG_PRINC": ["C509"], "SEXO": [1],
    })
    tratado = transformar_sih(bruto)
    assert tratado.loc[0, "ano"] == 2021
    assert tratado.loc[0, "uf"] == "SP"


def test_transformar_sim_falha_quando_tipo_obito_nao_existe():
    bruto = pd.DataFrame({
        "DTOBITO": ["01012019"], "CODMUNRES": ["230440"],
        "CAUSABAS": ["I10"], "SEXO": [1],
    })
    with pytest.raises(ValueError, match="TIPOBITO"):
        transformar_sim(bruto)


def test_registros_sem_municipio_de_residencia_sao_preservados():
    bruto = pd.DataFrame({
        "DTOBITO": ["01012019"], "CODMUNRES": [None],
        "CAUSABAS": ["I10"], "SEXO": [1], "TIPOBITO": [2],
    })
    tratado = transformar_sim(bruto)
    assert tratado.loc[0, "uf"] == "Não informada"
    assert tratado.loc[0, "quantidade"] == 1



def test_classificar_cid10_d49_permanece_no_capitulo_de_neoplasias():
    assert classificar_cid10("D49") == "II — Neoplasias"


def test_transformar_sim_rejeita_data_de_obito_invalida():
    bruto = pd.DataFrame({
        "DTOBITO": ["data inválida"],
        "CODMUNRES": ["230440"],
        "CAUSABAS": ["I10"],
        "SEXO": [1],
        "TIPOBITO": [2],
    })
    with pytest.raises(ValueError, match="sem data de óbito válida"):
        transformar_sim(bruto)


def test_transformar_sih_rejeita_ano_de_competencia_invalido():
    bruto = pd.DataFrame({
        "ANO_CMPT": ["ano"],
        "MUNIC_RES": ["230440"],
        "DIAG_PRINC": ["I10"],
        "SEXO": [1],
    })
    with pytest.raises(ValueError, match="sem ano de referência válido"):
        transformar_sih(bruto)
