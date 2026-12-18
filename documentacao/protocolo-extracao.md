# Protocolo de extração de métricas



## Etapa 1 - Estudo da extração de referência



Antes de iniciar qualquer extração:



1. Ler o arquivo `AGENTS.md`.

2. Ler a metodologia geral.

3. Consultar o dicionário oficial de métricas.

4. Analisar os scripts do TeaStore.

5. Analisar as documentações específicas das ferramentas.

6. Verificar a estrutura dos resultados consolidados.

7. Identificar as dependências e ferramentas necessárias.



Não desenvolver um novo método de cálculo quando já existir um procedimento equivalente validado.



## Etapa 2 - Análise do novo projeto



Identificar:



- URL do repositório;

- Branch de referência;

- Linguagens utilizadas;

- Frameworks;

- Sistema de compilação;

- Estrutura dos diretórios;

- Microsserviços;

- Bibliotecas compartilhadas;

- Componentes de infraestrutura;

- Mecanismos de comunicação;

- Bancos de dados;

- Tags e versões disponíveis;

- Particularidades arquiteturais.



Registrar as evidências utilizadas para identificar cada serviço.



Verificar se a estrutura do projeto mudou ao longo das versões.



## Etapa 3 - Planejamento da extração



Produzir um relatório de planejamento informando:



- Versões propostas para análise;

- Microsserviços identificados;

- Escopo de código-fonte;

- Métricas aplicáveis;

- Ferramentas necessárias;

- Métricas com possíveis limitações;

- Adaptações necessárias nos scripts;

- Estratégia de identificação das dependências;

- Resultados esperados em termos de arquivos, não de valores;

- Procedimentos de validação.



Aguardar aprovação antes de implementar alterações metodológicas ou iniciar a extração completa.



## Etapa 4 - Preparação do ambiente



Verificar a disponibilidade e a versão das ferramentas necessárias.



Priorizar as versões já utilizadas no TeaStore.



Criar ambientes isolados quando necessário.



Registrar:



- Versão do Python;

- Versão do Java;

- Versão do Git;

- Versão do cloc;

- Versão do CK;

- Versão das bibliotecas Python;

- Outras ferramentas utilizadas.



Não modificar ambientes existentes sem necessidade.



Não instalar ferramentas ou alterar configurações globais sem autorização.



## Etapa 5 - Preparação dos scripts



Reutilizar os scripts do TeaStore sempre que possível.



Desenvolver adaptações específicas para o novo projeto quando necessário.



Priorizar parametrização e reaproveitamento da lógica de cálculo.



Os novos scripts devem ser organizados em:



`ferramentas/NOME_DO_PROJETO/`



Separar por categoria:



- centrality;

- granularidade;

- evolucao;

- ck;

- arquitetura;

- consolidacao.



Não modificar os scripts originais do TeaStore sem autorização.



Criar testes controlados para validar os procedimentos adaptados.



## Etapa 6 - Extração piloto



Executar inicialmente a extração em uma versão representativa do novo projeto.



Para métricas de evolução que dependem de intervalos, utilizar também uma versão anterior.



Salvar os resultados em:



`execucoes/NOME_DO_PROJETO/`



Verificar:



- Identificação correta dos serviços;

- Quantidade de arquivos analisados;

- Escopo do código-fonte;

- Correspondência entre versão e commit;

- Correção das fórmulas;

- Consistência dos resultados;

- Ausência de registros duplicados;

- Preservação das evidências;

- Tratamento de métricas não aplicáveis.



Comparar os resultados automatizados com verificações independentes por amostragem.



Apresentar os resultados do piloto e aguardar aprovação antes da extração completa.



## Etapa 7 - Extração completa



Após a aprovação do piloto:



1. Executar a extração em todas as versões selecionadas.

2. Registrar o hash de cada versão.

3. Gerar resultados individuais por métrica.

4. Preservar os logs de execução.

5. Registrar falhas e limitações.

6. Executar as validações automatizadas.

7. Identificar resultados que necessitam de revisão manual.



Não ignorar falhas silenciosamente.



Não inventar valores para completar arquivos CSV.



## Etapa 8 - Organização dos resultados



Salvar os resultados finais em:



`resultados/NOME_DO_PROJETO/`



Organizar os resultados nas mesmas categorias utilizadas no TeaStore.



Preservar os arquivos originais produzidos pelas ferramentas quando necessários para auditoria.



Gerar arquivos de metadados contendo as informações da extração.



Documentar as particularidades em:



`documentacao/NOME_DO_PROJETO-metodologia.md`



## Etapa 9 - Consolidação



Utilizar o script de consolidação do TeaStore como referência.



Consolidar os resultados conforme os níveis de análise disponíveis:



- Projeto e versão;

- Microsserviço e versão;

- Intervalo entre versões;

- Microsserviço e intervalo;

- Par de microsserviços;

- Commit;

- Classe;

- Modelo arquitetural.



Manter a compatibilidade dos nomes das colunas e dos tipos de dados.



Salvar os arquivos consolidados em:



`resultados/NOME_DO_PROJETO/consolidado/`



Incluir dicionário de colunas, informações de validação e metadados.



Não replicar artificialmente registros de métricas que não pertencem a determinado nível de análise.



## Etapa 10 - Validação final



Verificar:



- Correspondência entre versões e commits;

- Consistência entre categorias de métricas;

- Quantidade esperada de registros;

- Ausência de duplicidades;

- Integridade dos arquivos CSV e JSON;

- Consistência entre registros individuais e agregados;

- Valores ausentes devidamente identificados;

- Aplicabilidade e limitações;

- Conformidade com a metodologia.



A quantidade esperada de registros deverá ser calculada conforme a estrutura real do novo projeto.



Não utilizar como quantidade esperada os valores específicos do TeaStore.



## Etapa 11 - Relatório final



Apresentar:



- Projeto analisado;

- Versões analisadas;

- Microsserviços identificados;

- Métricas extraídas;

- Métricas parcialmente extraídas;

- Métricas não aplicáveis;

- Problemas encontrados;

- Adaptações realizadas;

- Validações executadas;

- Arquivos produzidos;

- Comandos necessários para reproduzir a extração;

- Questões que exigem revisão manual.



Não realizar commits ou push para o GitHub sem autorização.




## Preservação após a validação

Publicar o método, limitações, decisões, resultados, validações, referências de terceiros e comandos necessários para reprodução. Guardar dados por versão, escopo e modelo na categoria definitiva do projeto. Manter pareceres manuais por hash, assinaturas de referência e evidências exclusivas. Distinguir validade do procedimento e disponibilidade matemática dos valores.

Guardar os registros operacionais, logs e versões preliminares em `execucoes/NOME_PROJETO/`. Mover etapas encerradas para `arquivo_historico/` nessa pasta após consolidar as decisões nos documentos científicos. Manter ambas fora do Git. Antes de arquivar uma cópia, confirmar igualdade de SHA-256 e equivalência semântica. Atualizar caminhos e validar em árvore sem arquivos locais. Registrar inventário anterior e posterior, destinos, testes e correspondência de medidas em `execucoes/organizacao_repositorio/`. Pedir revisão antes de publicar.
