import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Pattern;
import org.lwjgl.glfw.GLFW;
import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL20;

/** Compile and link shipped materials in a hidden context using the game's OpenGL bindings. */
public final class F16ShaderCheck {
    private static final Pattern INCLUDE = Pattern.compile("^\\s*#include\\s+\"([^\"]+)\"\\s*$");

    public static void main(String[] args) throws Exception {
        Path shaders = Path.of(args[0]);
        Path shared = Path.of(args[1]);
        if (!GLFW.glfwInit()) throw new IllegalStateException("GLFW initialization failed");
        long window = 0;
        try {
            GLFW.glfwWindowHint(GLFW.GLFW_VISIBLE, GLFW.GLFW_FALSE);
            window = GLFW.glfwCreateWindow(64, 64, "F-16 shader check", 0, 0);
            if (window == 0) throw new IllegalStateException("Hidden OpenGL context unavailable");
            GLFW.glfwMakeContextCurrent(window);
            GL.createCapabilities();
            int count = 0;
            try (var files = Files.list(shaders)) {
                for (Path frag : files.filter(p -> p.getFileName().toString().endsWith(".frag")).sorted().toList()) {
                    String name = frag.getFileName().toString().replaceFirst("\\.frag$", "");
                    int vertex = compile(GL20.GL_VERTEX_SHADER, shaders.resolve(name + "_static.vert"), shared);
                    int fragment = compile(GL20.GL_FRAGMENT_SHADER, frag, shared);
                    int program = GL20.glCreateProgram();
                    try {
                        GL20.glAttachShader(program, vertex);
                        GL20.glAttachShader(program, fragment);
                        GL20.glLinkProgram(program);
                        if (GL20.glGetProgrami(program, GL20.GL_LINK_STATUS) == 0)
                            throw new IllegalStateException(name + ": " + GL20.glGetProgramInfoLog(program));
                        count++;
                    } finally {
                        GL20.glDeleteProgram(program);
                        GL20.glDeleteShader(vertex);
                        GL20.glDeleteShader(fragment);
                    }
                }
            }
            if (count == 0) throw new IllegalStateException("No F-16 shader programs compiled");
            System.out.println("PASS F-16 OpenGL shader compile/link: " + count + " programs");
        } finally {
            if (window != 0) GLFW.glfwDestroyWindow(window);
            GLFW.glfwTerminate();
        }
    }

    private static int compile(int type, Path file, Path shared) throws Exception {
        var code = new StringBuilder();
        for (String line : Files.readAllLines(file)) {
            var include = INCLUDE.matcher(line);
            if (include.matches()) code.append(Files.readString(shared.resolve(include.group(1) + ".h"))).append('\n');
            else code.append(line).append('\n');
        }
        int id = GL20.glCreateShader(type);
        GL20.glShaderSource(id, code);
        GL20.glCompileShader(id);
        if (GL20.glGetShaderi(id, GL20.GL_COMPILE_STATUS) == 0)
            throw new IllegalStateException(file.getFileName() + ": " + GL20.glGetShaderInfoLog(id));
        return id;
    }
}
