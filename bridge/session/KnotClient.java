package net.fabricmc.loader.impl.launch.knot;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;

/** Double compilé uniquement par check.py dans un dossier temporaire. */
public final class KnotClient {
    public static void main(String[] args) throws Exception {
        System.out.print("KnotClient ");
        List<String> command = Arrays.asList(Files.readString(Path.of("/proc/self/cmdline")).split("\0"));
        int launch = command.indexOf("fr.couchcraft.session.Launch");
        assert launch > 0;
        List<String> original = command.subList(launch + 1, command.size());
        assert original.equals(Arrays.asList(args).subList(0, args.length - 2));
        assert args[args.length - 2].equals("--accessToken");
        assert !original.contains("--accessToken");
        String secret = args[args.length - 1];
        String expected = original.contains("limit") ? "Q".repeat(16384) : "TEST.A_b-C~+/XYZ.123==";
        assert expected.equals(secret);
        assert !System.getProperty("sun.java.command").contains(secret);
        assert command.stream().noneMatch(value -> value.contains(secret));
        assert System.getenv().values().stream().noneMatch(value -> value.contains(secret));
        System.out.println("OK");
        if (original.contains("throw")) throw new IllegalStateException(secret);
    }
}
