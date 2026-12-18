"""Triagem estática. Arestas incertas ficam fora do grafo até revisão."""
import re
from collections import defaultdict

TOKEN = re.compile(r'''(?s)("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\x60[^\x60]*\x60)|//[^\n]*|/\*.*?\*/''')
HOST = r'(ts-[a-z0-9-]+-service)\b'


def clean(path, text):
    if path.endswith('.py'):
        import io, tokenize
        try:
            tokens=tokenize.generate_tokens(io.StringIO(text).readline)
            return tokenize.untokenize(t for t in tokens if t.type!=tokenize.COMMENT and not (
                t.type==tokenize.STRING and re.match(r"(?i)^[rubf]*(?:'{3}|\"{3})",t.string)))
        except (tokenize.TokenError,IndentationError):
            return ''
    if path.endswith(('.yaml','.yml','.properties','.conf')):
        return '\n'.join('' if line.strip().startswith('#') else re.sub(r'\s+#.*','',line)
                         for line in text.splitlines())
    return TOKEN.sub(lambda m:m[1] or '\n'*m[0].count('\n'),text)


def scan(service, path, text, services):
    if re.search(r'/(test|tests|node_modules|target|vendor)/','/'+path):
        return []
    data = clean(path,text)
    result = []

    def add(kind, target, offset, reason, status='revisar'):
        if target!=service:
            result.append(dict(origem=service,destino=target,tipo=kind,arquivo=path,
                               linha=data.count('\n',0,offset)+1,criterio=reason,estado=status))

    for m in re.finditer(r'(?:https?://|getServiceUrl\(\s*["\x27])'+HOST,data):
        target=m[1]
        start=data.rfind(';',0,m.start())+1
        end=data.find(';',m.end())
        stmt=data[start:end if end>=0 else len(data)]
        call=r'(?:restTemplate|requests|axios|http)\s*\.\s*(?:exchange|getForObject|getForEntity|postForEntity|postForObject|get|post|Get|Post|put|delete)\s*\('
        direct = re.search(call,stmt) if path.endswith('.java') else re.search(call,data[data.rfind('\n',0,m.start())+1:m.start()])
        var=re.search(r'(\w+)\s*=\s*$',data[start:m.start()].rstrip('"\''))
        following=data[m.end():].split('}',1)[0]
        linked=var and re.search(call+r'\s*'+re.escape(var[1])+r'\b',following)
        init=re.search(r'@PostConstruct\b[^}]*$|implements\s+CommandLineRunner[^}]*$',data[:m.start()])
        active = path.endswith(('.java','.py','.js','.go')) and target in services and (direct or linked)
        add('inicializacao' if init else 'funcional',target,m.start(),
            'chamada HTTP' if active else 'referência a validar','estatica' if active else 'revisar')
    for m in re.finditer(r'(?m)^\s*(?:uri:\s*lb://|proxy_pass\s+http://)(?:\$\{[^:\n]+:)?'+HOST,data):
        add('funcional',m[1],m.start(),'rota condicionada ao perfil')
    for m in re.finditer(r'(?:@RabbitListener|convertAndSend|queueName\s*=\s*"([\w.-]+)")',data):
        role='fila' if m[1] else 'consumidor' if m[0].startswith('@') else 'produtor'
        add('mensageria',m[1],m.start(),role)
    for m in re.finditer(r'(?i)\b(nacos|rabbitmq|redis|mongodb|mysql|JdbcTemplate|EntityManager|JpaRepository|MongoRepository|DataSource|pymysql)\b',data):
        add('infraestrutura',m[1].lower(),m.start(),'configuração ou cliente')
    for m in re.finditer(r'(?i)\b(ts-common|edu\.fudan\.common|@?Document\b|@Entity\b|@Table\b|select\s+\w+\s+from|createNativeQuery|@Query\b)',data):
        add('persistencia',None,m.start(),'revisar propriedade e uso direto')
    return result


def reviewed(rows, services, sha):
    """Pareceres assinados pelo identificador da revisão, sem deduzir direção de filas."""
    edges=[]
    for r in rows:
        if r['commit']!=sha or not r.get('evidencia'):
            raise ValueError('Parecer sem vínculo ao commit')
        a,b = r['origem'],r['destino']
        if a not in services or b not in services or a==b:
            raise ValueError('Par inválido')
        if r['tipo']=='assincrona' and {r.get('produtor'),r.get('consumidor')}!={a,b}:
            raise ValueError('Participantes da fila divergentes')
        if r['tipo']=='assincrona' and not all(r.get(k) for k in ('produtor','consumidor','binding','justificativa_direcao')):
            raise ValueError('Fila insuficiente')
        if r['tipo'] not in ('assincrona','funcional','inicializacao','infraestrutura'):
            raise ValueError('Tipo inválido')
        edges.append(dict(r,estado='revisada'))
    return edges


def independence(records, covered):
    """Registros revisados por perfil, identificadores sanitizados, sem URI ou segredo."""
    by_item=defaultdict(set)
    pairs=set()
    for r in records:
        if not r.get('evidencia') or r.get('validado') is not True:
            covered=False
            continue
        if r['tipo'] not in ('banco','componente') or not isinstance(r.get('direto'),bool) or (r['direto'] and not r.get('id')):
            covered=False
            continue
        if r['tipo'] in ('banco','componente') and r.get('direto') and r.get('id'):
            by_item[r['tipo'],r['id']].add(r['servico'])
        if r.get('direto') and r['tipo']=='banco':
            if not r.get('proprietario') or not r.get('id'):
                covered=False
            elif r['servico']!=r['proprietario']:
                pairs.add((r['servico'],r['proprietario']))
    result={}
    for name,kind in [('shared_database','banco'),('shared_persistence','componente'),('cross_service_data_access',None)]:
        n = len(pairs) if kind is None else sum(k==kind and len(v)>=2 for (k,_),v in by_item.items())
        result[name]=n if n or covered else None
        result[name+'_estado']='identificado' if n else 'não identificado no escopo' if covered else 'inconclusivo'
    return result

