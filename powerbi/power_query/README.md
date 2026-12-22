# Power Query — carga das tabelas agregadas

Execute primeiro os scripts Python; as consultas abaixo leem os CSVs gerados em data/processed/. No Power BI Desktop, crie um parâmetro de texto chamado PastaProjeto com o caminho absoluto da pasta data/processed/, incluindo a barra final. Exemplo no Windows: C:\Projetos\Dashboard-de-Saude-Publica-DataSUS\data\processed\.

Use uma consulta em branco para cada expressão, nomeando-as FatoObitos, FatoInternacoes, FatoPopulacao e DimUF.

## FatoObitos

~~~powerquery
let
    Fonte = Csv.Document(
        File.Contents(PastaProjeto & "obitos_uf_ano_cid_sexo.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {{"ano", Int64.Type}, {"uf", type text}, {"capitulo_cid10", type text}, {"sexo", type text}, {"quantidade", Int64.Type}},
        "pt-BR"
    )
in
    Tipos
~~~

## FatoInternacoes

~~~powerquery
let
    Fonte = Csv.Document(
        File.Contents(PastaProjeto & "internacoes_uf_ano_cid_sexo.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {{"ano", Int64.Type}, {"uf", type text}, {"capitulo_cid10", type text}, {"sexo", type text}, {"quantidade", Int64.Type}},
        "pt-BR"
    )
in
    Tipos
~~~

## FatoPopulacao

~~~powerquery
let
    Fonte = Csv.Document(
        File.Contents(PastaProjeto & "populacao_uf_ano.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {{"ano", Int64.Type}, {"uf", type text}, {"nome_uf", type text}, {"populacao", Int64.Type}, {"fonte", type text}},
        "pt-BR"
    )
in
    Tipos
~~~

## DimUF

~~~powerquery
let
    Fonte = Csv.Document(
        File.Contents(PastaProjeto & "dimensao_uf.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {{"uf", type text}, {"unidade_federativa", type text}, {"regiao", type text}},
        "pt-BR"
    )
in
    Tipos
~~~

Os arquivos utilizam UTF-8. Não transforme os códigos de UF em números, nem remova zeros à esquerda de códigos geográficos.
