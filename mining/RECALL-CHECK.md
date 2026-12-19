# Recall check of the site list (mining/m1_sites.py)

The site list is made by patterns, so it can miss decision points. To measure how many, one file per library
was read in full by hand: the PACE implementation, at the pinned version the script reads.

| Library | File | Version |
| --- | --- | --- |
| gmrtd | pace/pace.go | b861835 |
| JMRTD | org/jmrtd/protocol/PACEProtocol.java | 0.8.9 |
| emrtd-dotnet | src/Emrtd/Pace.cs | 0433b3a |
| dmrtd | lib/src/proto/pace.dart | 3b6c091 |
| NFCPassportReader | Sources/NFCPassportReader/PACEHandler.swift | 6e37f1a |
| passauf | src/pace/mod.rs | 48b7cc7 |

Every line was read for a decision point as the script defines it (a check, a catch, a throw or raise, or a
failure value written to a status field, on a PACE, BAC, CA, AA or SM step). Counting rules, fixed before the
reading: a decision point is found when a listed row falls on its condition or its action (a catch and its
throw are one point); a call to a helper that checks the status word is not a site in the caller; plain
propagation (Swift `try`, Java `throws`) is not a site; an unchecked return value is not a site.

## Result before and after change 14

| Library | Points found by hand | Listed before | Listed after |
| --- | ---: | ---: | ---: |
| emrtd-dotnet | 8 | 8 | 8 |
| NFCPassportReader | 45 | 37 | 45 |
| gmrtd | 77 | 48 | 77 |
| JMRTD | 62 | 58 | 62 |
| dmrtd | 43 | 43 | 43 |
| passauf | 42 | 38 | 42 |
| **All six** | **277** | **232 (84%)** | **277** |

Every row the script lists in these files is a decision point, before and after the change.

## What the patterns missed, and the change

1. Go: every check on anything other than `err`. The Go check pattern needed `err != nil`, and a return of a
   new error was not a decision kind, so `if cond { return ..., fmt.Errorf(...) }` was never listed (29 points
   in pace.go, among them the authentication token check, the PACE-CAM verification and PACE skipped when
   EF.CardAccess is absent). Change: a return of a new error is a raise, as in the batch 2 list; the return of
   an `if err != nil` check stays one site, listed at the check.
2. Swift (8 points): one `try?`, three `try!` or force unwraps of a call, three `guard ... else { return nil }`,
   and one check that only logs. Change: `try?` is a catch; `try!` and `)!` abort, as `unwrap` does in Rust.
3. Java: checks that only log a warning and continue (4 points, among them an invalid mapped generator
   logged at INFO while PACE continues).
4. Rust: an option turned into an error by `ok_or_else` and returned without `?` (3 points), and
   `if !valid { return false }` (1 point).

The silent-branch rule (items 1 to 4): an `if` whose branch, once its log calls are removed, holds nothing or
only a return of failure values without an error, and has no `else`, is a check when its condition tests for
a failure (a negation, an inequality other than "is present", or a test for an absent, false or empty value).
A guard's else branch is a check by itself. A branch that only logs counts when it logs above debug level.
Value methods (equals, hashCode, toString, compareTo, getters) are left out.

Over all files in scope the list grows from 674 to 803 sites; every earlier ID and row is unchanged. Every new
row was read by hand; none is a false site. The mutation sites grow from 337 to 421 (mutation/DESIGN.md,
change 14).
