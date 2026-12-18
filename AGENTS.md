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

## Relatórios de execução e rastreabilidade

Durante todo o processo de análise e extração, manter registros persistentes das atividades realizadas.

Não limitar os relatórios às respostas apresentadas na conversa com o usuário.

Para cada projeto analisado, registrar:

- Etapas executadas;
- Comandos executados;
- Ferramentas e versões utilizadas;
- Arquivos criados;
- Arquivos modificados;
- Motivos das alterações;
- Scripts reutilizados;
- Adaptações implementadas;
- Testes realizados;
- Resultados dos testes;
- Erros encontrados;
- Tentativas de correção;
- Decisões metodológicas;
- Evidências coletadas;
- Limitações identificadas;
- Etapas pendentes.

Atualizar os relatórios progressivamente, após cada etapa relevante, para preservar o histórico mesmo que a execução seja interrompida.

Os relatórios devem permitir que outro pesquisador compreenda e reproduza o processo de extração.

## Tratamento de erros

Quando ocorrer um erro durante a execução:

1. Registrar o comando e o erro encontrado.
2. Investigar a causa do problema.
3. Consultar os scripts, documentações e configurações existentes.
4. Verificar se existe uma solução compatível com a metodologia.
5. Implementar a correção, quando possível e dentro do escopo autorizado.
6. Executar novamente o procedimento afetado.
7. Validar o resultado obtido após a correção.
8. Registrar a causa, a solução e o resultado final.

Priorizar a resolução autônoma de problemas técnicos.

Não interromper toda a extração por causa de uma falha isolada quando outras métricas puderem ser coletadas independentemente.

Não alterar fórmulas, definições, critérios científicos ou o código-fonte do projeto analisado para contornar erros.

Solicitar aprovação quando uma solução exigir mudanças metodológicas, alterações globais no ambiente ou ações destrutivas.

Quando não for possível solucionar um problema, documentar as tentativas realizadas, as evidências disponíveis e os motivos que impediram sua resolução.

## Registro de aplicabilidade das métricas

Avaliar individualmente todas as métricas presentes no catálogo oficial.

Para cada métrica, registrar sua situação utilizando uma das seguintes classificações:

- Extraída e validada;
- Extraída, aguardando validação;
- Extraída parcialmente;
- Não aplicável;
- Inconclusiva;
- Falha de extração;
- Pendente.

Para métricas baseadas em heurísticas, registrar adicionalmente a natureza experimental dos resultados e a necessidade de revisão qualitativa.

Quando uma métrica não puder ser extraída ou validada, registrar:

- Nome da métrica;
- Categoria;
- Versão ou intervalo afetado;
- Microsserviço afetado, quando aplicável;
- Ferramenta utilizada;
- Procedimento tentado;
- Motivo da impossibilidade;
- Erros encontrados;
- Evidências disponíveis;
- Possíveis alternativas;
- Necessidade de revisão manual.

Não confundir uma métrica não aplicável com falha técnica de extração.

Não preencher valores indisponíveis com zero.

Não omitir métricas do relatório final por não terem sido coletadas.

## Preservação dos relatórios

Armazenar os relatórios permanentes em:

`documentacao/NOME_PROJETO/`

Armazenar os logs e arquivos temporários de execução em:

`execucoes/NOME_PROJETO/`

Armazenar os resultados finais das métricas em:

`resultados/NOME_PROJETO/`

Preservar as evidências essenciais para auditoria junto aos resultados ou à documentação permanente, mesmo quando os logs completos permanecerem em diretórios locais ignorados pelo Git.


## Organização dos arquivos públicos e locais

Durante a análise e extração das métricas, todos os
processos devem continuar sendo registrados, incluindo
erros, investigações, correções e resultados dos testes.

Entretanto, nem todos os registros operacionais devem
ser publicados no repositório GitHub.

### Arquivos permanentes

Armazenar em documentacao/NOME_PROJETO:

- Metodologia utilizada;
- Relatório final da extração;
- Relatório de validação;
- Auditoria final;
- Limitações técnicas e científicas;
- Decisões metodológicas;
- Comandos de reprodução;
- Evidências essenciais para validação;
- Compatibilidade com os demais projetos.

### Arquivos locais

Armazenar em execucoes/NOME_PROJETO:

- Relatórios detalhados de erros;
- Histórico cronológico das atividades;
- Logs de execução;
- Tentativas de correção;
- Resultados intermediários;
- Relatórios preliminares dos pilotos;
- Backups;
- Arquivos temporários;
- Evidências redundantes.

Esses arquivos devem permanecer disponíveis para
consulta local, mas não devem ser publicados no GitHub.

As informações metodologicamente relevantes encontradas
nos relatórios intermediários devem ser incorporadas
à documentação permanente.

### Arquivo histórico e fonte principal

Após incorporar as decisões metodológicas à documentação permanente, mover os originais operacionais para `execucoes/NOME_PROJETO/arquivo_historico/`. Manter a pasta ignorada pelo Git. Usar `execucoes/organizacao_repositorio/` para inventário, mapa de movimentos e verificações locais.

Preferir a cópia definitiva em resultados quando conteúdo, versão, finalidade, escopo e modelo forem equivalentes. Não deduzir redundância apenas por hash. Preservar pareceres, assinaturas e evidências únicas. Registrar o estado anterior, verificar as referências e testar a reprodução sem acesso ao arquivo histórico. Não alterar medidas nem sobrescrever registros originais durante a organização.

### Verificação antes da publicação

Antes de finalizar a análise de um projeto:

1. Identificar arquivos temporários e redundantes.
2. Verificar dependências entre arquivos e extratores.
3. Arquivar localmente os arquivos desnecessários.
4. Preservar as evidências necessárias à reprodução.
5. Atualizar a documentação e os caminhos utilizados.
6. Executar novamente os testes de integridade.
7. Confirmar que os resultados não foram alterados.
8. Apresentar um relatório de organização final.
9. Aguardar autorização antes de realizar commit ou push.
