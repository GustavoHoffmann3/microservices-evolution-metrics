# TeaStore — Métricas CK

## Objetivo

Analisar a evolução das características internas das classes Java dos microsserviços do TeaStore utilizando as métricas propostas por Chidamber e Kemerer.

## Projeto analisado

- Repositório: https://github.com/DescartesResearch/TeaStore
- Primeira versão: v1.0.0
- Último commit: `34b37f7e7be433ce72d5f9455e66922a13116749`
- Quantidade de versões: 20
- Quantidade de microsserviços: 6

Os commits utilizados são os mesmos das análises de centralidade, granularidade e evolução.

## Ferramentas utilizadas

- CK 0.7.0
- Repositório: https://github.com/mauricioaniche/ck
- Commit do CK: `54c21707a7a27a9511dba9a97d19c3554a5a44ac`
- Java 21.0.9
- Maven 3.10.0
- Python 3.10.11

SHA-256 do JAR utilizado:

`5f23150aab146f6a4ae9f67f7c7afecb4816c2943c3571cc1a0e7b37663bddd2`

## Configuração do ambiente

Durante a instalação do CK, foram identificados problemas de compatibilidade entre as dependências do Eclipse e o Java 21.

As versões das dependências foram fixadas no POM da ferramenta, utilizando bibliotecas compatíveis da geração Eclipse 2021-06. O JaCoCo foi desativado durante a execução dos testes devido à incompatibilidade da versão original com o Java 21.

Não foram realizadas alterações nos algoritmos de cálculo das métricas.

As configurações e alterações do ambiente estão armazenadas em:

- `ambientes/ck/compatibilidade-ck.patch`
- `ambientes/ck/dependencias-ck.txt`
- `ambientes/ck/ambiente-ck.txt`

## Escopo

São considerados os arquivos Java de produção localizados em `src/main/java` dos módulos services, interfaces e utilities.

Os seis microsserviços analisados são Auth, Image, Persistence, Recommender, Registry e WebUI.

Os módulos compartilhados são incluídos como contexto para a análise estática, mas não fazem parte das agregações principais dos microsserviços.

Arquivos de teste e dependências externas em JARs não são incluídos na análise.

## Métricas extraídas

| Métrica | Descrição |
|---|---|
| WMC | Complexidade dos métodos da classe. |
| DIT | Profundidade na hierarquia de herança. |
| NOC | Quantidade de subclasses diretas. |
| CBO | Acoplamento entre classes. |
| RFC | Invocações distintas de métodos identificadas pela ferramenta. |
| LCOM | Falta de coesão entre os métodos da classe. |

O LCOM normalizado (LCOM*) também foi preservado como informação complementar, sem substituir ou integrar as agregações da métrica LCOM original.

## Procedimento de extração

O script `ferramentas/TeaStore/ck/extrair_ck_teastore.py` realiza as seguintes operações:

1. Recupera os hashes das versões analisadas anteriormente.
2. Extrai os arquivos Java de produção de cada commit.
3. Executa o CK sobre o conjunto de arquivos selecionados.
4. Verifica a cobertura dos arquivos e os valores das métricas.
5. Compara as quantidades de arquivos e tipos Java com os resultados do CLOC e do JavaParser.
6. Identifica os microsserviços a partir dos caminhos dos arquivos.
7. Calcula as métricas agregadas.
8. Salva os resultados individuais, agregados e os metadados.

A execução não exige a compilação ou inicialização dos microsserviços do TeaStore.

## Agregação

Os resultados brutos preservam todos os tipos Java identificados pelo CK, incluindo classes, interfaces, enums e classes anônimas.

As agregações principais consideram apenas registros do tipo `class` pertencentes aos seis microsserviços.

Para cada métrica são calculados soma, média, mediana, mínimo, máximo e desvio padrão populacional.

As agregações do sistema são calculadas diretamente sobre as classes dos seis serviços, atribuindo o mesmo peso a cada classe.

## Validação

Foram executados 41 testes automatizados da própria ferramenta CK, relacionados às seis métricas selecionadas, sem falhas ou erros.

Também foi realizado um teste controlado com duas classes Java relacionadas por herança.

No piloto manual realizado no HEAD do TeaStore, foram obtidos:

- 160 arquivos Java.
- 178 registros de tipos Java.
- 911 registros de métodos.
- 122 registros de tipos Java pertencentes aos microsserviços.
- 100 classes convencionais pertencentes aos microsserviços.
- Nenhum arquivo sem representação.
- Nenhum valor inválido nas seis métricas.

A comparação entre o piloto manual e o automatizado apresentou 178 registros equivalentes e nenhuma divergência nos valores das seis métricas.

Na execução completa, os 120 registros de validação por serviço e versão não apresentaram divergências.

## Resultados

A execução nas 20 versões gerou:

- 2.431 registros individuais de tipos Java dos microsserviços.
- 1.999 registros de classes utilizados nas agregações.
- 120 registros agregados por microsserviço.
- 20 registros agregados por versão.
- 120 registros de contagem de tipos por serviço.
- 120 registros de validação.
- 3.515 registros brutos de tipos Java, incluindo módulos compartilhados.
- 18.047 registros brutos de métodos.

### Comparação entre a primeira versão e o HEAD

| Métrica | v1.0.0 | HEAD |
|---|---:|---:|
| Number of Classes | 99 | 100 |
| WMC médio | 9,7677 | 9,8400 |
| DIT médio | 1,7475 | 1,7400 |
| NOC médio | 0,1919 | 0,1900 |
| CBO médio | 6,4949 | 6,5700 |
| RFC médio | 13,4040 | 13,6200 |
| LCOM médio | 17,2525 | 17,0800 |

As métricas apresentaram pequenas variações acumuladas entre a primeira e a última versão.

## Arquivos gerados

Os resultados estão armazenados em `resultados/TeaStore/ck/`.

- `ck_por_classe.csv`: resultados individuais dos tipos Java dos microsserviços.
- `ck_por_servico.csv`: resultados agregados por serviço e versão.
- `ck_por_versao.csv`: resultados agregados do sistema.
- `ck_tipos_por_servico.csv`: contagem dos tipos Java.
- `validacao_ck.csv`: comparação com os resultados de granularidade.
- `metadados_ck.json`: configurações e informações da extração.
- `evolucao_teastore/`: resultados detalhados por versão.

## Reprodução

Executar o extrator na raiz do repositório da pesquisa, utilizando o Java 21 e o ambiente Python existente:

`python ferramentas/TeaStore/ck/extrair_ck_teastore.py --saida resultados/TeaStore/ck`

O JAR do CK deve estar disponível no caminho esperado pelo extrator. A versão utilizada e seu hash devem corresponder ao ambiente documentado.

## Limitações

- As métricas são calculadas por análise estática do código Java.
- A resolução de tipos externos pode ser incompleta devido à ausência das dependências externas do TeaStore.
- CBO representa acoplamento entre classes, não diretamente entre microsserviços.
- A implementação do RFC possui limitações na identificação de invocações de métodos.
- O LCOM original pode ser influenciado pela quantidade de métodos das classes.
- As agregações podem ocultar mudanças individuais das classes.
- A correspondência entre as contagens do CLOC, JavaParser e CK fornece evidências de consistência do escopo, mas não constitui validação independente de todos os valores das métricas.
- A comparação entre o piloto manual e o automatizado verifica a reprodutibilidade da execução, não a correção teórica completa dos algoritmos.

## Referências

Chidamber, S. R.; Kemerer, C. F. A Metrics Suite for Object Oriented Design. IEEE Transactions on Software Engineering, 1994. https://doi.org/10.1109/32.295895

CK — Java Code Metrics. https://github.com/mauricioaniche/ck