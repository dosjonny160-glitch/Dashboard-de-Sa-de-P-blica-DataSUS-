# Dicionário de dados analíticos

As tabelas abaixo são produzidas pelos scripts de preparação. Os nomes de campos são padronizados para português simples e não substituem os dicionários técnicos oficiais do DATASUS/IBGE.

## obitos_uf_ano_cid_sexo.csv

**Granularidade:** uma linha por ano × UF × capítulo CID-10 × sexo.

| Campo | Tipo | Definição |
|---|---|---|
| ano | inteiro | Ano extraído de DTOBITO, data do óbito. |
| uf | texto | Sigla da UF derivada do município de residência (CODMUNRES); registros sem código válido permanecem em “Não informada”. |
| capitulo_cid10 | texto | Capítulo CID-10 derivado da causa básica (CAUSABAS). |
| sexo | texto | Masculino, Feminino ou Ignorado/não informado, conforme código original. |
| quantidade | inteiro | Quantidade de registros não fetais agregados. |

## internacoes_uf_ano_cid_sexo.csv

**Granularidade:** uma linha por ano × UF × capítulo CID-10 × sexo.

| Campo | Tipo | Definição |
|---|---|---|
| ano | inteiro | Ano de competência (ANO_CMPT) do arquivo SIH/RD. |
| uf | texto | Sigla da UF derivada do município de residência (MUNIC_RES); registros sem código válido permanecem em “Não informada”. |
| capitulo_cid10 | texto | Capítulo CID-10 derivado do diagnóstico principal (DIAG_PRINC). |
| sexo | texto | Masculino, Feminino ou Ignorado/não informado. |
| quantidade | inteiro | Quantidade de linhas/registros de AIH agregados; não equivale a pacientes únicos. |

## populacao_uf_ano.csv

**Granularidade:** uma linha por ano × UF.

| Campo | Tipo | Definição |
|---|---|---|
| ano | inteiro | Ano de referência da estimativa populacional. |
| uf | texto | Sigla da unidade da Federação. |
| nome_uf | texto | Nome da unidade da Federação conforme SIDRA. |
| populacao | inteiro | População residente estimada em pessoas. |
| fonte | texto | Identificação da tabela e variável do IBGE. |

## dimensao_uf.csv

| Campo | Tipo | Definição |
|---|---|---|
| uf | texto | Sigla da UF, chave da dimensão. |
| unidade_federativa | texto | Nome oficial usual da UF. |
| regiao | texto | Grande Região: Norte, Nordeste, Sudeste, Sul ou Centro-Oeste. |

## Categorias de sexo

O pipeline padroniza os códigos 1 e 2 como Masculino e Feminino. Outros códigos ou valores ausentes ficam como Ignorado/não informado. A categoria deve ser mantida visível no dashboard e não redistribuída entre masculino e feminino.

## Capítulos CID-10

A classificação utiliza os intervalos de capítulos da CID-10, incluindo separação de C00–D48 e D50–D89, e de H00–H59 e H60–H95. Valores ausentes ou que não correspondam a um código válido são mantidos em CID-10 não informado/inválido.
