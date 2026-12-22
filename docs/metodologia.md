# Metodologia e decisões analíticas

## 1. Pergunta de análise

Descrever a distribuição territorial e temporal dos registros de mortalidade e de internação financiados pelo SUS, estratificando por sexo e capítulo da CID-10. O escopo é nacional, com granularidade estadual, e busca produzir uma visão útil para exploração e comunicação de indicadores públicos.

## 2. Fontes e unidade de observação

### SIM

O Sistema de Informações sobre Mortalidade reúne registros originados das Declarações de Óbito. Para este projeto, cada registro não fetal identificado por TIPOBITO = 2 representa um óbito contabilizado. O ano é extraído da data do evento (DTOBITO), a causa utiliza a causa básica (CAUSABAS) e a geografia utiliza o município de residência (CODMUNRES). Óbitos fetais são excluídos da métrica geral e não devem ser somados a óbitos não fetais.

### SIH/SUS

O Sistema de Informações Hospitalares registra a produção hospitalar financiada pelo SUS, processada por meio de Autorizações de Internação Hospitalar. O projeto utiliza a família AIH Reduzida (RD). A medida é a quantidade de registros de AIH contidos nos arquivos processados. Não é uma contagem de pessoas únicas e não cobre internações exclusivamente financiadas fora do SUS.

O ano é definido pela competência do arquivo (ANO_CMPT), e o território é derivado de MUNIC_RES, não do local do estabelecimento ou da UF de gestão. O diagnóstico é o principal (DIAG_PRINC).

### População

A população residente é obtida na API SIDRA do IBGE, tabela 6579, variável 9324, por UF. O denominador é necessário para taxas comparáveis entre unidades com populações diferentes. O recorte automatizado utiliza 2019, 2020, 2021 e 2024. A tabela consultada não apresenta valores anuais para 2022 e 2023; por rigor, o pipeline não interpola, não replica valores de anos vizinhos e não calcula taxas para esses períodos.

## 3. Padronização geográfica

Os códigos municipais usados nas fontes têm formatos com seis ou sete dígitos. O processo normaliza o código como texto e extrai os dois primeiros dígitos, correspondentes ao código da UF. Os códigos são mapeados para as 27 unidades da Federação e suas cinco regiões. Registros sem código municipal utilizável são preservados na categoria “Não informada”; não são atribuídos a uma UF por aproximação. As medidas de taxa excluem essa categoria, pois ela não possui denominador populacional correspondente.

## 4. Classificação CID-10

O código de causa/diagnóstico é normalizado para letras e números e classificado em capítulo da CID-10, respeitando os intervalos próprios, inclusive as subdivisões do bloco D e do bloco H. Códigos vazios ou fora dos padrões esperados ficam em “CID-10 não informado/inválido”; não são descartados silenciosamente.

A causa básica no SIM e o diagnóstico principal no SIH são dimensões clínicas distintas. O mesmo capítulo pode aparecer nas duas tabelas, mas os eventos, finalidades dos sistemas e regras de registro são diferentes. Não se interpreta diferença entre seus volumes como relação causal ou como proporção de pacientes que morreram após internação.

## 5. Indicadores

**Contagens:** soma das linhas agregadas de óbitos e registros de AIH.

**Taxa de mortalidade (por 100 mil):**

~~~text
óbitos não fetais / população residente × 100.000
~~~

**Registros de AIH por mil habitantes:**

~~~text
registros de AIH / população residente × 1.000
~~~

Para seleções com vários anos, soma-se a população anual dos anos com denominador disponível (pessoas-ano), e o numerador é filtrado para os mesmos anos. A medida, portanto, é uma taxa agregada ponderada do intervalo, não a média aritmética das taxas anuais.

## 6. Período, atualizações e comparabilidade

O padrão é 2019–2024 para os arquivos SIM e SIH/SUS. O conteúdo publicado pode ser revisto pelo órgão responsável; a data da coleta e as versões devem ser preservadas no manifesto local. O intervalo padrão não é uma afirmação de que todos os anos possuem o mesmo grau de consolidação. O SIM pode apresentar dados preliminares e posteriormente atualizados; confirme a situação de cada ano antes de publicação externa.

O SIH/SUS utiliza ano de competência, enquanto o SIM utiliza ano de ocorrência. A comparação lado a lado deve explicitar essa diferença. Também não se deve somar arquivos de competências sobrepostas ou misturar diferentes famílias de AIH.

## 7. Qualidade e limitações

- Ausência de campo essencial causa erro explícito em vez de produzir um indicador incompleto sem aviso.
- Registros com município de residência não identificável não são atribuídos a uma UF por aproximação.
- Códigos CID-10 não mapeados permanecem em uma categoria de qualidade.
- As taxas não são estimadas em anos sem população de referência.
- O SIH/SUS não representa todo o sistema hospitalar brasileiro; representa registros de produção financiada pelo SUS.
- Não há identificador de pessoa única derivado na agregação, logo o projeto não afirma contar pacientes únicos.
- Contagens agregadas não substituem taxas padronizadas por idade. Comparações entre UFs devem considerar estruturas etárias e diferenças de completude/cobertura.

## 8. Reprodutibilidade

O processo de coleta, parâmetros, data de execução e falhas ficam registrados em data/raw/manifesto_coleta.json. Os microdados não são publicados pelo repositório; o usuário os obtém das fontes oficiais através do PySUS. As tabelas agregadas são geradas pelo script de preparação e passam por testes automatizados. Antes de publicar uma versão final do dashboard, registre no relatório de qualidade a data de coleta e as versões das bases.
