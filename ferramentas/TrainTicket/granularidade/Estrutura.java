import com.github.javaparser.*;
import com.github.javaparser.ast.body.*;
import com.github.javaparser.ast.expr.*;
import java.nio.file.*;
import java.util.*;

class Estrutura {
    static final Map<String,ClassOrInterfaceDeclaration> tipos = new HashMap<>();
    static final Set<String> mappings = Set.of("GetMapping","PostMapping","DeleteMapping",
        "PutMapping","PatchMapping","RequestMapping");

    static String nome(AnnotationExpr a) { return a.getName().getIdentifier(); }
    static boolean anotado(ClassOrInterfaceDeclaration c, String n) {
        return c.getAnnotations().stream().anyMatch(a -> nome(a).equals(n));
    }
    static void herdar(ClassOrInterfaceDeclaration c, Map<String,String> rotas, Set<String> vistos) {
        String id = c.getFullyQualifiedName().orElseThrow();
        if (!vistos.add(id)) return;
        var bases = new ArrayList<>(c.getExtendedTypes());
        bases.addAll(c.getImplementedTypes());
        for (var b: bases) {
            String n = b.getNameAsString();
            var candidatos = tipos.keySet().stream().filter(x -> x.equals(n) || x.endsWith("."+n)).toList();
            String pkg = c.findCompilationUnit().orElseThrow().getPackageDeclaration()
                .map(p -> p.getNameAsString()+".").orElse("");
            var imports = c.findCompilationUnit().orElseThrow().getImports();
            String fq = imports.stream().filter(i -> !i.isAsterisk() && i.getNameAsString().endsWith("."+n))
                .map(i -> i.getNameAsString()).findFirst().orElse(pkg+n);
            if (tipos.containsKey(fq)) herdar(tipos.get(fq),rotas,vistos);
            else if (candidatos.size()==1 && imports.stream().anyMatch(i ->
                i.isAsterisk() && (i.getNameAsString()+"."+n).equals(candidatos.get(0))))
                herdar(tipos.get(candidatos.get(0)),rotas,vistos);
            else if (!n.equals("Object")) System.out.println("revisar\t"+id+"\t"+n);
        }
        for (var m: c.getMethods()) {
            if (!m.isPublic() && !(c.isInterface() && !m.isPrivate())) continue;
            for (var a: m.getAnnotations()) if (mappings.contains(nome(a))) {
                String sig = m.getSignature().asString();
                rotas.put(sig, id+"#"+sig+"@"+nome(a)+":"+a.getBegin().orElseThrow().line);
                if (a.findAll(ArrayInitializerExpr.class).stream().anyMatch(x -> x.getValues().size()>1))
                    System.out.println("revisar\t"+id+"\t"+sig);
            }
        }
    }
    public static void main(String[] args) throws Exception {
        var parser = new JavaParser(new ParserConfiguration().setLanguageLevel(ParserConfiguration.LanguageLevel.JAVA_21));
        Path root = Path.of(args[0]);
        var locais = new ArrayList<ClassOrInterfaceDeclaration>();
        try (var stream = Files.walk(root)) {
            for (Path file: stream.filter(p -> p.toString().endsWith(".java")).sorted().toList()) {
                var parsed = parser.parse(file);
                if (!parsed.isSuccessful()) throw new IllegalArgumentException(file.toString());
                var unit = parsed.getResult().orElseThrow();
                for (var c: unit.findAll(ClassOrInterfaceDeclaration.class)) {
                    var key = c.getFullyQualifiedName();
                    if (key.isPresent() && tipos.put(key.get(),c)!=null) throw new IllegalArgumentException(key.get());
                    if (!root.relativize(file).getName(0).toString().equals(args[1])) continue;
                    locais.add(c);
                    System.out.println((c.isInterface()?"interface":"class")+"\t"+root.relativize(file)+"\t"+c.getNameAsString());
                    for (String n: List.of("Entity","Document")) if (!c.isInterface() && anotado(c,n))
                        System.out.println(n+"\t"+root.relativize(file)+"\t"+c.getNameAsString());
                }
            }
        }
        for (var c: locais) if (!c.isInterface() && !c.isAbstract() &&
                (anotado(c,"RestController") || anotado(c,"Controller"))) {
            var rotas = new TreeMap<String,String>();
            herdar(c,rotas,new HashSet<>());
            for (String r:rotas.values()) System.out.println("rest\t"+c.getFullyQualifiedName().orElseThrow()+"\t"+r);
        }
    }
}

