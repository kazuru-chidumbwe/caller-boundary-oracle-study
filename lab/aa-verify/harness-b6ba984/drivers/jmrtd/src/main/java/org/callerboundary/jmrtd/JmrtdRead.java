package org.callerboundary.jmrtd;

import net.sf.scuba.smartcards.CardService;
import net.sf.scuba.util.Hex;
import org.bouncycastle.jce.provider.BouncyCastleProvider;
import org.jmrtd.BACKey;
import org.jmrtd.PassportService;
import org.jmrtd.Util;
import org.jmrtd.lds.CardAccessFile;
import org.jmrtd.lds.ChipAuthenticationInfo;
import org.jmrtd.lds.ChipAuthenticationPublicKeyInfo;
import org.jmrtd.lds.PACEInfo;
import org.jmrtd.lds.SecurityInfo;
import org.jmrtd.lds.icao.DG14File;
import org.jmrtd.lds.icao.DG15File;
import org.jmrtd.protocol.AAResult;

import javax.crypto.Cipher;
import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.nio.file.Path;
import java.security.KeyPairGenerator;
import java.security.PublicKey;
import java.security.Signature;
import java.security.interfaces.RSAPublicKey;
import java.security.spec.AlgorithmParameterSpec;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * One oracle observation against JMRTD. JMRTD exposes protocol steps (doPACE, doBAC, doEACCA, doAA)
 * and reports a failed step by throwing; whether that reaches the application is decided by
 * the read routine the integrator writes. The driver therefore runs a named integrator pattern:
 *
 * <ul>
 *   <li>{@code propagate}: the step exception leaves the read routine.</li>
 *   <li>{@code catch-continue}: the read routine catches the step exception, logs it and
 *       continues (BAC after a failed PACE, reading on after a failed CA or AA). This is the
 *       pattern found in public JMRTD integrations.</li>
 *   <li>{@code propagate-verify} (Active Authentication only): as {@code propagate}, and the read
 *       routine then verifies the returned AA response against the DG15 public key read from the
 *       chip, as JMRTD's own reference {@code Passport.verifyAA} does (RSA, ISO/IEC 9796-2 scheme 1
 *       with SHA-1, message recovered with {@code Util.recoverMessage}). {@code doAA} itself never
 *       verifies the signature in 0.8.9 or 0.8.10; a response that does not verify is thrown as
 *       a step failure.</li>
 * </ul>
 *
 * None of the patterns returns a status object, so a caught failure is silent at the boundary
 * of the read routine.
 */
public final class JmrtdRead {
    enum Integrator { PROPAGATE, CATCH_CONTINUE, PROPAGATE_VERIFY }

    /** The fixed AA challenge of every run (deterministic, as in the propagate and catch-continue arms). */
    static final byte[] AA_CHALLENGE = {1, 2, 3, 4, 5, 6, 7, 8};

    /** Thrown by the read routine when the integrator pattern lets a step failure through. */
    static final class ReadFailure extends Exception {
        ReadFailure(String step, Exception cause) {
            super(step + ": " + describe(cause), cause);
        }
    }

    /** Outcome of the targeted protocol step. */
    static final class Step {
        boolean failed;
        boolean succeeded;
        boolean bacSuccess;
        String err = "";
        String exceptionClass = "";
        /** propagate-verify only: length of the response doAA returned (null when doAA threw or was not reached). */
        Integer aaResponseLength;
        /** propagate-verify only: whether the response verified against the DG15 key (null when not checked). */
        Boolean aaSignatureVerified;

        void fail(Exception e) {
            failed = true;
            err = describe(e);
            exceptionClass = e.getClass().getName();
        }
    }

    public static void main(String[] args) throws Exception {
        RunnerArgs a = RunnerArgs.parse(args);
        Integrator integrator = switch (a.integrator) {
            case "propagate" -> Integrator.PROPAGATE;
            case "catch-continue" -> Integrator.CATCH_CONTINUE;
            case "propagate-verify" -> Integrator.PROPAGATE_VERIFY;
            default -> throw new IllegalArgumentException("-integrator must be propagate, catch-continue or propagate-verify");
        };
        Path root = Path.of(".").toAbsolutePath().normalize();
        HarnessProfile profile = HarnessProfile.load(a.profilePath);
        String mechanism = profile.mechanism == null ? "" : profile.mechanism.toUpperCase();
        if (integrator == Integrator.PROPAGATE_VERIFY && !mechanism.equals("AA")) {
            throw new IllegalArgumentException("-integrator propagate-verify applies to Active Authentication profiles only");
        }
        BACKey bacKey = new BACKey(profile.mrz.documentNumber, profile.mrz.dateOfBirth, profile.mrz.dateOfExpiry);

        Step step = new Step();
        List<Map<String, Object>> trace;
        String readErr = "";
        boolean fired;
        boolean vsc = "vsmartcard".equals(profile.peer);
        switch (mechanism) {
            case "PACE", "CA", "AA" -> {
                // Both chips speak the vpcd socket protocol and write a delivered-fault report.
                VpcdCardService card = vsc
                        ? VpcdCardService.independent(root, a.profilePath.toString())
                        : VpcdCardService.harness(a.chipServe, a.profilePath.toString(), profile.trustedChain);
                try {
                    PassportService service = openService(card);
                    byte[] cardAccess = readCardAccess(service);
                    if (mechanism.equals("PACE")) {
                        readWithPace(service, cardAccess, bacKey, integrator, step, true);
                    } else if (mechanism.equals("CA")) {
                        readWithCa(service, cardAccess, bacKey, integrator, step);
                    } else {
                        readWithAa(service, cardAccess, bacKey, integrator, step);
                    }
                } catch (ReadFailure e) {
                    readErr = e.getMessage();
                } finally {
                    card.close();
                }
                fired = card.faultDelivered(mechanism);
                trace = trace(card.trace());
            }
            default -> throw new IllegalArgumentException("unsupported mechanism " + profile.mechanism);
        }

        Observability.Observation observation = new Observability.Observation(
                fired, step.failed, step.succeeded, !readErr.isEmpty(), false);
        Observability.Outcome outcome = Observability.classify(observation);

        String integratorName = switch (integrator) {
            case PROPAGATE -> "propagate";
            case CATCH_CONTINUE -> "catch-continue";
            case PROPAGATE_VERIFY -> "propagate-verify";
        };
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("run_id", RunIds.next(profile.id + "-jmrtd-" + a.variant));
        result.put("test_case", profile.id);
        result.put("library", "jmrtd");
        result.put("mechanism", mechanism);
        result.put("condition", profile.condition);
        result.put("tier", profile.tier != null ? profile.tier : "wire");
        result.put("variant", a.variant);
        result.put("figure_id", a.figureId.isEmpty() ? null : a.figureId);
        result.put("provenance", Provenance.collect(root, a.profilePath, a.suiteId, a.suiteSeed, a.suiteN, a.runIndex,
                "java/JmrtdRead", a.variant, "integrator=" + integratorName));
        result.put("outcome", outcome.value);
        result.put("observability_score", outcome.score);
        result.put("observability_meaning", outcome.meaning);
        result.put("integrator", integratorName);
        result.put("fault_point", faultPoint(profile, mechanism));
        Map<String, Object> obs = new LinkedHashMap<>();
        obs.put("fired", observation.fired());
        obs.put("failed", observation.failed());
        obs.put("succeeded", observation.succeeded());
        obs.put("returned_error", observation.returnedError());
        obs.put("status_signal", observation.statusSignal());
        result.put("observation", obs);
        result.put("step_exception", step.exceptionClass);
        result.put("step_err", step.err);
        result.put("read_err", readErr);
        result.put("bac_success", step.bacSuccess);
        if (integrator == Integrator.PROPAGATE_VERIFY) {
            result.put("trusted_chain", profile.trustedChain);
            result.put("aa_response_length", step.aaResponseLength);
            result.put("aa_signature_verified", step.aaSignatureVerified);
        }
        result.put("trace", trace);
        Provenance.writeResult(a.logDir, (String) result.get("run_id"), result);
        System.out.printf("%s %s jmrtd (%s): %s%n", profile.id, a.variant, integratorName, outcome.value);
    }

    static PassportService openService(CardService card) throws Exception {
        PassportService service = PassportServices.open(card);
        service.open();
        return service;
    }

    /** EF.CardAccess as served by the chip (null when the chip has none). */
    static byte[] readCardAccess(PassportService service) {
        try (InputStream in = service.getInputStream(PassportService.EF_CARD_ACCESS, PassportService.DEFAULT_MAX_BLOCKSIZE)) {
            return in.readAllBytes();
        } catch (Exception e) {
            return null;
        }
    }

    /**
     * A read routine: PACE when CardAccess advertises it, BAC if PACE did not complete, then
     * (when readCom is set) EF.COM over the established secure channel.
     */
    static void readWithPace(PassportService service, byte[] cardAccessBytes, BACKey bacKey, Integrator integrator,
            Step step, boolean readCom) throws Exception {
        boolean paceDone = false;
        if (cardAccessBytes != null) {
            CardAccessFile cardAccess = new CardAccessFile(new ByteArrayInputStream(cardAccessBytes));
            PACEInfo paceInfo = PassportServices.firstPaceInfo(cardAccess);
            try {
                AlgorithmParameterSpec params = PACEInfo.toParameterSpec(paceInfo.getParameterId());
                service.doPACE(bacKey, paceInfo.getObjectIdentifier(), params, paceInfo.getParameterId());
                step.succeeded = true;
                paceDone = true;
            } catch (Exception e) {
                step.fail(e);
                if (integrator == Integrator.PROPAGATE) {
                    throw new ReadFailure("PACE", e);
                }
            }
        }
        service.sendSelectApplet(paceDone);
        if (!paceDone) {
            try {
                service.doBAC(bacKey);
                step.bacSuccess = true;
            } catch (Exception e) {
                throw new ReadFailure("BAC", e);
            }
        }
        if (readCom) {
            try (InputStream in = service.getInputStream(PassportService.EF_COM, PassportService.DEFAULT_MAX_BLOCKSIZE)) {
                in.readAllBytes();
            } catch (Exception e) {
                throw new ReadFailure("EF.COM", e);
            }
        }
    }

    /**
     * A read routine: access control, Chip Authentication with the key from DG14, then EF.COM over
     * the secure channel (the new one after CA, the existing one when CA failed and the
     * integrator continues). Only the CA step is the target; other failures propagate.
     */
    static void readWithCa(PassportService service, byte[] cardAccessBytes, BACKey bacKey, Integrator integrator, Step step)
            throws Exception {
        accessControl(service, cardAccessBytes, bacKey, step);
        DG14File dg14;
        try (InputStream in = service.getInputStream(PassportService.EF_DG14, PassportService.DEFAULT_MAX_BLOCKSIZE)) {
            dg14 = new DG14File(in);
        } catch (Exception e) {
            throw new ReadFailure("DG14", e);
        }
        ChipAuthenticationInfo caInfo = null;
        ChipAuthenticationPublicKeyInfo keyInfo = null;
        for (SecurityInfo si : dg14.getSecurityInfos()) {
            if (si instanceof ChipAuthenticationInfo c && caInfo == null) {
                caInfo = c;
            } else if (si instanceof ChipAuthenticationPublicKeyInfo k && keyInfo == null) {
                keyInfo = k;
            }
        }
        if (caInfo == null || keyInfo == null) {
            throw new ReadFailure("DG14", new IllegalStateException("no Chip Authentication info or key"));
        }
        try {
            service.doEACCA(keyInfo.getKeyId(), caInfo.getObjectIdentifier(), keyInfo.getObjectIdentifier(),
                    keyInfo.getSubjectPublicKey());
            step.succeeded = true;
        } catch (Exception e) {
            step.fail(e);
            if (integrator == Integrator.PROPAGATE) {
                throw new ReadFailure("CA", e);
            }
        }
        try (InputStream in = service.getInputStream(PassportService.EF_COM, PassportService.DEFAULT_MAX_BLOCKSIZE)) {
            in.readAllBytes();
        } catch (Exception e) {
            throw new ReadFailure("EF.COM", e);
        }
    }

    /**
     * PACE when CardAccess advertises it, otherwise selection of the eMRTD application and BAC (so
     * that later file reads go over secure messaging); a failure here is not the target.
     */
    static void accessControl(PassportService service, byte[] cardAccessBytes, BACKey bacKey, Step step) throws ReadFailure {
        try {
            if (cardAccessBytes != null) {
                PACEInfo paceInfo = PassportServices.firstPaceInfo(new CardAccessFile(new ByteArrayInputStream(cardAccessBytes)));
                service.doPACE(bacKey, paceInfo.getObjectIdentifier(),
                        PACEInfo.toParameterSpec(paceInfo.getParameterId()), paceInfo.getParameterId());
                service.sendSelectApplet(true);
            } else {
                service.sendSelectApplet(false);
                service.doBAC(bacKey);
            }
            step.bacSuccess = true;
        } catch (Exception e) {
            throw new ReadFailure("access control", e);
        }
    }

    /**
     * A read routine: access control (PACE when CardAccess advertises it, otherwise BAC), then
     * Active Authentication. Only the AA step is the target; access-control failures propagate.
     */
    static void readWithAa(PassportService service, byte[] cardAccessBytes, BACKey bacKey, Integrator integrator, Step step)
            throws Exception {
        accessControl(service, cardAccessBytes, bacKey, step);
        if (integrator == Integrator.PROPAGATE_VERIFY) {
            readWithAaVerified(service, step);
            return;
        }
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("RSA");
        kpg.initialize(2048);
        RSAPublicKey pub = (RSAPublicKey) kpg.generateKeyPair().getPublic();
        try {
            service.doAA(pub, "SHA-256", "SHA256withRSA", new byte[] {1, 2, 3, 4, 5, 6, 7, 8});
            step.succeeded = true;
        } catch (Exception e) {
            step.fail(e);
            if (integrator == Integrator.PROPAGATE) {
                throw new ReadFailure("AA", e);
            }
        }
    }

    private static final BouncyCastleProvider BC = new BouncyCastleProvider();

    /**
     * The propagate-verify read routine after access control: read the AA public key from DG15, call
     * doAA with it, and verify the response as JMRTD's reference Passport.verifyAA does. A doAA
     * exception or a response that does not verify is a failed step and leaves the routine.
     */
    static void readWithAaVerified(PassportService service, Step step) throws Exception {
        PublicKey aaKey;
        try (InputStream in = service.getInputStream(PassportService.EF_DG15, PassportService.DEFAULT_MAX_BLOCKSIZE)) {
            aaKey = new DG15File(in).getPublicKey();
        } catch (Exception e) {
            throw new ReadFailure("DG15", e);   // not the target step: the profile serves DG15
        }
        if (!(aaKey instanceof RSAPublicKey)) {
            throw new IllegalStateException("DG15 key is " + aaKey.getAlgorithm() + "; the verifier covers RSA only");
        }
        AAResult aa;
        try {
            aa = service.doAA(aaKey, "SHA-1", "SHA1WithRSA/ISO9796-2", AA_CHALLENGE.clone());
        } catch (Exception e) {
            step.fail(e);
            throw new ReadFailure("AA", e);
        }
        byte[] response = aa == null ? null : aa.getResponse();
        step.aaResponseLength = response == null ? 0 : response.length;
        step.aaSignatureVerified = verifyAaResponse((RSAPublicKey) aaKey, AA_CHALLENGE, response);
        if (!step.aaSignatureVerified) {
            Exception e = new SecurityException("Active Authentication response does not verify against the DG15 key ("
                    + step.aaResponseLength + " bytes)");
            step.fail(e);
            throw new ReadFailure("AA", e);
        }
        step.succeeded = true;
    }

    /**
     * RSA Active Authentication check of JMRTD's reference Passport.verifyAA: recover the message with
     * the public key (ISO/IEC 9796-2 scheme 1, SHA-1), then verify SHA1withRSA/ISO9796-2 over M1 and
     * the challenge. Any exception, an empty response included, means the response does not verify.
     */
    static boolean verifyAaResponse(RSAPublicKey key, byte[] challenge, byte[] response) {
        if (response == null || response.length == 0) {
            return false;
        }
        try {
            Cipher cipher = Cipher.getInstance("RSA/NONE/NoPadding", BC);
            cipher.init(Cipher.DECRYPT_MODE, key);
            Signature signature = Signature.getInstance("SHA1withRSA/ISO9796-2", BC);
            signature.initVerify(key);
            byte[] m1 = Util.recoverMessage(20, cipher.doFinal(response));
            signature.update(m1);
            signature.update(challenge);
            return signature.verify(response);
        } catch (Exception e) {
            return false;
        }
    }

    static String describe(Exception e) {
        return e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
    }

    static List<Map<String, Object>> trace(List<VpcdCardService.TraceEntry> entries) {
        List<Map<String, Object>> out = new ArrayList<>();
        for (VpcdCardService.TraceEntry e : entries) {
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("label", e.label);
            row.put("capdu", e.capdu);
            row.put("rapdu", e.rapdu);
            row.put("success", e.success);
            out.add(row);
        }
        return out;
    }

    /** The step the profile injects the failure into ("" when nothing is injected). */
    static String faultPoint(HarnessProfile profile, String mechanism) {
        boolean vsc = "vsmartcard".equals(profile.peer);
        return switch (mechanism) {
            case "PACE" -> vsc
                    ? vscPaceFaultPoint(profile.vsmartcard == null ? null : profile.vsmartcard.paceStep)
                    : profile.cardAccessHex == null || profile.cardAccessHex.isEmpty()
                        || profile.injection == null || profile.injection.paceFailOn == null
                        ? "" : "PACE/" + profile.injection.paceFailOn;
            case "CA" -> profile.caInjection == null ? "" : "CA/" + profile.caInjection.caFailOn;
            case "AA" -> vsc
                    ? (profile.vsmartcard == null || profile.vsmartcard.aaSw == null || profile.vsmartcard.aaSw.isEmpty()
                        ? "" : "AA/internal_authenticate")
                    : (profile.aaInjection == null ? "" : "AA/" + profile.aaInjection.aaFailOn);
            default -> "";
        };
    }

    /** "mse" is PACE/mse_set_at, "gaN" is PACE/general_authenticate_stepN (internal/profile). */
    static String vscPaceFaultPoint(String step) {
        if (step == null || step.isEmpty()) {
            return "";
        }
        if (step.equals("mse")) {
            return "PACE/mse_set_at";
        }
        if (step.length() == 3 && step.startsWith("ga")) {
            return "PACE/general_authenticate_step" + step.substring(2);
        }
        return "PACE/" + step;
    }
}
