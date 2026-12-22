# Dados processados

O script scripts/02_preparar_bases.py grava aqui as tabelas agregadas em CSV para importação no Power BI, além do relatório local de qualidade. Os arquivos gerados são ignorados pelo Git e não são fornecidos como amostra sintética. A granularidade e os campos estão descritos em docs/dicionario_dados.md.


## Snapshot público automatizado

O workflow publica o primeiro recorte real de 2024 para as 27 UFs após coleta pelo PySUS e consulta à API SIDRA. Os CSVs gerados são agregados; os arquivos brutos individuais não são publicados. O relatório de qualidade e o manifesto registram a cobertura obtida.
