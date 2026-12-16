# Consolidação das métricas do TeaStore

Copie `consolidar_metricas_teastore.py` e `dicionario_metricas.csv` para
`ferramentas/TeaStore/consolidacao/` no repositório de pesquisa.

Execute na raiz do repositório (PowerShell):

```powershell
$python = ".\.venv-arquitetura\Scripts\python.exe"
$script = ".\ferramentas\TeaStore\consolidacao\consolidar_metricas_teastore.py"
& $python -m py_compile $script
& $python $script --saida .\execucoes\TeaStore\piloto_consolidacao
```

Depois da validação, execute `& $python $script` para escrever em
`resultados/TeaStore/consolidado/`. O programa recusa sobrescrever
arquivos existentes; para repetir, escolha outra pasta com `--saida`.
Não requer bibliotecas externas nem nova extração do TeaStore.

## Convenções

- CSV: UTF-8 com BOM, ponto e vírgula, números com ponto decimal.
- Chaves: projeto, versão, commit, serviço; intervalos incluem a versão e o commit anteriores.
- O commit de `metricas_por_commit.csv` é o commit histórico, não o commit da release.
- CK: valores originais por tipo Java; agregados por classe convencional preservados.
- Centralidade: os modelos completo e funcional histórico ficam em colunas distintas.
- Arquitetura: modelo arquitetural nas tabelas principais; quatro modelos em tabelas adicionais.
- God/Nano: candidatos quantitativos, com modelo sem Registry preservado à parte.
- Code Age global: média ponderada por linhas físicas analisadas.
- CCP não validada e sem valor consolidado; OPN provisório; Eigenvector vazia.
- Zero não substitui ausência de dados. Resultados de independência de dados
  indicam ocorrências não identificadas no escopo estático.
- Dicionário de métricas: 42 entradas da planilha entregue; preserva o texto de
  situação original e explicita a interpretação da consolidação.
- Dicionário de colunas e hashes SHA-256 registram a origem dos dados.
- Os resultados de validação indicam consistência interna, não validade universal
  das métricas nem ausência absoluta de smells.

## Validação do pacote

Sintaxe verificada. Pipeline exercitado com os arquivos históricos de
centralidade de uma cópia anterior e dados sintéticos para as demais categorias;
um teste com commit divergente foi rejeitado. Os cabeçalhos das principais
fontes foram conferidos no GitHub. A execução sobre a cópia integral atual
do repositório ainda precisa ser realizada pelo pesquisador.
