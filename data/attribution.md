# Procedência e atribuição — Saúde Pública

- Sistema de Informações sobre Mortalidade (SIM): Ministério da Saúde / DATASUS, coleta via PySUS nos arquivos públicos oficiais.
- Sistema de Informações Hospitalares do SUS (SIH/SUS): Ministério da Saúde / DATASUS, microdados AIH Reduzida, coleta via PySUS nos arquivos públicos oficiais.
- População: IBGE / SIDRA, tabela 6579, variável 9324, consultada pela API oficial.
- Snapshot automatizado inicial: exercício de 2024, todas as 27 UFs.
- Camada publicada: somente agregados por ano, UF, capítulo CID-10 e sexo. Arquivos individuais brutos não são versionados.

Os manifestos registram a execução e as contagens obtidas. A cobertura da população segue os anos efetivamente disponibilizados pela tabela SIDRA; o pipeline não interpola períodos sem denominador.
