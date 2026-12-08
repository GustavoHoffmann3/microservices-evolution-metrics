import com.github.javaparser.StaticJavaParser;
import com.github.javaparser.ParserConfiguration;
import com.github.javaparser.ast.CompilationUnit;
import com.github.javaparser.ast.body.*;
import com.github.javaparser.ast.nodeTypes.NodeWithAnnotations;

import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

public class ExtratorEstruturaJava {

    private static final Set<String> HTTP = Set.of(
        "GET", "POST", "PUT", "DELETE",
        "PATCH", "HEAD", "OPTIONS"
    );

    private record Tipo(
        ClassOrInterfaceDeclaration declaracao,
        String arquivo,
        String modulo
    ) {}

    private static final Map<String, Tipo> tipos =
        new LinkedHashMap<>();

    private static boolean anotado(
        NodeWithAnnotations<?> node, String nome
    ) {
        return node.getAnnotations().stream()
            .anyMatch(a ->
                a.getName().getIdentifier().equals(nome)
            );
    }

    private static String caminho(
        NodeWithAnnotations<?> node
    ) {
        return node.getAnnotations().stream()
            .filter(a ->
                a.getName().getIdentifier().equals("Path")
            )
            .map(a -> {
                if (a.isSingleMemberAnnotationExpr()) {
                    return a.asSingleMemberAnnotationExpr()
                        .getMemberValue().toString()
                        .replace("\"", "");
                }
                return a.toString();
            })
            .findFirst()
            .orElse("");
    }

    private static String assinatura(
        MethodDeclaration metodo
    ) {
        return metodo.getSignature().asString();
    }

    private static void emitir(
        String... valores
    ) {
        StringJoiner linha = new StringJoiner(";");

        for (String valor : valores) {
            linha.add(
                "\"" + valor.replace("\"", "\"\"")
                + "\""
            );
        }

        System.out.println(linha);
    }

    private static String modulo(
        Path raiz, Path arquivo
    ) {
        Path relativo = raiz.relativize(arquivo);

        return relativo.getName(0) + "/"
            + relativo.getName(1);
    }

    private static Tipo localizar(
        Tipo atual, String nome
    ) {
        CompilationUnit cu = atual.declaracao()
            .findCompilationUnit().orElseThrow();

        String pacote = cu.getPackageDeclaration()
            .map(p -> p.getNameAsString())
            .orElse("");

        Set<String> candidatos = new LinkedHashSet<>();

        if (tipos.containsKey(nome)) {
            candidatos.add(nome);
        }

        String local = pacote + "." + nome;

        if (tipos.containsKey(local)) {
            candidatos.add(local);
        }

        cu.getImports().forEach(i -> {
            String imp = i.getNameAsString();

            if (i.isAsterisk()) {
                String candidato = imp + "." + nome;

                if (tipos.containsKey(candidato)) {
                    candidatos.add(candidato);
                }
            } else if (
                imp.endsWith("." + nome)
                && tipos.containsKey(imp)
            ) {
                candidatos.add(imp);
            }
        });

        if (candidatos.size() == 1) {
            return tipos.get(
                candidatos.iterator().next()
            );
        }

        return null;
    }

    private static void coletarMetodos(
        Tipo atual,
        Map<String, MethodDeclaration> metodos,
        Set<String> visitados
    ) {
        String nome = atual.declaracao()
            .getFullyQualifiedName()
            .orElse(atual.declaracao().getNameAsString());

        if (!visitados.add(nome)) {
            return;
        }

        for (MethodDeclaration m :
            atual.declaracao().getMethods()) {

            metodos.putIfAbsent(
                assinatura(m), m
            );
        }

        atual.declaracao().getExtendedTypes()
            .forEach(pai -> {

                Tipo superior = localizar(
                    atual, pai.getNameAsString()
                );

                if (superior != null) {
                    coletarMetodos(
                        superior, metodos, visitados
                    );
                }
            });

        atual.declaracao().getImplementedTypes()
            .forEach(pai -> {

                Tipo superior = localizar(
                    atual, pai.getNameAsString()
                );

                if (superior != null) {
                    coletarMetodos(
                        superior, metodos, visitados
                    );
                }
            });
    }

    public static void main(String[] args)
        throws Exception {

        Path raiz = Path.of(args[0]).toAbsolutePath();

        StaticJavaParser.getParserConfiguration()
            .setLanguageLevel(
                ParserConfiguration.LanguageLevel.BLEEDING_EDGE
            );

        emitir(
            "tipo",
            "modulo",
            "classe",
            "metodo",
            "http",
            "rota",
            "origem",
            "arquivo",
            "linha"
        );

        try (Stream<Path> arquivos = Files.walk(raiz)) {

            for (Path arquivo :
                arquivos.filter(Files::isRegularFile)
                    .filter(p ->
                        p.toString().endsWith(".java")
                    )
                    .sorted()
                    .toList()) {

                String relativo = raiz.relativize(arquivo)
                    .toString().replace('\\', '/');

                if (!relativo.contains("/src/main/java/")) {
                    continue;
                }

                CompilationUnit cu;

                try {
                    cu = StaticJavaParser.parse(arquivo);
                } catch (Exception e) {

                    System.err.println(
                        "ERRO_PARSE: " + relativo
                        + " - " + e.getMessage()
                    );

                    throw e;
                }

                String mod = modulo(raiz, arquivo);

                for (ClassOrInterfaceDeclaration c :
                    cu.findAll(ClassOrInterfaceDeclaration.class)) {

                    String nome = c.getFullyQualifiedName()
                        .orElse(c.getNameAsString());

                    tipos.put(
                        nome,
                        new Tipo(c, relativo, mod)
                    );

                    String linha = c.getBegin()
                        .map(p -> String.valueOf(p.line))
                        .orElse("");

                    emitir(
                        c.isInterface()
                            ? "interface" : "classe",
                        mod, nome, "", "", "", "",
                        relativo, linha
                    );

                    if (anotado(c, "Entity")) {
                        emitir(
                            "entity", mod, nome,
                            "", "", "", "",
                            relativo, linha
                        );
                    }

                    if (anotado(c, "WebServlet")) {
                        emitir(
                            "servlet", mod, nome,
                            "", "", "", "",
                            relativo, linha
                        );
                    }
                }

                for (EnumDeclaration e :
                    cu.findAll(EnumDeclaration.class)) {

                    emitir(
                        "enum", mod,
                        e.getNameAsString(),
                        "", "", "", "",
                        relativo,
                        e.getBegin()
                            .map(p -> String.valueOf(p.line))
                            .orElse("")
                    );
                }
            }
        }

        for (Tipo tipo : tipos.values()) {

            ClassOrInterfaceDeclaration classe =
                tipo.declaracao();

            if (!tipo.modulo().startsWith("services/")) {
                continue;
            }

            if (classe.isInterface()
                || classe.isAbstract()
                || !anotado(classe, "Path")) {
                continue;
            }

            Map<String, MethodDeclaration> metodos =
                new LinkedHashMap<>();

            coletarMetodos(
                tipo, metodos, new HashSet<>()
            );

            for (MethodDeclaration m : metodos.values()) {

                if (!m.isPublic()) {
                    continue;
                }

                String origem = classe.getMethods().contains(m)
                    ? "declarada" : "herdada";

                for (var anotacao : m.getAnnotations()) {

                    String http = anotacao.getName()
                        .getIdentifier();

                    if (!HTTP.contains(http)) {
                        continue;
                    }

                    String rota = (
                        "/" + caminho(classe)
                        + "/" + caminho(m)
                    ).replaceAll("/+", "/");

                    if (rota.length() > 1
                        && rota.endsWith("/")) {

                        rota = rota.substring(
                            0, rota.length() - 1
                        );
                    }

                    String arquivoOrigem = m
                        .findCompilationUnit()
                        .flatMap(CompilationUnit::getStorage)
                        .map(s -> raiz.relativize(s.getPath())
                            .toString().replace('\\', '/'))
                        .orElse(tipo.arquivo());

                    emitir(
                        "rest",
                        tipo.modulo(),
                        classe.getFullyQualifiedName()
                            .orElse(classe.getNameAsString()),
                        assinatura(m),
                        http,
                        rota,
                        origem,
                        arquivoOrigem,
                        m.getBegin()
                            .map(p -> String.valueOf(p.line))
                            .orElse("")
                    );
                }
            }
        }
    }
}