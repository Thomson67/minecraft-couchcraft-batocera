package fr.couchcraft.session;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import net.fabricmc.loader.impl.launch.knot.KnotClient;

/** Une session Java Edition. Seul le jeton du jeu arrive par le tube standard. */
public final class Launch {
    private static final int LIMIT = 16384;
    private static final String ID = "(?i)([a-f0-9]{32}|[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12})";

    private static void require(String[] args, String key, String pattern) {
        boolean found = false;
        for (int i = 0; i < args.length; i++) {
            if (args[i].equals(key)) {
                if (found || i + 1 == args.length || !args[i + 1].matches(pattern))
                    throw new IllegalArgumentException();
                found = true;
            } else if (args[i].startsWith(key + "=")) {
                throw new IllegalArgumentException();
            }
        }
        if (!found) throw new IllegalArgumentException();
    }

    private static String readToken() throws IOException {
        try (InputStream input = System.in) {
            byte[] data = input.readNBytes(LIMIT + 1);
            try {
                if (data.length == 0 || data.length > LIMIT) throw new IOException();
                String token = new String(data, StandardCharsets.US_ASCII);
                if (token.equals("null") || !token.matches("[A-Za-z0-9._~+/-]+=*")) throw new IOException();
                return token;
            } finally {
                Arrays.fill(data, (byte) 0);
            }
        }
    }

    public static void main(String[] args) {
        try {
            for (String arg : args) {
                if (arg.equals("--") || arg.matches("(?i)-{1,2}accessToken(=.*)?"))
                    throw new IllegalArgumentException();
            }
            require(args, "--userType", "msa");
            require(args, "--username", "[a-zA-Z0-9_]{1,16}");
            require(args, "--uuid", ID);
            require(args, "--clientId", ID);
            require(args, "--xuid", "[1-9][0-9]{0,19}");
            String[] game = Arrays.copyOf(args, args.length + 2);
            game[args.length] = "--accessToken";
            game[args.length + 1] = readToken();
            KnotClient.main(game);
        } catch (Throwable failure) {
            // Une exception de lancement peut reprendre les arguments en clair.
            System.err.println("Couchcraft · Échec du démarrage avec le profil Microsoft.");
            System.exit(1);
        }
    }
}
