# Dashboard de Saúde Pública — DataSUS | Brasil

Projeto de análise de dados de saúde pública com foco na evolução dos óbitos e dos registros de internação financiados pelo Sistema Único de Saúde (SUS), com recortes por Unidade da Federação, sexo e capítulo da CID-10. O projeto combina dados do Sistema de Informações sobre Mortalidade (SIM), do Sistema de Informações Hospitalares do SUS (SIH/SUS) e denominadores populacionais do IBGE.

> **Status de entrega:** o repositório contém a estrutura analítica, o processo reproduzível de coleta e preparação, testes automatizados, especificação do modelo e medidas DAX/Power Query. Os microdados oficiais não são versionados no GitHub. A última execução nacional registrada foi interrompida durante a coleta, antes da agregação e publicação; portanto, ainda não há tabelas agregadas oficiais publicadas neste repositório. Nenhum número demonstrativo ou dado sintético é apresentado como estatística oficial. O arquivo PBIX também ainda precisa ser montado e validado no Power BI Desktop.

## Objetivo de negócio

Disponibilizar uma visão comparável e rastreável de indicadores de mortalidade e utilização hospitalar do SUS, apoiando perguntas como:

- Como evoluem os óbitos por ano de ocorrência, UF de residência e capítulo da CID-10?
- Quais capítulos da CID-10 concentram mais registros de internação financiados pelo SUS?
- Como os perfis por sexo se distribuem entre óbitos e internações?
- Quais diferenças territoriais aparecem quando os volumes são contextualizados pela população residente?

O dashboard é descritivo e exploratório. Ele não estima risco individual, não mede qualidade assistencial e não estabelece causalidade entre internações e óbitos.

## Fontes oficiais e papel de cada base

| Base | Conteúdo utilizado | Referência temporal e geográfica |
|---|---|---|
| **SIM / DATASUS** | Declarações de óbito e causa básica (CID-10) | Ano da data do óbito; UF derivada do município de residência |
| **SIH/SUS / DATASUS** | Arquivos de AIH Reduzida (RD), diagnóstico principal e município de residência | Ano de competência do arquivo; UF derivada do município de residência |
| **IBGE / SIDRA** | População residente estimada, tabela 6579, variável 9324 | Ano e UF |

- [Portal de Dados Abertos do SUS — SIM](https://dadosabertos.saude.gov.br/dataset/sim)
- [DATASUS — Mortalidade desde 1996 pela CID-10](https://datasus.saude.gov.br/mortalidade-desde-1996-pela-cid-10)
- [DATASUS — Morbidade Hospitalar do SUS (SIH/SUS)](https://datasus.saude.gov.br/acesso-a-informacao/morbidade-hospitalar-do-sus-sih-sus)
- [DATASUS — Transferência de Arquivos](https://datasus.saude.gov.br/transferencia-de-arquivos/)
- [IBGE — SIDRA, tabela 6579](https://sidra.ibge.gov.br/tabela/6579)
- [IBGE — API SIDRA](https://apisidra.ibge.gov.br/)
- [PySUS — documentação de coleta](https://pysus.readthedocs.io/en/latest/)

## Escopo analítico

- **Cobertura automatizada publicada:** snapshot inicial de 2024, em todas as 27 UFs. A coleta local pode ser ampliada para 2019 a 2024 com os parâmetros do script, respeitando capacidade de processamento.
- **Mortalidade:** apenas óbitos não fetais (TIPOBITO = 2), agrupados pelo ano da data do óbito (DTOBITO).
- **Internações:** registros dos arquivos AIH Reduzida (RD), agrupados pelo ano de competência (ANO_CMPT). Cada linha contabilizada representa um registro de AIH no arquivo processado — não uma pessoa única.
- **Geografia:** UF de residência, obtida pelos dois primeiros dígitos do código do município de residência (CODMUNRES no SIM e MUNIC_RES no SIH). Isso evita misturar residência com local de atendimento. Registros sem código válido permanecem em “Não informada”, sem atribuição territorial artificial; eles não entram nas taxas por falta de denominador.
- **Causas:** capítulo da CID-10 derivado da causa básica no SIM e do diagnóstico principal no SIH. Os dois conceitos são mantidos separados no modelo e não devem ser interpretados como equivalentes.
- **Denominador:** a consulta automatizada à tabela SIDRA 6579 utiliza os anos 2019, 2020, 2021 e 2024, períodos disponibilizados para a série consultada. Taxas não são calculadas para anos sem denominador nessa tabela; não há interpolação ou preenchimento artificial de 2022 e 2023.

## Estrutura do repositório

~~~text
.
├── .github/workflows/       # validação contínua
├── data/
│   ├── raw/                 # microdados locais; não versionados
│   ├── reference/           # população IBGE local; não versionada
│   └── processed/           # CSVs agregados para o Power BI; não versionados
├── docs/                    # metodologia, dicionário e desenho analítico
├── powerbi/
│   ├── dax/                 # medidas DAX
│   └── power_query/         # consultas M para carregar CSVs
├── scripts/                 # coleta e preparação
├── src/saude_publica/       # transformações reutilizáveis
└── tests/                   # testes unitários
~~~

## Como executar

Recomendado: Python 3.11 ou superior em ambiente virtual.

~~~bash
# 1. Clonar e entrar no projeto
git clone https://github.com/dosjonny160-glitch/Dashboard-de-Sa-de-P-blica-DataSUS-.git
cd Dashboard-de-Sa-de-P-blica-DataSUS-

# 2. Criar ambiente e instalar dependências
python -m venv .venv
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Coletar os dados oficiais (Brasil, 2019–2024)
python scripts/01_coletar_dados.py

# 4. Preparar tabelas agregadas para o Power BI
python scripts/02_preparar_bases.py

# 5. Executar testes automatizados
pip install pytest
PYTHONPATH=src pytest -q
~~~

Para validar um recorte menor antes de executar o Brasil completo:

~~~bash
python scripts/01_coletar_dados.py --ufs CE --anos 2019 2020 2021 2024
python scripts/02_preparar_bases.py
~~~

A coleta nacional pode exigir espaço em disco e processamento significativos, pois o SIH/SUS é disponibilizado em arquivos mensais por UF. O manifesto `data/raw/manifesto_coleta.json` registra arquivos coletados e falhas. Uma coleta parcial retorna código de saída diferente de zero; corrija a conectividade ou a origem e execute novamente. Arquivos já existentes são preservados, a menos que `--sobrescrever` seja informado. Até a conclusão bem-sucedida da coleta e da etapa de agregação, os arquivos de saída descritos abaixo são o contrato esperado do pipeline, não resultados publicados.

## Saídas para o Power BI

Após a preparação, data/processed/ conterá:

| Arquivo | Granularidade |
|---|---|
| obitos_uf_ano_cid_sexo.csv | Ano do óbito × UF de residência × capítulo CID-10 × sexo |
| internacoes_uf_ano_cid_sexo.csv | Ano de competência × UF de residência × capítulo CID-10 × sexo |
| populacao_uf_ano.csv | Ano × UF |
| dimensao_uf.csv | Uma linha por UF, com nome e região |
| relatorio_qualidade.json | Totais processados, cobertura e verificações |

As instruções de importação, relacionamentos e medidas estão em [powerbi/README.md](powerbi/README.md), [powerbi/power_query/README.md](powerbi/power_query/README.md) e [powerbi/dax/medidas.dax](powerbi/dax/medidas.dax).

## Indicadores e interpretação

- **Óbitos:** soma dos registros não fetais do SIM.
- **Registros de AIH:** soma de linhas de AIH Reduzida do SIH/SUS, não pacientes únicos.
- **Taxa de mortalidade por 100 mil habitantes:** óbitos divididos pela população residente e multiplicados por 100.000, somente nos anos com denominador populacional disponível.
- **Registros de AIH por mil habitantes:** registros de AIH divididos pela população residente e multiplicados por 1.000, somente nos anos com denominador disponível.

Ao selecionar mais de um ano, o denominador corresponde à soma das populações anuais disponíveis (pessoas-ano). As medidas DAX limitam também o numerador aos mesmos anos válidos. O período selecionado e os anos com denominador devem permanecer visíveis no dashboard.

## Controles de qualidade

O pipeline valida colunas mínimas, conversão de datas, UF reconhecida, granularidade única das tabelas finais, valores não negativos e integridade básica da tabela populacional. As transformações são testadas com fixtures sintéticas rotuladas como testes — nenhum fixture é utilizado como resultado epidemiológico.

Limitações e decisões de interpretação estão documentadas em [docs/metodologia.md](docs/metodologia.md). O dicionário de campos derivados está em [docs/dicionario_dados.md](docs/dicionario_dados.md).

## Responsabilidade analítica

As bases do SIM e SIH/SUS possuem objetivos operacionais, fluxos de atualização e unidades de registro diferentes. Comparar seus totais diretamente pode induzir conclusões incorretas. O SIH/SUS cobre a produção hospitalar financiada pelo SUS; não representa todas as internações realizadas no país nem o universo completo de pacientes. A qualidade, a cobertura e a oportunidade dos registros podem variar entre locais e períodos.

Este projeto é uma análise descritiva de dados públicos e não substitui avaliação epidemiológica, investigação clínica ou decisão de gestão baseada em múltiplas fontes.


## Atualização automatizada de dados reais

O workflow `.github/workflows/atualizar-dados.yml` foi configurado para coletar SIM e SIH/SUS com PySUS a partir das fontes públicas oficiais e consultar população pela API oficial do IBGE/SIDRA. O recorte inicial é 2024, para todas as 27 UFs. A execução mais recente foi interrompida na etapa de coleta; as etapas de agregação, validação e publicação não foram executadas. Assim, o pipeline ainda não tem um snapshot nacional concluído. Quando a execução terminar com sucesso, somente tabelas agregadas, relatórios e manifesto de execução serão versionados.

Consulte [data/attribution.md](data/attribution.md) para a procedência das fontes e [data/processed/README.md](data/processed/README.md) para o conteúdo das tabelas publicadas.
