# Status de entrega

## Estrutura publicada

- Fontes de dados oficiais identificadas e metodologia de integração documentada.
- Scripts de coleta SIM, SIH/SUS e população IBGE/SIDRA.
- Transformações analíticas e classificação por capítulo CID-10.
- Tabelas de saída especificadas para Power BI, com Power Query e medidas DAX.
- Testes unitários para regras críticas de transformação.
- Pipeline de validação contínua configurado no GitHub Actions.

## Etapas operacionais que dependem de execução local

1. Executar a coleta das bases oficiais em ambiente com acesso à internet e espaço em disco adequado.
2. Gerar as tabelas agregadas e revisar o relatório local de qualidade.
3. Montar e validar as páginas no Power BI Desktop.
4. Publicar o arquivo PBIX e uma prévia visual após conferência dos números e dos filtros.

Os itens acima não são apresentados como concluídos enquanto os arquivos e resultados correspondentes não existirem. Não há dados simulados no repositório.
