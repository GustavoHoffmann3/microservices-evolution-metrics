# AGENTS.md

## Objetivo do repositório

Este repositório faz parte de uma pesquisa acadêmica sobre a evolução de sistemas de microsserviços.

O objetivo é extrair, validar, documentar e consolidar métricas de software de diferentes projetos e versões, utilizando metodologias reproduzíveis e comparáveis.

## Projeto de referência

O TeaStore é o projeto piloto da pesquisa.

Antes de implementar uma nova extração, consulte:

- README.md
- documentacao/
- ambientes/
- ferramentas/TeaStore/
- resultados/TeaStore/
- resultados/TeaStore/consolidado/dicionario_metricas.csv

Utilize os scripts, resultados e documentos existentes como referência metodológica.

## Regras obrigatórias

- Não modificar os resultados originais do TeaStore.
- Não alterar as definições das métricas sem autorização.
- Não inventar valores, evidências ou resultados de execução.
- Não substituir valores ausentes por zero.
- Não classificar automaticamente evidências inconclusivas como ausência de problemas.
- Não incluir métricas que foram retiradas do escopo da pesquisa.
- Registrar todas as adaptações necessárias para o novo projeto.
- Registrar as versões das ferramentas e os parâmetros utilizados.
- Preservar os hashes dos commits analisados.
- Não alterar o código-fonte dos projetos analisados.
- Não exportar credenciais, tokens ou informações sensíveis.
- Não realizar commits, pushes ou alterações destrutivas sem autorização.

## Procedimento de extração

1. Analisar a arquitetura e a estrutura do projeto.
2. Identificar os microsserviços e módulos compartilhados.
3. Identificar tecnologias, mecanismos de comunicação e persistência.
4. Propor as versões e commits que serão analisados.
5. Avaliar a aplicabilidade de cada métrica.
6. Identificar os extratores reutilizáveis e as adaptações necessárias.
7. Apresentar o planejamento para aprovação.
8. Implementar os extratores e executar testes controlados.
9. Realizar pilotos em versões representativas.
10. Apresentar os resultados dos pilotos para revisão.
11. Após aprovação, executar a extração completa.
12. Validar os resultados.
13. Consolidar os arquivos CSV.
14. Documentar a metodologia, os resultados e as limitações.

## Métricas com limitações

CCP: não consolidar valores sem validação adequada.

Eigenvector Centrality: verificar as condições do grafo e a aplicabilidade do método.

OPN: distinguir valores provisórios de valores metodologicamente validados.

God Service e Nano Service: identificar candidatos, sem confirmar automaticamente a existência dos smells.

Shared Database, Shared Persistence e Cross-Service Data Access: preservar a distinção entre ocorrências identificadas, não identificadas e inconclusivas.

Hardcoded Endpoints e Distributed Monolith estão fora do escopo atual.

## Organização dos arquivos

Criar os extratores específicos em ferramentas/NOME_PROJETO/.

Armazenar os resultados em resultados/NOME_PROJETO/.

Armazenar os resultados temporários em execucoes/NOME_PROJETO/.

Armazenar a documentação em documentacao/.

Utilizar a pasta ambientes/ para registrar as dependências necessárias.

Preservar os padrões de nomenclatura e os formatos de saída utilizados no TeaStore sempre que forem metodologicamente compatíveis.

## Critérios de conclusão

Uma extração somente pode ser considerada concluída quando:

- Os scripts foram efetivamente executados.
- Os testes controlados foram aprovados.
- Os resultados foram validados.
- Os commits analisados foram registrados.
- As limitações foram documentadas.
- Os arquivos consolidados foram gerados.
- As métricas não aplicáveis foram identificadas.
- As alterações metodológicas foram aprovadas pelo pesquisador.

## Documentação obrigatória

Antes de iniciar a análise de um novo projeto,
consultar os seguintes arquivos:

- `documentacao/metodologia-geral.md`
- `documentacao/protocolo-extracao.md`
- `catalogo/dicionario_metricas.csv`
- `configuracoes/modelo_projeto.json`

Consultar também os scripts, resultados e
documentações existentes do TeaStore.

Os arquivos acima complementam as instruções
deste AGENTS.md.

Em caso de divergência metodológica, registrar
o problema e solicitar esclarecimento antes de
alterar o procedimento de extração.