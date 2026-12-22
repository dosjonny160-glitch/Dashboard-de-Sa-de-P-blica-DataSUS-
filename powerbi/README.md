# Especificação do dashboard Power BI

## Páginas recomendadas

### 1. Visão geral

- Cartões: total de óbitos não fetais, total de registros de AIH e população de referência dos anos válidos.
- Série temporal: óbitos por ano de ocorrência e registros de AIH por ano de competência, em visuais separados.
- Mapa preenchido por UF: indicador selecionado e geografia de residência.
- Segmentadores: ano, região, UF, capítulo CID-10 e sexo.

### 2. Mortalidade

- Evolução anual dos óbitos não fetais.
- Distribuição por capítulo da CID-10 e sexo.
- Ranking de UFs e taxa bruta por 100 mil habitantes nos anos com população disponível.
- Exibir nota de que a taxa não é padronizada por idade.

### 3. Internações financiadas pelo SUS

- Registros de AIH por competência.
- Distribuição por capítulo CID-10, sexo e UF de residência.
- Registros de AIH por mil habitantes nos anos com denominador disponível.
- Exibir sempre o rótulo “registros de AIH”; não apresentar como pacientes únicos.

## Modelo semântico

Carregue as quatro tabelas geradas em data/processed/ e renomeie-as no modelo:

- obitos_uf_ano_cid_sexo → FatoObitos
- internacoes_uf_ano_cid_sexo → FatoInternacoes
- populacao_uf_ano → FatoPopulacao
- dimensao_uf → DimUF

Crie as dimensões compartilhadas abaixo com DAX ou Power Query e relacione-as em direção única (dimensão → fato):

| Dimensão | Relacionamento |
|---|---|
| DimUF[uf] | 1:* com FatoObitos[uf], FatoInternacoes[uf] e FatoPopulacao[uf] |
| DimAno[Ano] | 1:* com ano nas três tabelas fato/referência |
| DimCID[capitulo_cid10] | 1:* com capitulo_cid10 em FatoObitos e FatoInternacoes |
| DimSexo[sexo] | 1:* com sexo em FatoObitos e FatoInternacoes |

Não crie relacionamento entre as duas tabelas fato. Não relacione população a CID-10 ou sexo: a fonte populacional utilizada está agregada por UF e ano, sem abertura por causa ou sexo.

## Regras para publicação

1. Não misturar o ano do óbito (SIM) com ano de competência (SIH/SUS) como se fossem a mesma definição temporal.
2. Deixar claro que a série de população usada nas taxas cobre 2019, 2020, 2021 e 2024; as medidas DAX filtram o numerador para esses mesmos anos.
3. As taxas são brutas, não padronizadas por idade. Não comparar UFs sem considerar diferenças demográficas e de completude.
4. Não interpretar registros de AIH como pacientes únicos.
5. Não usar taxa por sexo: a população de referência não está desagregada por sexo.
6. Registros sem UF de residência válida permanecem na categoria “Não informada” nas contagens; as medidas de taxa excluem essa categoria, pois não há denominador populacional associado.

O arquivo de medidas está em dax/medidas.dax e os exemplos de importação estão em power_query/README.md.
