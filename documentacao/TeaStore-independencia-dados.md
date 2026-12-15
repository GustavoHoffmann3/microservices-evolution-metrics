\# TeaStore — Métricas de Independência de Dados



\## Objetivo



Analisar a evolução da independência de dados dos microsserviços do TeaStore, investigando o compartilhamento direto de bancos de dados, o compartilhamento de implementações de persistência e o acesso direto indevido aos dados de outros serviços.



\## Ferramentas utilizadas



\- Python 3.10.11.

\- Git 2.54.0.windows.1.

\- Expressões regulares.

\- Biblioteca nativa xml.etree.ElementTree.

\- Análise de código Java.

\- Análise de arquivos de configuração e dependências Maven.



Não foram necessárias novas bibliotecas externas.



\## Escopo



Foram analisadas 20 versões do TeaStore, desde a v1.0.0 até o commit 34b37f7e7be433ce72d5f9455e66922a13116749.



Os serviços considerados foram Auth, Image, Persistence, Recommender, Registry e WebUI.



A análise utiliza os mesmos commits registrados nas extrações anteriores.



\## Métricas



\### Shared Database



Quantidade de bancos ou esquemas de dados identificados como diretamente compartilhados por dois ou mais microsserviços.



O acesso intermediado pela API de um serviço não é considerado compartilhamento direto de banco.



\### Shared Persistence



Quantidade de componentes internos de persistência compartilhados entre microsserviços, como entidades ORM, repositórios e implementações de acesso direto aos dados.



O compartilhamento de DTOs, clientes REST e bibliotecas genéricas de persistência não constitui automaticamente uma ocorrência.



\### Cross-Service Data Access



Quantidade de pares direcionados de serviços nos quais um serviço acessa diretamente os dados pertencentes ao outro, contornando sua API.



\## Metodologia



A extração foi dividida em duas etapas.



\### Extração de evidências



O script extrair\_independencia\_dados\_teastore.py realiza a análise estática dos arquivos armazenados nos commits do TeaStore.



São pesquisadas evidências relacionadas a:



\- Referências às tecnologias JPA e JDBC.

\- Operações candidatas de acesso direto aos dados.

\- Entidades JPA.

\- Configurações persistence.xml.

\- Importações de implementações internas do Persistence.

\- Componentes suspeitos nos módulos compartilhados.

\- Pontos de chamada à API REST do Persistence.



Os comentários do código Java são removidos por uma heurística lexical que preserva a numeração das linhas.



As evidências são armazenadas em arquivos CSV, sem exportar credenciais de banco de dados.



\### Classificação



O script classificar\_independencia\_dados\_teastore.py utiliza as evidências extraídas e verifica as dependências Maven diretamente declaradas nos POMs dos seis microsserviços.



A classificação utiliza três estados:



\- Identificado: existem evidências suficientes da ocorrência.

\- Nao identificado: nenhuma ocorrência foi identificada no escopo analisado.

\- Inconclusivo: as evidências disponíveis exigem investigação complementar.



Foi adotada uma classificação conservadora, específica ao perfil arquitetural previamente investigado no TeaStore.



Alterações nesse perfil são encaminhadas para revisão, evitando atribuir automaticamente valores iguais a zero.



\## Arquitetura de persistência



O Persistence é o único serviço com evidências identificadas de acesso direto ao banco relacional nas 20 versões.



Auth, Image, Recommender e WebUI utilizam a API REST do Persistence para acessar dados.



O módulo compartilhado entities fornece modelos utilizados na comunicação entre os serviços. As entidades ORM estão implementadas no Persistence.



O módulo registryclient fornece mecanismos de descoberta e comunicação HTTP.



A centralização da persistência é registrada separadamente e não é considerada automaticamente uma ocorrência de Shared Database, Shared Persistence ou Cross-Service Data Access.



\## Evolução das configurações



Entre as versões v1.0.0 e v1.3.0, foram identificados dois arquivos persistence.xml por versão, correspondentes aos ambientes principal e de desenvolvimento.



A partir da v1.3.1, passou a existir somente um arquivo persistence.xml.



Essa alteração está relacionada à configuração dinâmica do banco pelo EMFManager, incluindo a opção inMemoryDB.



As configurações alternativas de MySQL/MariaDB e HSQLDB não são contabilizadas como bancos simultaneamente utilizados.



\## Validação



Foram executados testes controlados para verificar os padrões utilizados na extração de evidências.



Os pilotos da extração foram realizados na v1.0.0 e no HEAD.



O classificador foi validado por nove testes controlados, abrangendo:



\- Bancos independentes.

\- Bancos compartilhados.

\- Repositórios compartilhados.

\- Acesso direto aos dados de outro serviço.

\- Acesso por REST e compartilhamento de DTOs.

\- Evidências inconclusivas.

\- Ausência de ocorrências.

\- Ocorrências positivas.

\- Eliminação de registros duplicados.



Os testes de classificação utilizam fatos estruturados e não representam uma validação completa da capacidade de detectar casos positivos diretamente no código-fonte.



O piloto de classificação no HEAD foi aprovado.



As 20 versões passaram pelas verificações de consistência e classificação, sem pendências.



\## Resultados



\### Extração de evidências



\- 20 versões analisadas.

\- 120 registros individuais de serviços.

\- 2.840 registros de evidências.

\- 580 registros de pontos de chamada REST.

\- 27 registros de configurações de persistência.

\- 120 arquivos POM analisados.

\- Nenhuma ocorrência encaminhada para revisão pelos padrões utilizados.



Em cada versão foram identificados:



\- Um serviço candidato a acesso relacional direto: Persistence.

\- Quatro consumidores da API Persistence.

\- Seis entidades JPA.

\- 17 arquivos Java com referências a JPA ou JDBC.

\- 29 pontos de chamada REST.



\### Classificação das métricas



| Métrica | Versões classificadas | Ocorrências identificadas |

|---|---:|---:|

| Shared Database | 20 | 0 |

| Shared Persistence | 20 | 0 |

| Cross-Service Data Access | 20 | 0 |



Todas as versões receberam o estado Nao identificado para as três métricas.



A persistência centralizada permaneceu presente durante todo o período analisado.



\## Arquivos gerados



Os resultados estão armazenados em resultados/TeaStore/arquitetura/.



\### Evidências



\- independencia\_dados\_por\_versao.csv

\- independencia\_dados\_por\_servico.csv

\- evidencias\_independencia\_dados.csv

\- configuracoes\_persistence.csv

\- acessos\_rest\_persistence.csv

\- revisao\_independencia\_dados.csv

\- validacao\_independencia\_dados.csv

\- metadados\_independencia\_dados.json



\### Classificação



\- classificacao\_independencia\_dados.csv

\- shared\_database.csv

\- shared\_persistence.csv

\- cross\_service\_data\_access.csv

\- dependencias\_maven\_dados.csv

\- pendencias\_classificacao\_dados.csv

\- validacao\_classificacao\_dados.csv

\- metadados\_classificacao\_dados.json



Os arquivos de ocorrências sem registros possuem somente os cabeçalhos.



\## Reprodução



Executar os testes do extrator:



`python ferramentas/TeaStore/arquitetura/extrair\_independencia\_dados\_teastore.py --testes`



Executar a extração:



`python ferramentas/TeaStore/arquitetura/extrair\_independencia\_dados\_teastore.py --saida resultados/TeaStore/arquitetura`



Executar os testes do classificador:



`python ferramentas/TeaStore/arquitetura/classificar\_independencia\_dados\_teastore.py --testes`



Executar a classificação:



`python ferramentas/TeaStore/arquitetura/classificar\_independencia\_dados\_teastore.py --entrada resultados/TeaStore/arquitetura --saida resultados/TeaStore/arquitetura`



O repositório TeaStore e os metadados das extrações anteriores devem estar disponíveis.



\## Limitações



\- A análise estática baseada em expressões regulares pode apresentar falsos positivos e falsos negativos.

\- Não foi realizada análise dinâmica das conexões com bancos.

\- Não foram resolvidas todas as dependências Maven herdadas e transitivas.

\- A propriedade dos dados não é determinada automaticamente.

\- As configurações efetivamente utilizadas durante a implantação podem diferir das configurações presentes no código.

\- O classificador foi desenvolvido especificamente para o perfil revisado do TeaStore.

\- Os testes positivos de classificação não comprovam a cobertura de detecção de todos os casos positivos no código-fonte.

\- A ausência de ocorrências identificadas não comprova a ausência absoluta de problemas arquiteturais.



\## Conclusão



As três métricas permaneceram com valor zero durante as 20 versões analisadas, considerando o escopo e os critérios utilizados.



Apesar disso, foi identificada uma arquitetura de persistência centralizada, na qual quatro microsserviços dependem da API do Persistence para acessar dados relacionais.



Essa característica deverá ser considerada em análises complementares de autonomia e independência arquitetural.

