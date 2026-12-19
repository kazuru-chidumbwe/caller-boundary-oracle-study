package org.callerboundary.jmrtd;

import org.junit.jupiter.api.Test;

import java.math.BigInteger;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.MessageDigest;
import java.security.interfaces.RSAPrivateKey;
import java.security.interfaces.RSAPublicKey;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The propagate-verify check against signatures built exactly as the trusted harness chip builds them
 * (simulator/trusted_chip.go aaSign: ISO/IEC 9796-2 scheme 1, partial recovery, SHA-1, trailer BC).
 */
class AaVerifyTest {
    private static final byte[] CHALLENGE = {1, 2, 3, 4, 5, 6, 7, 8};

    static byte[] chipSign(RSAPrivateKey key, byte[] challenge) throws Exception {
        int k = key.getModulus().bitLength() / 8;
        byte[] m1 = new byte[k - 1 - 20 - 1];
        for (int i = 0; i < m1.length; i++) {
            m1[i] = (byte) (0x5A ^ i);
        }
        MessageDigest sha1 = MessageDigest.getInstance("SHA-1");
        sha1.update(m1);
        sha1.update(challenge);
        byte[] h = sha1.digest();
        byte[] f = new byte[k];
        f[0] = 0x6A;
        System.arraycopy(m1, 0, f, 1, m1.length);
        System.arraycopy(h, 0, f, 1 + m1.length, h.length);
        f[k - 1] = (byte) 0xBC;
        BigInteger s = new BigInteger(1, f).modPow(key.getPrivateExponent(), key.getModulus());
        byte[] raw = s.toByteArray();
        byte[] out = new byte[k];
        int n = Math.min(raw.length, k);
        System.arraycopy(raw, raw.length - n, out, k - n, n);
        return out;
    }

    static KeyPair rsa1024() throws Exception {
        KeyPairGenerator g = KeyPairGenerator.getInstance("RSA");
        g.initialize(1024);
        return g.generateKeyPair();
    }

    @Test
    void genuineSignatureVerifies() throws Exception {
        KeyPair kp = rsa1024();
        byte[] sig = chipSign((RSAPrivateKey) kp.getPrivate(), CHALLENGE);
        assertTrue(JmrtdRead.verifyAaResponse((RSAPublicKey) kp.getPublic(), CHALLENGE, sig));
    }

    @Test
    void alteredSignatureDoesNotVerify() throws Exception {
        KeyPair kp = rsa1024();
        byte[] sig = chipSign((RSAPrivateKey) kp.getPrivate(), CHALLENGE);
        sig[sig.length / 2] ^= (byte) 0xFF;   // as the chip's aa_bad_signature mode does
        assertFalse(JmrtdRead.verifyAaResponse((RSAPublicKey) kp.getPublic(), CHALLENGE, sig));
    }

    @Test
    void otherChallengeDoesNotVerify() throws Exception {
        KeyPair kp = rsa1024();
        byte[] sig = chipSign((RSAPrivateKey) kp.getPrivate(), new byte[] {8, 7, 6, 5, 4, 3, 2, 1});
        assertFalse(JmrtdRead.verifyAaResponse((RSAPublicKey) kp.getPublic(), CHALLENGE, sig));
    }

    @Test
    void emptyOrMissingResponseDoesNotVerify() throws Exception {
        KeyPair kp = rsa1024();
        assertFalse(JmrtdRead.verifyAaResponse((RSAPublicKey) kp.getPublic(), CHALLENGE, new byte[0]));
        assertFalse(JmrtdRead.verifyAaResponse((RSAPublicKey) kp.getPublic(), CHALLENGE, null));
    }

    @Test
    void signatureFromAnotherKeyDoesNotVerify() throws Exception {
        KeyPair chip = rsa1024();
        KeyPair clone = rsa1024();
        byte[] sig = chipSign((RSAPrivateKey) clone.getPrivate(), CHALLENGE);
        assertFalse(JmrtdRead.verifyAaResponse((RSAPublicKey) chip.getPublic(), CHALLENGE, sig));
    }
}
