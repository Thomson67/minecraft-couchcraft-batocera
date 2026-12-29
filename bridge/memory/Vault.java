package fr.couchcraft.memory;

import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Arrays;
import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/** Un seul échange binaire par processus. La clé et le contenu restent dans les tubes. */
public final class Vault {
    private static final int KEY = 32, NONCE = 12, TAG = 16, MAX = 65536;
    private static final byte[] AAD =
            "fr.couchcraft.memory/microsoft-refresh/v1".getBytes(StandardCharsets.US_ASCII);

    private static boolean run(String[] args) throws Exception {
        if (args.length != 1 || (!args[0].equals("seal") && !args[0].equals("open"))) return false;
        boolean seal = args[0].equals("seal");
        int overhead = seal ? 0 : NONCE + TAG;
        byte[] input = new byte[KEY + MAX + overhead + 1];
        byte[] output = null;
        try {
            int length = System.in.readNBytes(input, 0, input.length);
            int size = length - KEY - overhead;
            if (size < 1 || size > MAX) return false;

            byte[] nonce = new byte[NONCE];
            if (seal) new SecureRandom().nextBytes(nonce);
            else System.arraycopy(input, KEY, nonce, 0, NONCE);

            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(seal ? Cipher.ENCRYPT_MODE : Cipher.DECRYPT_MODE,
                    new SecretKeySpec(input, 0, KEY, "AES"), new GCMParameterSpec(TAG * 8, nonce));
            cipher.updateAAD(AAD);
            output = new byte[seal ? NONCE + size + TAG : size];
            if (seal) System.arraycopy(nonce, 0, output, 0, NONCE);
            int start = seal ? KEY : KEY + NONCE;
            int dest = seal ? NONCE : 0;
            // Une seule opération. Aucun octet en sortie avant la vérification du tag.
            int written = cipher.doFinal(input, start, length - start, output, dest);
            if (written != output.length - dest) return false;
            System.out.write(output);
            return !System.out.checkError();
        } finally {
            Arrays.fill(input, (byte)0);
            if (output != null) Arrays.fill(output, (byte)0);
        }
    }

    public static void main(String[] args) {
        try {
            if (run(args)) return;
        } catch (Throwable ignored) {
            // Le lanceur traduit un échec générique. Ne jamais journaliser la requête.
        }
        System.exit(1);
    }
}
