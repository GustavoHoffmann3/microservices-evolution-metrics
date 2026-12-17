\# Metodologia geral de extração de métricas



\## 1. Objetivo



Este repositório tem como objetivo analisar a evolução de sistemas baseados em microsserviços por meio da extração de métricas de código-fonte, estrutura, granularidade, histórico de desenvolvimento e arquitetura de software.



O TeaStore representa o projeto piloto utilizado para desenvolver, testar e validar os procedimentos de extração.



Os demais projetos devem ser analisados utilizando critérios equivalentes, de modo a permitir comparações entre sistemas e versões.



\## 2. Referências metodológicas



Devem ser utilizados como referência:



\- O catálogo oficial localizado em `catalogo/dicionario\_metricas.csv`;

\- Os scripts existentes em `ferramentas/TeaStore/`;

\- As documentações metodológicas do TeaStore;

\- Os resultados existentes em `resultados/TeaStore/`;

\- Os arquivos de dependências e ambientes em `ambientes/`;

\- Os arquivos consolidados do TeaStore.



As definições, fórmulas e unidades já estabelecidas devem ser preservadas.



Adaptações necessárias para outros projetos devem ser justificadas e documentadas.



\## 3. Identificação dos microsserviços



Antes da extração, identificar os microsserviços existentes no projeto.



Utilizar evidências como:



\- Estrutura de diretórios;

\- Documentação oficial;

\- Arquivos Docker Compose;

\- Dockerfiles;

\- Arquivos Kubernetes;

\- Arquivos Maven ou Gradle;

\- Configurações de comunicação;

\- Código-fonte dos serviços.



Distinguir microsserviços de:



\- Bibliotecas compartilhadas;

\- Bancos de dados;

\- Ferramentas de monitoramento;

\- Dependências externas;

\- Módulos de testes;

\- Componentes auxiliares.



Serviços de infraestrutura devem ser identificados explicitamente e considerados conforme os modelos de análise aplicáveis.



A identificação deve considerar possíveis alterações na composição dos microsserviços ao longo das versões.



\## 4. Seleção das versões



Utilizar versões identificáveis e reproduzíveis do repositório analisado.



Priorizar tags de lançamento e versões oficiais.



Para cada versão, registrar:



\- Identificador da versão;

\- Hash completo do commit;

\- Data correspondente;

\- Ordem cronológica;

\- Serviços existentes.



Quando HEAD for utilizado, registrar o hash exato do commit analisado.



Não assumir que todos os projetos possuem a mesma quantidade de versões do TeaStore.



A seleção das versões deverá ser aprovada antes da execução completa.



\## 5. Escopo do código-fonte



Priorizar código-fonte de produção pertencente aos microsserviços.



Excluir, conforme o escopo definido para cada métrica:



\- Código de testes;

\- Arquivos gerados automaticamente;

\- Dependências de terceiros;

\- Diretórios de compilação;

\- Bibliotecas externas;

\- Arquivos que não pertencem ao escopo da métrica.



Bibliotecas compartilhadas podem ser consideradas como contexto de análise quando necessário, sem atribuir automaticamente seu código a todos os serviços.



As regras devem ser compatíveis com aquelas utilizadas no TeaStore.



\## 6. Métricas de granularidade



Utilizar os procedimentos existentes para calcular as métricas de granularidade.



Preservar os critérios utilizados para:



\- Lines of Code (LOC);

\- Number of Classes;

\- Number of Microservices;

\- Weighted Service Interface Count (WSIC);

\- Number of Entities;

\- Operations per Nanoscopic service ou outras definições de OPN conforme o catálogo oficial;

\- Non-Extreme Distribution (NED).



A contagem de LOC deve utilizar código efetivo, excluindo comentários e linhas em branco, conforme o procedimento com cloc.



A identificação de classes deve distinguir classes, interfaces, enums e outros tipos.



O WSIC deve preservar o escopo das operações REST utilizado no TeaStore, incluindo operações herdadas quando aplicável.



Métricas parcialmente validadas devem permanecer identificadas como tal.



\## 7. Métricas CK



Para projetos Java, priorizar a mesma ferramenta CK e configuração utilizadas no TeaStore.



Preservar:



\- A versão da ferramenta;

\- Os parâmetros de execução;

\- O escopo do código analisado;

\- Os critérios de seleção das classes;

\- As fórmulas de agregação.



Manter os resultados individuais das classes e os resultados agregados por microsserviço e versão.



Os valores agregados devem ser calculados a partir dos registros individuais correspondentes.



Para projetos em outras linguagens, verificar a disponibilidade de ferramentas metricamente equivalentes.



Não substituir uma métrica por outra de significado diferente sem aprovação metodológica.



\## 8. Dependências e centralidade



Representar as dependências entre microsserviços utilizando grafos direcionados.



A direção da aresta deve representar o serviço consumidor apontando para o serviço do qual depende.



Identificar separadamente dependências:



\- Funcionais;

\- De inicialização;

\- De infraestrutura.



Preservar os modelos de dependências documentados no TeaStore, quando aplicáveis.



Utilizar NetworkX para as métricas de centralidade, mantendo as fórmulas, normalizações e orientações utilizadas nos scripts de referência.



Não incluir dependências fictícias para facilitar cálculos.



Preservar as evidências de origem das dependências identificadas.



Quando uma métrica não puder ser calculada adequadamente para determinado grafo, registrar a não aplicabilidade ou limitação encontrada.



\## 9. Métricas de histórico e evolução



Utilizar o histórico Git do projeto, conforme os procedimentos existentes.



Considerar métricas relacionadas a:



\- Quantidade de commits;

\- Quantidade de contribuidores;

\- Code churn;

\- Frequência de mudanças;

\- Change coupling;

\- Code age;

\- Change set size;

\- Cross-service changes;

\- Crescimento do código-fonte.



Preservar as regras utilizadas para identificação de arquivos, commits e intervalos entre versões.



Registrar explicitamente os critérios de tratamento de merges e renomeações quando pertinentes.



Não somar indiscriminadamente commits ou contribuidores de diferentes microsserviços, pois pode haver duplicidades.



Métricas dependentes de uma versão anterior não devem receber zero na primeira versão quando não houver intervalo válido.



\## 10. Métricas de arquitetura



Utilizar os procedimentos e fórmulas existentes para calcular as métricas de arquitetura presentes no catálogo.



Preservar os critérios de análise de:



\- Cyclic Dependency;

\- Hub-Like Dependency;

\- Unstable Dependency;

\- Propagation Cost;

\- Demais indicadores arquiteturais definidos no catálogo.



Considerar casos especiais, como grafos desconectados, serviços isolados e ausência de dependências.



Não confundir ausência de dependências com falha na identificação das dependências.



\## 11. Identificação de problemas arquiteturais



Para God Service e Nano Service, utilizar a heurística experimental desenvolvida no TeaStore.



Preservar:



\- Métricas utilizadas;

\- Quartis inclusivos;

\- Limiares relativos;

\- Critérios de classificação;

\- Modelos de análise de sensibilidade;

\- Indicadores complementares.



Os resultados devem ser registrados como candidatos, não como problemas arquiteturais automaticamente confirmados.



Realizar análise qualitativa quando necessário.



Para problemas relacionados ao compartilhamento de dados, analisar evidências reais do código-fonte e das configurações.



Distinguir acesso direto a bancos de dados de operações realizadas por APIs de outros microsserviços.



Não assumir que a ausência de evidências suficientes representa ausência confirmada do problema.



\## 12. Tratamento de limitações



Distinguir:



\- Métrica extraída e validada;

\- Métrica extraída parcialmente;

\- Métrica não aplicável;

\- Métrica inconclusiva;

\- Falha de extração;

\- Candidato identificado por heurística.



Valores ausentes não devem ser substituídos automaticamente por zero.



Toda decisão metodológica que alterar o procedimento utilizado no TeaStore deve ser documentada e submetida à aprovação.



\## 13. Reprodutibilidade



Registrar para cada extração:



\- Projeto analisado;

\- Versões e commits;

\- Ferramentas utilizadas;

\- Versões das ferramentas;

\- Parâmetros de execução;

\- Escopo da análise;

\- Data da execução;

\- Limitações;

\- Evidências;

\- Resultados das validações.



Manter os scripts necessários para reproduzir os resultados.



\## 14. Padronização dos resultados



Utilizar os arquivos consolidados do TeaStore como referência para a estrutura dos resultados.



Preservar os nomes e significados das colunas, as unidades de medida e os níveis de análise.



Utilizar arquivos CSV com:



\- Codificação UTF-8 com BOM;

\- Separador ponto e vírgula;

\- Ponto como separador decimal;

\- Campos vazios para valores indisponíveis;

\- Identificação consistente do projeto, versão e serviço, conforme o nível de análise.



Registrar metadados em JSON.



Resultados específicos de ferramentas devem ser preservados quando necessários para auditoria.



\## 15. Integridade científica



Não fabricar, estimar arbitrariamente ou ajustar valores para obter resultados esperados.



Não modificar os resultados originais do TeaStore.



Não alterar o código-fonte dos projetos analisados para facilitar a extração.



Não alterar definições científicas, fórmulas ou limiares sem aprovação.



Toda métrica deve ser produzida por um procedimento verificável e reproduzível.

