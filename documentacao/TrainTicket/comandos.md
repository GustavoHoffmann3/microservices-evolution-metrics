# Reprodução do TrainTicket

A coleta depende do original FudanSELab, dos módulos metodológicos do TeaStore e das evidências publicadas. Para verificar os resultados existentes basta preparar os ambientes e executar os controles dirigidos. A coleta integral gera nova montagem local. Nenhum arquivo do histórico operacional é uma entrada obrigatória.

## Reprodução após auditoria

Executar na raiz em PowerShell. Para uma estação nova usar Python 3.15.2 no ambiente principal e 3.10.11 no de grafos. Os dois requirements preservam as versões instaladas. Os comandos de instalação abaixo são para uma estação de reprodução, não foram repetidos na auditoria.

```powershell
py -3.15 -m venv .venv-tt
py -3.10 -m venv .venv-tt-graph
$py = '.venv-tt/Scripts/python.exe'
$g = '.venv-tt-graph/Scripts/python.exe'
$env:TT_GRAPH_PYTHON = (Resolve-Path $g).Path
& $py -m pip install -r ambientes/TrainTicket/requirements.txt
& $g -m pip install -r ambientes/TrainTicket/requirements-grafos.txt
& $py -m pip check
& $g -m pip check
git clone https://github.com/FudanSELab/train-ticket.git ../train-ticket-original
$env:TT_REPO = (Resolve-Path ../train-ticket-original).Path
$env:TT_JAVA_BIN = Join-Path $env:JAVA_HOME 'bin'
mvn dependency:get "-Dartifact=com.github.javaparser:javaparser-core:3.26.3"
$env:TT_JAVAPARSER = (Resolve-Path "$HOME/.m2/repository/com/github/javaparser/javaparser-core/3.26.3/javaparser-core-3.26.3.jar").Path
git clone https://github.com/mauricioaniche/ck.git ../ck
git -C ../ck checkout --detach 54c21707a7a27a9511dba9a97d19c3554a5a44ac
$patch = (Resolve-Path ambientes/ck/compatibilidade-ck.patch).Path
git -C ../ck apply --check $patch
git -C ../ck apply $patch
mvn -f ../ck/pom.xml clean package "-Djacoco.skip=true" "-DskipTests"
$env:TT_CK = (Resolve-Path ../ck/target/ck-0.7.0-jar-with-dependencies.jar).Path
Get-FileHash $env:TT_CK,$env:TT_JAVAPARSER
```

Só clonar e aplicar o patch em diretórios novos. Usar JDK 21.0.9, Maven 3.10.0, Git 2.54.0.windows.1 e cloc 2.12 no PATH. Conferir [ambiente CK](../../ambientes/ck/ambiente-ck.txt), patch e dependências. SHA-256 exigido do CK 5F23150AAB146F6A4AE9F67F7C7AFECB4816C2943C3571CC1A0E7B37663BDDD2. SHA-256 observado de JavaParser A24C4FA7799FFE0C7A9AF11D4EECD757098ED4498F86067BF28B46B2BFEA1833. Uma reconstrução Maven pode mudar metadados do JAR e o hash. Não desativar a verificação do CK. Nesse caso obter o artefato auditado ou verificar a reconstrução antes de homologar outro hash. A instalação a partir do zero não foi ensaiada. Scripts Windows usam Scripts/python.exe. Em Unix indicar bin/python via TT_GRAPH_PYTHON e ajustar os comandos de shell. Não há certificação multiplataforma.

Para repetir a coleta, usar a sequência da seção Extração integral com $g apontando para o novo ambiente. Preservar os módulos de referência em ferramentas/TeaStore. O código trabalha com árvores Git e o HEAD da pesquisa é resolvido pelo SHA original, mesmo se a branch local avançar. Não é preciso implantar o sistema. Em clone da pesquisa já contendo resultados, a montagem fica em execucoes/TrainTicket/extracao_completa/entrega. Não chamar --publicar sobre a cópia existente. Para conferir a entrega publicada sem refazer a coleta, executar os comandos abaixo. A amostragem usa cloc e os dois JARs e regrava somente evidências da auditoria.

```powershell
$tt = 'ferramentas/TrainTicket'
& $py -B "$tt/auditoria_final.py"
& $py -B "$tt/amostra_auditoria.py"
& $py -B "$tt/comparabilidade.py"
& $py -B "$tt/reconciliar.py" --publicados
git status --short
git check-attr text -- resultados/TrainTicket/consolidado/versoes.csv
```

Na migração do pacote anterior foram usados, nesta ordem, auditoria_final.py, amostra_auditoria.py, encerrar.py e comparabilidade.py. encerrar.py é uma atualização dirigida de pareceres da série congelada. Não é necessário executá-lo para leitura ou verificação. Lê a linha de base em documentacao/TrainTicket/auditoria/anterior e atualiza seis arquivos e o manifesto. A configuração e os scripts originais têm hashes históricos em metadados_consolidacao.json. As versões após a auditoria estão em configuracao_atual e scripts_auditoria. A reconciliação sem temporários usa assinaturas SHA-256 de listas ordenadas de registros JSON, com chaves ordenadas e campos vazios omitidos, e cópias de cobertura dos pilotos. A assinatura estrita rejeita divergência, inclusive de formatação de números. Se necessário, reproduzir o piloto e comparar os registros completos.



## Extração integral · PowerShell na raiz da pesquisa

Usar clone original ao lado da pesquisa e a estrutura de ferramentas dos pilotos. As dependências estão em ambientes/TrainTicket/requirements.txt e requirements-grafos.txt. Os caminhos de java.exe, javac.exe, JARs e ambiente de grafos são os de ferramentas/TrainTicket/base.py. O cloc deve estar no PATH. Em sessões restritas o executável Perl precisa de autorização para carregar DLLs. Não atualizar HEAD.

```powershell
$ErrorActionPreference = 'Stop'
$py = '.venv-tt/Scripts/python.exe'
$g = $env:TT_GRAPH_PYTHON
$tt = 'ferramentas/TrainTicket'
$out = 'execucoes/TrainTicket/extracao_completa'
New-Item -ItemType Directory -Force $out | Out-Null
git -C $env:TT_REPO remote -v
git -C $env:TT_REPO status --short
git -C $env:TT_REPO fsck --full
git --version
cloc --version
& (Join-Path $env:TT_JAVA_BIN 'java') -version
& $py -B -c "import sys;sys.path.insert(0,'ferramentas/TrainTicket');from base import *;import networkx,pydriller;print(sys.version,networkx.__version__,pydriller.__version__);h=[version(t)['commit'] for t in VERS];print(h);assert len(set(h))==10 and all(git('merge-base',a,b)==a for a,b in zip(h,h[1:])) and CK.exists() and JP.exists()"
if ($LASTEXITCODE) { throw 'Verificação inicial' }
function Invoke-TrainTicketStep([string]$ScriptName,[string]$PythonPath=$py) {
    & $PythonPath -B "$tt/$ScriptName.py"
    if ($LASTEXITCODE) { throw $ScriptName }
}
Invoke-TrainTicketStep test_fluxo
Invoke-TrainTicketStep test_controles
Invoke-TrainTicketStep test_temporal $g
Invoke-TrainTicketStep lote
Invoke-TrainTicketStep serie_git
Invoke-TrainTicketStep auditar_git
Invoke-TrainTicketStep triagem
Invoke-TrainTicketStep revisar_serie
Invoke-TrainTicketStep amostras_serie
Invoke-TrainTicketStep serie_revisada
Invoke-TrainTicketStep contraprova
Invoke-TrainTicketStep auditar_fontes
Invoke-TrainTicketStep validar_serie
Invoke-TrainTicketStep janelas $g
Invoke-TrainTicketStep reconciliar
Invoke-TrainTicketStep publicar_serie
Invoke-TrainTicketStep test_serie
```

Conferir o arquivo diferencas_pilotos.csv na área de execução e as justificativas no relatório antes da publicação. Somente quando resultados/TrainTicket ainda não existir e após os controles, executar a cópia com verificação de hashes.

```powershell
& $py -B "$tt/publicar_serie.py" --publicar
git -C $env:TT_REPO status --short
git status --short
```

A ordem sequencial acima reproduz o procedimento. Na execução original, os passos de Git, triagem e amostras começaram durante lote. serie_revisada, contraprova e auditar_fontes também foram acionados sobre subconjuntos prontos e retomados ao final. Os marcadores .ok e .rev evitam repetir fotografias e revisões compatíveis. Os ok.json dos intervalos protegem a coleta em cada recorte. Não reutilizar marcas após troca de ambiente sem verificar as versões. A publicação recusa sobrescrita. Em instalação limpa, manter os pareceres e assinaturas em documentacao/TrainTicket. Os consolidados temporários dos pilotos são opcionais desde a auditoria. Os consolidados anteriores ficam preservados com sufixo de tempo quando o empacotamento é repetido.


## Evidências e reconciliação

O fluxo grava a revisão intermediária em execucoes/TrainTicket/extracao_completa/evidencias. A cópia definitiva por categoria é a referência de consulta. O programa revisar_serie.py confere os pareceres preservados nos [pilotos 1](evidencias_piloto_01/) e [2](evidencias_piloto_02/) e os sinais das fontes. Para reproduzir a revisão de dependências, executar triagem antes de revisar_serie e comparar com [revisoes.csv](../../resultados/TrainTicket/arquitetura/revisoes.csv). A análise dos pilotos não precisa ser repetida. O conjunto de [referências](auditoria/pilotos/) contém as assinaturas de todas as tabelas e as linhas de cobertura anteriores. A montagem recriada deve ser comparada por chave natural. Os tempos e hashes de scripts de coleta podem diferir.

Para rodar os testes sobre a entrega publicada em uma cópia sem montagem local, chamar test_fluxo.py e test_controles.py com o Python principal, test_temporal.py com o Python de grafos e test_serie.py com o principal. Os oito testes de série escolhem a montagem local quando presente. comparabilidade.py também os executa sobre a entrega publicada. O arquivo relatar.py gera apenas as tabelas iniciais se o relatório ainda não existir. A discussão científica é editorial.


O modo --publicados reconstitui a projeção dos arquivos antes da adição das colunas de apresentação e usa a cobertura anterior à auditoria. As tabelas temporárias ficam em execucoes/TrainTicket/extracao_completa/verificar_pilotos. A comparação não exige os diretórios de trabalho originais. O manifesto científico descreve a coleta original. Os scripts atuais incluem ainda ajustes de organização e esta verificação.
