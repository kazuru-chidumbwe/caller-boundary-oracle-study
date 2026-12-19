# Prevalence: do callers read the status channel? (design and predictions, frozen before collection)

Written 12 Dec 2026 and committed before any classification was run; the predictions were written before any
collection. The changes made after the audits are listed at the end, with their reasons.

## Question

The study shows that, in a status-only setting, a failure reaches the caller only if the caller reads a field.
This study asks: when public code selects such a setting, how often does it read that field?

## Channels (the seven the study documents)

| Id | Library | Setting that makes failures status-only (population filter) | Status read (signal) |
| --- | --- | --- | --- |
| C1 | gmrtd (Go) | calls `ReadDocument` (default arm: CA and AA failures status-only, D1) | `ChipAuthErr`, `ActiveAuthErr`, `ChipAuthResult`, `ActiveAuthResult` |
| C2 | NFCPassportReader (Swift) | calls `readPassport` (CA, AA and PACE fall back with status only) | `activeAuthenticationPassed`, `chipAuthenticationStatus`, `PACEStatus` |
| C3 | go-webauthn (Go) | calls `ValidateLogin`, `FinishLogin`, `ValidateDiscoverableLogin` or `FinishDiscoverableLogin` | `CloneWarning` |
| C4 | Node.js tls/https | `rejectUnauthorized: false` (or `rejectUnauthorized:false`) | `.authorized`, `authorizationError` |
| C5 | OpenSSL | `SSL_VERIFY_NONE` passed to `SSL_CTX_set_verify` or `SSL_set_verify`, and the file is a client (`SSL_connect` or `SSL_set_connect_state`) | `SSL_get_verify_result` |
| C6 | Mbed TLS | `MBEDTLS_SSL_VERIFY_OPTIONAL` | `mbedtls_ssl_get_verify_result` |
| C7 | GnuTLS | client (`GNUTLS_CLIENT`) that calls `gnutls_handshake` without `gnutls_session_set_verify_cert` | `gnutls_certificate_verify_peers2`, `gnutls_certificate_verify_peers3`, `gnutls_certificate_verify_peers` |

The status arms of Python `ssl` (`CERT_NONE`), Go (`InsecureSkipVerify`) and .NET (a callback that returns
true) have no status field. They are "off" arms, and they are out of scope here.

## Corpus and unit

- Source: the GitHub REST code search (`/search/code`, default branches, forks excluded), queried on the date of
  the run. The query for each channel is in `queries.json`. Each hit is pinned by repository, path and blob SHA.
- Unit: the repository. A repository enters a channel's population if at least one non-excluded file matches the
  channel's population filter. The filter is checked with a regular expression on the fetched file, because the
  search is token-based.
- Exclusions, by path: tests (`test/`, `tests/`, `spec/`, `__tests__/`, `_test.go`, `.test.`, `.spec.`); vendored
  or bundled code (`vendor/`, `third_party/`, `third-party/`, `node_modules/`, `deps/`, `external/`); the library's
  own source (repository names or paths that contain the library's name together with its source layout, decided
  per channel in `collect.py`). Examples and documentation are kept, but flagged.
- Enumeration: every hit when the search reports 1,000 or fewer. Otherwise the query is split by file size
  (`size:` ranges) until each part reports 1,000 or fewer, or a stratified sample is taken: equal pages per size
  stratum, as recorded in the run log. The paper states which channel was enumerated and which sampled.
- Sample for large populations: at most 200 repositories per channel, drawn with `random.Random(20261212)` from
  the deduplicated population.

## Measures

For each repository in a channel:
- R_file (strict): some file that matches the filter also contains the signal. This is a lower bound on reading.
- R_repo (generous): the signal appears anywhere in the repository (repository-scoped code search). This is an
  upper bound, because the read may concern another connection.
Reported per channel: N repositories, R_file and R_repo as counts and percentages, each with a Wilson 95% interval.

## Audit

- A random 10 repositories per channel (seed 20261212, or all if fewer) are read by hand, at the matched lines and
  the call site.
- Each is checked for: (a) the filter really selects the status-only setting on a client or verifier path;
  (b) the automated R_file and R_repo labels are right.
- Disagreements are reported. If the automated label is wrong in more than 2 of 10, the rule is fixed and the
  channel rerun.

## Ethics

A per-repository list of code that switches off enforcement and never reads the result would be a list of
vulnerable projects. The paper and the public artifact give only aggregates, the queries, the date and the code.
The per-repository labels stay in a private file. They are not published or shared, except with maintainers who
ask about their own project.

## Predictions (written before any collection)

| Id | Prediction |
| --- | --- |
| P1 | C4 Node: R_file below 10%. Most code that sets rejectUnauthorized false never reads authorized. |
| P2 | C5 OpenSSL: R_file below 25%. |
| P3 | C6 Mbed TLS: R_file above 50%, because VERIFY_OPTIONAL is documented for use with get_verify_result. |
| P4 | C7 GnuTLS: R_repo below 50%. Fewer than half of the clients that do not set set_verify_cert call verify_peers*. |
| P5 | C3 go-webauthn: R_repo below 25%. Few callers read CloneWarning. |
| P6 | C1 gmrtd: R_repo below 50% of the repositories that call ReadDocument. |
| P7 | C2 NFCPassportReader: R_repo below 50%. |
| P8 | Overall: in every channel except C6, most repositories that select the status-only setting do not read the field even once (R_repo below 50%). |

## Changes after the audits

1. After the first audit (C2, 12 Dec), the labels were wrong in more than 2 of 10, so the rule was fixed and every
   channel run again before any result was used. The library's example app counts as its own source. Each channel
   has a copy marker, a definition only the library's own source contains (C1 a `ReadDocument` method; C2 class
   `PassportReader` or `NFCPassportModel`; C3 the WebAuthn methods or the `CloneWarning` field; C4 an assignment to
   `this.authorized` or `authorizationError`; C5 to C7 the definition of `SSL_get_verify_result`,
   `mbedtls_ssl_get_verify_result` or `gnutls_certificate_verify_peers*`). A file with the marker is a copy of the
   library, is excluded from the population and does not count for R_repo. R_repo requires a file of the repository
   that is neither excluded by path nor a copy and that contains the signal, not a bare search hit. Private
   repositories and the author's own account are excluded in every channel.
2. C4, after its audit (12 Dec). C4's filter matches an options object, so it also selects code that hands the
   setting to another library, which opens the connection and returns no socket. A repository whose every match is
   in a comment is a filter error. Each remaining repository was classed at its matched lines as reachable (the
   caller obtains, through the documented API of what it calls, the TLS socket or an object that documents it:
   `tls.connect`, `http2.connect`, `https.request` and `https.get`, axios, request, got, ws) or wrapped (database and
   cache drivers, fetch implementations, nodemailer, IMAP clients, mqtt.js, XML-RPC, WebDAV and AWS SDK clients).
   Mixed repositories count as reachable. Every repository outside the heuristic database-driver group
   (`c4_context.py`) was read; of that group a seeded 20 (`random.Random("20261212-c4-db")`) were read, all wrapped,
   so the group is reported by the heuristic. Reported as an analysis added after the audit; P1 is scored on the
   whole channel.
3. C5, after its audit (13 Dec). The filter was wrong in 5 of 10: another TLS library's own examples, whose names
   contain the OpenSSL names, and server code. The OpenSSL names must not be part of a longer name, and each call that
   sets `SSL_VERIFY_NONE` is classed as client or server by its first argument (`c5_client.py`); a file with client
   indicators and no server indicator counts as client. The rule was checked by hand on a seeded 15
   (`random.Random("20261213-c5-auto")`), 15 of 15 right, and the 46 calls it cannot decide were read by hand. Code
   shared by client and server counts as client. The channel was scored again on the collected files, with no new
   search.
4. The other channels' audits (C3, C6, C7, and C2 after item 1) found no label wrong, so their rules were not
   changed. Seeds of the audit samples: `"20261212-audit2"` (C2) and `"20261212-audit-C3"` to `"20261212-audit-C7"`.
